# -*- coding: utf-8 -*-
"""Схема алгоритма оформления заказа — генератор .drawio + .svg/.pdf.

Геометрия задаётся один раз в пунктах (pt, y вниз), затем эмитится:
  algorithm_order.drawio  — редактируемый источник для draw.io
  algorithm_order.svg     — предпросмотр/вставка в записку (pt = 1:1)
Единый источник правды: правки координат здесь и повторный запуск.
"""
import os
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PT = 9.5
LH = 12.0            # межстрочный интервал, pt
W, H = 480, 738      # канва, pt

MAIN_CX, MAIN_W, DIA_W, TERM_W = 150, 172, 204, 130
ERR_CX, ERR_W = 355, 168
RET_CX, RET_W = 400, 130
BUS_X = 452

nodes, order = {}, []


def node(key, kind, cx, y, h, lines, w=None):
    w = w or (DIA_W if kind == "decision" else TERM_W if kind == "terminator"
              else ERR_W if key.startswith("e_") else MAIN_W)
    nodes[key] = dict(kind=kind, cx=cx, y=y, w=w, h=h, lines=lines)
    order.append(key)


def side(key, name):
    n = nodes[key]
    x0, y0, x1, y1 = n["cx"] - n["w"] / 2, n["y"], n["cx"] + n["w"] / 2, n["y"] + n["h"]
    return {"top": (n["cx"], y0), "bottom": (n["cx"], y1),
            "left": (x0, (y0 + y1) / 2), "right": (x1, (y0 + y1) / 2)}[name]


# --- блоки (координаты подобраны так, чтобы фигура влезала на A4 при 0.9\linewidth)
node("start",   "terminator", MAIN_CX, 16,  32, ["Начало"])
node("d_email", "decision",   MAIN_CX, 60,  54, ["E-mail подтверждён?"])
node("p_cart",  "process",    MAIN_CX, 130, 34, ["Получить состав корзины"])
node("d_cart",  "decision",   MAIN_CX, 176, 54, ["Корзина не пуста?"])
node("p_lock",  "process",    MAIN_CX, 246, 46, ["Заблокировать строки остатков",
                                                "(SELECT … FOR UPDATE)"])
node("d_stock", "decision",   MAIN_CX, 304, 62, ["Свободных остатков", "достаточно?"])
node("p_calc",  "process",    MAIN_CX, 382, 46, ["Рассчитать итог: сумма",
                                                "и персональная скидка"])
node("p_write", "process",    MAIN_CX, 440, 56, ["Записать заказ, позиции",
                                                "и резерв остатков",
                                                "(customer_order, order_item)"])
node("d_err",   "decision",   MAIN_CX, 508, 54, ["Ошибка при записи?"])
node("p_commit", "process",   MAIN_CX, 578, 46, ["COMMIT;", "очистить корзину"])
node("p_msg",   "io",         MAIN_CX, 634, 46, ["Сообщение: заказ оформлен",
                                                "№N, итого S"])
node("end",     "terminator", MAIN_CX, 690, 32, ["Конец"])

# --- ветви отказа (вывод сообщения -> общая шина -> возврат в корзину)
node("e_email", "io", ERR_CX, 64,  46, ["Сообщение: подтвердите", "e-mail"])
node("e_cart",  "io", ERR_CX, 180, 46, ["Сообщение:", "корзина пуста"])
node("e_stock", "io", ERR_CX, 310, 50, ["ROLLBACK;", "сообщение о нехватке"])
node("e_err",   "io", ERR_CX, 512, 46, ["ROLLBACK;", "сообщение об ошибке"])
node("ret",     "terminator", RET_CX, 690, 32, ["Возврат в корзину"], w=RET_W)

edges = []


def edge(a, b, pts=(), arrow=True, label=None, src=None, tgt=None):
    if isinstance(label, str):
        label = (label, 10, 0)
    edges.append(dict(a=a, b=b, pts=list(pts), arrow=arrow, label=label,
                      src=src, tgt=tgt))


def fail(key, decision, side_name, label, y):
    """Ветвь отказа: решение → сообщение → (шина) → возврат в корзину."""
    p = side(decision, side_name)
    edge(p, side(key, "left"), label=(label, 5, -9), src=decision, tgt=key)
    edge(side(key, "right"), (BUS_X, y), [(BUS_X, y)], arrow=False,
         src=key, tgt=None)
    edge((BUS_X, y), (BUS_X, side("ret", "top")[1]), [(BUS_X, y)], arrow=(y == 78),
         src=None, tgt="ret")


