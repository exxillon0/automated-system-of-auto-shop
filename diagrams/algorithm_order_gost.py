#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Схема алгоритма оформления заказа (Tesla Parts) по ГОСТ 19.701-90.

Сделано по образцу /home/exxillon/Documents/algoritm/generate_gost_flowchart.py:
те же символы (терминатор со скруглением, прямоугольник процесса, ромб решения,
параллелограмм ввода-вывода) и та же компоновка — центральный ствол сверху вниз.

Компоновка (требование заказчика: линии только вниз и вправо, справа линий нет):
- обходные ветви «Нет» уходят влево, на строку ниже своего ромба, вход в блок сверху;
- выход обходного блока — вниз и ВПРАВО в основную вертикаль со стрелкой (вариант 18а
  из СТП: обходная ветвь «Нет» идёт влево вниз и входит сбоку в основную линию);
- справа от ствола нет ни блоков, ни линий — сборной шины нет.

Отличия от образца (требования СТП, см. Documents/algoritm/SKILL.md):
1. Все блоки одной ширины и высоты, терминаторы вдвое ниже (uniform).
2. Линии и текст только чёрные, блоки без заливки.
3. Боковой блок стоит на строку ниже своего ромба, линия входит в него СВЕРХУ
   (в образце — сбоку).
4. Стрелка в каждой точке возврата ветви в основную линию.
5. Без имён переменных и SQL в текстах блоков.

Выход: algorithm_order.png (216 dpi), algorithm_order.pdf, algorithm_order.drawio
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
S = 3                     # масштаб растеризации (216 dpi при 72 pt/дюйм)
DPI = 72 * S

FONT_REG = "/usr/share/fonts/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/liberation/LiberationSans-Bold.ttf"

FONT_SIZE = 9.5
LINE_W = 1                # 1 пт = 0,35 мм — СТП п. 3.2.3 (0,3…0,4 мм), одна толщина у контуров и линий
LH = 11.5

# --- геометрия (пункты, y вниз) -------------------------------------------
W, H = 470, 714
TRUNK_CX, MAIN_W, DIA_W, TERM_W = 316, 170, 190, 140
ERR_CX, ERR_W = 130, 140

nodes, order = {}, []


def node(key, kind, y, h, lines, cx=TRUNK_CX, w=None):
    if w is None:
        w = {"decision": DIA_W, "terminator": TERM_W, "err": ERR_W}.get(
            "err" if key.startswith("e_") else kind, MAIN_W)
    nodes[key] = dict(kind=kind, cx=cx, y=y, w=w, h=h, lines=lines)
    order.append(key)


def side(key, name):
    n = nodes[key]
    x0, y0 = n["cx"] - n["w"] / 2, n["y"]
    x1, y1 = x0 + n["w"], y0 + n["h"]
    return {"top": (n["cx"], y0), "bottom": (n["cx"], y1),
            "left": (x0, (y0 + y1) / 2), "right": (x1, (y0 + y1) / 2)}[name]


# центральный ствол
node("start", "terminator", 8, 26, ["Начало"])
node("inp", "io", 42, 38, ["Ввод адреса доставки", "и подтверждение заказа"])
node("d1", "decision", 90, 54, ["Адрес почты", "подтверждён?"])
node("p1", "process", 168, 38, ["Прочитать состав", "корзины клиента"])
node("d2", "decision", 214, 54, ["Корзина не пуста?"])
node("p2", "process", 292, 38, ["Заблокировать остатки", "выбранных деталей"])
node("d3", "decision", 338, 54, ["Свободного остатка", "достаточно?"])
node("p3", "process", 416, 38, ["Рассчитать стоимость", "с персональной скидкой"])
node("p4", "process", 462, 38, ["Записать заказ, позиции", "и резерв остатков"])
node("d4", "decision", 508, 54, ["Запись выполнена", "без ошибок?"])
node("p5", "process", 586, 38, ["Зафиксировать транзакцию", "и очистить корзину"])
node("out", "io", 632, 38, ["Вывести подтверждение", "с номером заказа"])
node("end", "terminator", 680, 26, ["Конец"])

# обходные ветви «Нет» — слева, на строку ниже своего ромба
node("e_d1", "io", 168, 38, ["Сообщить о том, что", "адрес не подтверждён"], cx=ERR_CX, w=ERR_W)
node("e_d2", "io", 292, 38, ["Сообщить, что", "корзина пуста"], cx=ERR_CX, w=ERR_W)
node("e_d3", "io", 416, 38, ["Отменить заказ", "и сообщить", "о нехватке остатка"], cx=ERR_CX, w=ERR_W)
node("e_d4", "io", 586, 38, ["Отменить заказ", "и сообщить", "об ошибке записи"], cx=ERR_CX, w=ERR_W)

edges = []


