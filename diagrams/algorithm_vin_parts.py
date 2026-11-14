# -*- coding: utf-8 -*-
"""Схема алгоритма подбора запчастей по VIN-коду."""
import sys
sys.dont_write_bytecode = True
from flowchart import Chart

c = Chart(ncols=3, col_w=118, col_gap=20, row_gap=13,
          left_margin=44, right_margin=24, font=9, lh=11, uniform=True)
L, C, R = 0, 1, 2

c.block("start", C, 1, "start",    "Начало")
c.block("vin",   C, 2, "data",     "Ввести VIN-код")
c.block("chk",   C, 3, "process",  "Проверить формат VIN-кода")
c.block("d1",    C, 4, "decision", "VIN верен?")
c.block("err",   L, 5, "process",  "Вывести сообщение об ошибке ввода")
c.block("model", C, 5, "process",  "Определить модель автомобиля")
c.block("find",  C, 6, "process",  "Найти диапазоны совместимости")
c.block("d2",    C, 7, "decision", "Нет деталей?")
c.block("none",  R, 8, "process",  "Вывести сообщение об отсутствии деталей")
c.block("list",  C, 8, "process",  "Вывести детали с остатками и ценами")
c.block("end",   C, 9, "start",    "Конец")

c.gap_after(8, 30)
c.layout()
c.draw_blocks()

xc, xl, xr = c.colx[C], c.colx[L], c.colx[R]
y_l, y_r = c.gapy(8, 9, 0.72), c.gapy(8, 9, 0.34)

c.line([c.bottom("start"), c.top("vin")])
c.line([c.bottom("vin"), c.top("chk")])
c.line([c.bottom("chk"), c.top("d1")])
p = c.no("d1", xl)
c.line([p, (xl, p[1]), c.top("err")])
c.line([c.bottom("d1"), c.top("model")])
c.label(xc + 9, (c.bottom("d1")[1] + c.top("model")[1]) / 2 + 3, "Да", "start")
c.line([c.bottom("model"), c.top("find")])
c.line([c.bottom("find"), c.top("d2")])
p = c.yes("d2", xr)
c.line([p, (xr, p[1]), c.top("none")])
c.line([c.bottom("d2"), c.top("list")])
c.label(xc + 9, (c.bottom("d2")[1] + c.top("list")[1]) / 2 + 3, "Да", "start")
c.line([c.bottom("list"), c.top("end")])

# ветви ошибок сходятся к основной линии перед «Конец»
c.line([c.bottom("err"), (xl, y_l), (xc, y_l)], arrow=True)
c.line([c.bottom("none"), (xr, y_r), (xc, y_r)], arrow=True)

w, h = c.save("algorithm_vin_parts.svg")
print(f"vin_parts {w:.0f} x {h:.0f} pt")