# основная цепочка
edge(side("start", "bottom"), side("d_email", "top"), src="start", tgt="d_email")
edge(side("d_email", "bottom"), side("p_cart", "top"), label=("Да", 7, 10),
     src="d_email", tgt="p_cart")
edge(side("p_cart", "bottom"), side("d_cart", "top"), src="p_cart", tgt="d_cart")
edge(side("d_cart", "bottom"), side("p_lock", "top"), label=("Нет", 7, 10),
     src="d_cart", tgt="p_lock")
edge(side("p_lock", "bottom"), side("d_stock", "top"), src="p_lock", tgt="d_stock")
edge(side("d_stock", "bottom"), side("p_calc", "top"), label=("Да", 7, 10),
     src="d_stock", tgt="p_calc")
edge(side("p_calc", "bottom"), side("p_write", "top"), src="p_calc", tgt="p_write")
edge(side("p_write", "bottom"), side("d_err", "top"), src="p_write", tgt="d_err")
edge(side("d_err", "bottom"), side("p_commit", "top"), label=("Нет", 7, 10),
     src="d_err", tgt="p_commit")
edge(side("p_commit", "bottom"), side("p_msg", "top"), src="p_commit", tgt="p_msg")
edge(side("p_msg", "bottom"), side("end", "top"), src="p_msg", tgt="end")

# ветви отказа
fail("e_email", "d_email", "right", "Нет", 87)   # центры ромба и блока совпадают
fail("e_cart", "d_cart", "right", "Да", 203)
fail("e_stock", "d_stock", "right", "Нет", 335)
fail("e_err", "d_err", "right", "Да", 535)

# ---------------------------------------------------------------- draw.io
K = 4.0 / 3.0  # pt -> px (96 dpi)


def sx(v):
    return round(v * K, 1)


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


BASE = "whiteSpace=wrap;html=0;fillColor=#ffffff;strokeColor=#000000;fontColor=#000000;"
STY = {
    "process":    BASE + "rounded=0;",
    "terminator": BASE + "rounded=1;arcSize=50;",
    "decision":   BASE + "shape=rhombus;perimeter=rhombusPerimeter;",
    "io":         BASE + "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=14;",
}
EDGE = ("edgeStyle=none;html=1;rounded=0;strokeColor=#000000;fontColor=#000000;"
        "fontSize=11;labelBackgroundColor=#ffffff;endArrow={arrow};endFill=1;")

mxfile = ET.Element("mxfile", host="app.diagrams.net", type="device")
diagram = ET.SubElement(mxfile, "diagram", id="order-alg", name="Оформление заказа")
model = ET.SubElement(diagram, "mxGraphModel", dx="800", dy="600", grid="1",
                      gridSize="10", guides="1", tooltips="1", connect="1",
                      arrows="1", fold="1", page="1", pageScale="1",
                      pageWidth=str(sx(W)), pageHeight=str(sx(H)), math="0", shadow="0")
root = ET.SubElement(model, "root")
ET.SubElement(root, "mxCell", id="0")
ET.SubElement(root, "mxCell", id="1", parent="0")

ids = {}
for i, key in enumerate(order, start=2):
    ids[key] = str(i)
    n = nodes[key]
    cell = ET.SubElement(root, "mxCell", id=ids[key], value=esc("\n".join(n["lines"])),
                         style=STY[n["kind"]] + "fontSize=12;", vertex="1", parent="1")
    ET.SubElement(cell, "mxGeometry", x=str(sx(n["cx"] - n["w"] / 2)), y=str(sx(n["y"])),
                  width=str(sx(n["w"])), height=str(sx(n["h"])), **{"as": "geometry"})