def edge(a, b, pts=(), arrow=False, label=None, src=None, tgt=None):
    edges.append(dict(a=a, b=b, pts=list(pts), arrow=arrow, label=label,
                      src=src, tgt=tgt))


def no_branch(err, dec, merge_y):
    """Ромб → влево (стрелка: направление не основное) → вниз в блок СВЕРХУ →
    выход вниз и вправо в основную вертикаль (основное направление, без стрелки)."""
    left = side(dec, "left")
    e = nodes[err]
    mid_x = (left[0] + e["cx"]) / 2
    edge(left, (mid_x, left[1]), label="Нет", src=dec, arrow=True)
    edge((mid_x, left[1]), (e["cx"], left[1]))
    edge((e["cx"], left[1]), side(err, "top"), tgt=err)
    edge(side(err, "bottom"), (e["cx"], merge_y), src=err)
    edge((e["cx"], merge_y), (TRUNK_CX, merge_y))


edge(side("start", "bottom"), side("inp", "top"), src="start", tgt="inp")
edge(side("inp", "bottom"), side("d1", "top"), src="inp", tgt="d1")
edge(side("d1", "bottom"), side("p1", "top"), label="Да", src="d1", tgt="p1")
edge(side("p1", "bottom"), side("d2", "top"), src="p1", tgt="d2")
edge(side("d2", "bottom"), side("p2", "top"), label="Да", src="d2", tgt="p2")
edge(side("p2", "bottom"), side("d3", "top"), src="p2", tgt="d3")
edge(side("d3", "bottom"), side("p3", "top"), label="Да", src="d3", tgt="p3")
edge(side("p3", "bottom"), side("p4", "top"), src="p3", tgt="p4")
edge(side("p4", "bottom"), side("d4", "top"), src="p4", tgt="d4")
edge(side("d4", "bottom"), side("p5", "top"), label="Да", src="d4", tgt="p5")
edge(side("p5", "bottom"), side("out", "top"), src="p5", tgt="out")
edge(side("out", "bottom"), side("end", "top"), src="out", tgt="end")

# возвраты входят в ствол в промежутках между блоками
no_branch("e_d1", "d1", 210)
no_branch("e_d2", "d2", 334)
no_branch("e_d3", "d3", 458)
no_branch("e_d4", "d4", 628)

# ---------------------------------------------------------------- PIL / PNG
img = Image.new("RGB", (W * S, H * S), "white")
d = ImageDraw.Draw(img)

F_TERM = ImageFont.truetype(FONT_BOLD, round(FONT_SIZE * 1.15 * S))
F_NODE = ImageFont.truetype(FONT_REG, round(FONT_SIZE * S))
F_DEC = ImageFont.truetype(FONT_BOLD, round(FONT_SIZE * S))
F_LAB = ImageFont.truetype(FONT_BOLD, round(FONT_SIZE * S))

BLACK = (0, 0, 0)
LW = LINE_W * S


def sc(v):
    return v * S


def text_centered(lines, cx, cy, font, lh=LH):
    """Строки по центру блока с шагом lh (пунктов)."""
    pitch = sc(lh)
    top = cy - pitch * (len(lines) - 1) / 2
    for i, t in enumerate(lines):
        d.text((cx, top + i * pitch), t, font=font, fill=BLACK, anchor="mm")


def arrow_head(p0, p1, size=9):
    """Наконечник с развалом 60° (tan 30° = 0.58); size — в пунктах."""
    x0, y0 = p0
    x1, y1 = p1
    aw = max(2, size * 0.58)
    if x0 == x1:
        pts = ([(x1, y1), (x1 - aw, y1 - size), (x1 + aw, y1 - size)] if y1 > y0
               else [(x1, y1), (x1 - aw, y1 + size), (x1 + aw, y1 + size)])
    else:
        pts = ([(x1, y1), (x1 - size, y1 - aw), (x1 - size, y1 + aw)] if x1 > x0
               else [(x1, y1), (x1 + size, y1 - aw), (x1 + size, y1 + aw)])
    d.polygon([(sc(px), sc(py)) for px, py in pts], fill=BLACK)


for key in order:
    n = nodes[key]
    x0, y0 = sc(n["cx"] - n["w"] / 2), sc(n["y"])
    x1, y1 = x0 + sc(n["w"]), y0 + sc(n["h"])
    kind = n["kind"]
    if kind == "terminator":
        d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2, outline=BLACK, width=LW)
    elif kind == "decision":
        cx, cy = sc(n["cx"]), (y0 + y1) / 2
        d.polygon([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], outline=BLACK)
        d.line([(cx, y0), (x1, cy), (cx, y1), (x0, cy), (cx, y0)], fill=BLACK, width=LW)
    elif kind == "io":
        sk = sc(10)
        pts = [(x0 + sk, y0), (x1, y0), (x1 - sk, y1), (x0, y1)]
        d.polygon(pts, outline=BLACK)
        d.line(pts + [pts[0]], fill=BLACK, width=LW)
    else:
        d.rectangle([x0, y0, x1, y1], outline=BLACK, width=LW)

    font = F_DEC if kind == "decision" else (F_TERM if kind == "terminator" else F_NODE)
    text_centered(n["lines"], sc(n["cx"]), (y0 + y1) / 2, font)