for i, e in enumerate(edges, start=100):
    style = EDGE.format(arrow="block" if e["arrow"] else "none")
    if e["label"]:
        style += "verticalAlign=middle;"
    cell = ET.SubElement(root, "mxCell", id=f"e{i}", value="" if not e["label"] else e["label"][0],
                         style=style, edge="1", parent="1")
    if e["src"]:
        cell.set("source", ids[e["src"]])
    if e["tgt"]:
        cell.set("target", ids[e["tgt"]])
    geo = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
    ET.SubElement(geo, "mxPoint", x=str(sx(e["a"][0])), y=str(sx(e["a"][1])), **{"as": "sourcePoint"})
    ET.SubElement(geo, "mxPoint", x=str(sx(e["b"][0])), y=str(sx(e["b"][1])), **{"as": "targetPoint"})
    if e["pts"]:
        arr = ET.SubElement(geo, "Array", **{"as": "points"})
        for px_, py_ in e["pts"]:
            ET.SubElement(arr, "mxPoint", x=str(sx(px_)), y=str(sx(py_)))

drawio_path = os.path.join(HERE, "algorithm_order.drawio")
ET.indent(mxfile, space="  ")
ET.ElementTree(mxfile).write(drawio_path, encoding="utf-8", xml_declaration=False)

# ---------------------------------------------------------------- SVG
def svg_escape(t):
    return esc(t)


svg = ['<?xml version="1.0" encoding="UTF-8"?>',
       f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
       f'width="{W:.2f}pt" height="{H:.2f}pt" viewBox="0 0 {W:.2f} {H:.2f}">',
       f'<rect width="{W}" height="{H}" fill="white"/>',
       f'<g font-family="Liberation Sans, Arial, sans-serif" font-size="{FONT_PT}" '
       'fill="#000" stroke="#000">',
       '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" '
       'markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
       'fill="#000"/></marker></defs>']


def text_block(n):
    cx, cy = n["cx"], n["y"] + n["h"] / 2
    k = len(n["lines"])
    out = []
    for i, line in enumerate(n["lines"]):
        y = cy - (k - 1) * LH / 2 + i * LH + FONT_PT * 0.35
        out.append(f'<text x="{cx:.1f}" y="{y:.1f}" text-anchor="middle">{svg_escape(line)}</text>')
    return out


for key in order:
    n = nodes[key]
    x0, y0 = n["cx"] - n["w"] / 2, n["y"]
    x1, y1 = x0 + n["w"], y0 + n["h"]
    kind = n["kind"]
    if kind == "terminator":
        r = n["h"] / 2
        svg.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{n["w"]:.1f}" height="{n["h"]:.1f}" '
                   f'rx="{r:.1f}" ry="{r:.1f}" fill="white"/>')
    elif kind == "decision":
        mx, my = n["cx"], y0 + n["h"] / 2
        svg.append(f'<polygon points="{mx:.1f},{y0:.1f} {x1:.1f},{my:.1f} {mx:.1f},{y1:.1f} '
                   f'{x0:.1f},{my:.1f}" fill="white"/>')
    elif kind == "io":
        s = 12
        svg.append(f'<polygon points="{x0 + s:.1f},{y0:.1f} {x1:.1f},{y0:.1f} {x1 - s:.1f},{y1:.1f} '
                   f'{x0:.1f},{y1:.1f}" fill="white"/>')
    else:
        svg.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{n["w"]:.1f}" height="{n["h"]:.1f}" fill="white"/>')
    svg.extend(text_block(n))

for e in edges:
    pts = [e["a"]] + e["pts"] + [e["b"]]
    path = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in pts)
    marker = ' marker-end="url(#ar)"' if e["arrow"] else ""
    svg.append(f'<polyline points="{path}" fill="none"{marker}/>')
    if e["label"]:
        lab, lx, ly = e["label"]
        ax, ay = e["a"]
        svg.append(f'<text x="{ax + lx:.1f}" y="{ay + (ly or 0) + 3.5:.1f}" '
                   f'text-anchor="start">{svg_escape(lab)}</text>')

svg.append("</g></svg>")
svg_path = os.path.join(HERE, "algorithm_order.svg")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))

pdf_path = os.path.join(HERE, "algorithm_order.pdf")
png_path = os.path.join(HERE, "algorithm_order_preview.png")
subprocess.run(["rsvg-convert", "-f", "pdf", "-o", pdf_path, svg_path], check=True)
subprocess.run(["rsvg-convert", "-z", "2", "-o", png_path, svg_path], check=True)
print(f"drawio: {drawio_path}")
print(f"svg:    {svg_path}  ({W}x{H} pt)")
print(f"pdf:    {pdf_path}")
print(f"png:    {png_path}")