for e in edges:
    pts = [e["a"]] + e["pts"] + [e["b"]]
    sp = [(sc(x), sc(y)) for x, y in pts]
    for i in range(len(sp) - 1):
        d.line([sp[i], sp[i + 1]], fill=BLACK, width=LW)
    if e["arrow"]:
        arrow_head(pts[-2], pts[-1], size=7)

# подписи ветвей
for e in edges:
    if not e["label"]:
        continue
    ax, ay = e["a"]
    if e["label"] == "Нет":                     # над левым участком у угла ромба
        d.text((sc(ax - 26), sc(ay - 14)), "Нет", font=F_LAB, fill=BLACK)
    else:                                       # справа от вертикали под ромбом
        d.text((sc(ax + 9), sc(ay + 7)), "Да", font=F_LAB, fill=BLACK)

png = os.path.join(HERE, "algorithm_order.png")
img.save(png, "PNG", dpi=(DPI, DPI))

pdf = os.path.join(HERE, "algorithm_order.pdf")
subprocess.run(["magick", png, "-units", "PixelsPerInch", "-density", str(DPI),
                "-compress", "zip", pdf], check=True)

# ---------------------------------------------------------------- draw.io
K = 4.0 / 3.0


def sx(v):
    return round(v * K, 1)


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


BASE = "whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;fontColor=#000000;"
STY = {
    "process": BASE + "rounded=0;",
    "terminator": BASE + "rounded=1;arcSize=50;",
    "decision": BASE + "shape=rhombus;perimeter=rhombusPerimeter;",
    "io": BASE + "shape=parallelogram;perimeter=parallelogramPerimeter;fixedSize=1;size=12;",
}
EDGE = ("edgeStyle=none;html=1;rounded=0;strokeColor=#000000;fontColor=#000000;"
        "fontSize=11;labelBackgroundColor=#ffffff;endArrow={arrow};endFill=1;")

out = ['<mxfile host="app.diagrams.net" type="device">',
       '  <diagram id="order-alg" name="Оформление заказа">',
       f'    <mxGraphModel dx="800" dy="600" grid="1" gridSize="10" guides="1" tooltips="1" '
       f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{sx(W)}" '
       f'pageHeight="{sx(H)}" math="0" shadow="0">',
       "      <root>",
       '        <mxCell id="0" />',
       '        <mxCell id="1" parent="0" />']

ids = {}
for i, key in enumerate(order, start=2):
    ids[key] = str(i)
    n = nodes[key]
    style = STY[n["kind"]].replace("shape=parallelogram", "shape=parallelogram") + "fontSize=12;"
    out.append(f'        <mxCell id="{ids[key]}" value="{esc(chr(10).join(n["lines"]))}" '
               f'style="{style}" vertex="1" parent="1">')
    out.append(f'          <mxGeometry x="{sx(n["cx"] - n["w"] / 2)}" y="{sx(n["y"])}" '
               f'width="{sx(n["w"])}" height="{sx(n["h"])}" as="geometry" />')
    out.append("        </mxCell>")

for i, e in enumerate(edges, start=100):
    style = EDGE.format(arrow="block" if e["arrow"] else "none")
    src = f' source="{ids[e["src"]]}"' if e["src"] else ""
    tgt = f' target="{ids[e["tgt"]]}"' if e["tgt"] else ""
    out.append(f'        <mxCell id="e{i}" value="{esc(e["label"] or "")}" style="{style}" '
               f'edge="1" parent="1"{src}{tgt}>')
    out.append('          <mxGeometry relative="1" as="geometry">')
    out.append(f'            <mxPoint x="{sx(e["a"][0])}" y="{sx(e["a"][1])}" as="sourcePoint" />')
    out.append(f'            <mxPoint x="{sx(e["b"][0])}" y="{sx(e["b"][1])}" as="targetPoint" />')
    if e["pts"]:
        out.append('            <Array as="points">')
        for px, py in e["pts"]:
            out.append(f'              <mxPoint x="{sx(px)}" y="{sx(py)}" />')
        out.append("            </Array>")
    out.append("          </mxGeometry>")
    out.append("        </mxCell>")

out += ["      </root>", "    </mxGraphModel>", "  </diagram>", "</mxfile>"]

drawio = os.path.join(HERE, "algorithm_order.drawio")
with open(drawio, "w", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")

print(f"png:    {png}  ({W}x{H} pt, {DPI} dpi, {W*S}x{H*S} px)")
print(f"pdf:    {pdf}")
print(f"drawio: {drawio}")