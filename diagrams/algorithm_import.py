# -*- coding: utf-8 -*-
"""Схема алгоритма импорта каталога из файла CSV/JSON/XML."""
import sys
sys.dont_write_bytecode = True
from flowchart import Chart

c = Chart(ncols=3, col_w=118, col_gap=14, row_gap=13,
          left_margin=64, right_margin=20, font=9, lh=11, uniform=True)
L, C, R = 0, 1, 2

c.block("start",  C, 1,  "start",    "Начало")
c.block("file",   C, 2,  "data",     "Выбрать файл CSV, JSON или XML")
c.block("parse",  C, 3,  "process",  "Определить формат и разобрать файл")
c.block("d1",     C, 4,  "decision", "Формат верен?")
c.block("err",    L, 5,  "process",  "Зафиксировать ошибку формата в журнале")
c.block("d2",     C, 5,  "decision", "Есть записи?")
c.block("take",   C, 6,  "process",  "Проверить следующую запись")
c.block("d3",     C, 7,  "decision", "Запись верна?")
c.block("skip",   L, 8,  "process",  "Пропустить запись и запомнить ошибку")
c.block("upsert", C, 8,  "process",  "Добавить или обновить запись")
c.block("log",    C, 9,  "process",  "Записать итоги импорта в журнал")
c.block("end",    C, 10, "start",    "Конец")

c.gap_after(8, 18)
c.gap_after(9, 30)
c.layout()
c.draw_blocks()

xc, xl, xr = c.colx[C], c.colx[L], c.colx[R]
x_out = 46            # полоса возврата ветви ошибки формата (левее блоков)
x_loop = 24           # полоса возврата цикла по записям
x_lane = xc - c.col_w / 2 - c.col_gap / 2   # полоса между колонками L и C
y_loop = c.gapy(4, 5, 0.5)                  # вход возврата цикла в основную линию
y_ret = c.gapy(8, 9, 0.78)
y_next = c.gapy(8, 9, 0.28)
y_err = c.gapy(9, 10, 0.6)

c.line([c.bottom("start"), c.top("file")])
c.line([c.bottom("file"), c.top("parse")])
c.line([c.bottom("parse"), c.top("d1")])
p = c.no("d1", xl)
c.line([p, (xl, p[1]), c.top("err")])
c.line([c.bottom("d1"), c.top("d2")])
c.label(xc + 9, (c.bottom("d1")[1] + c.top("d2")[1]) / 2 + 3, "Да", "start")
c.line([c.bottom("d2"), c.top("take")])
c.label(xc + 9, (c.bottom("d2")[1] + c.top("take")[1]) / 2 + 3, "Да", "start")
c.line([c.bottom("take"), c.top("d3")])
p = c.no("d3", xl)
c.line([p, (xl, p[1]), c.top("skip")])
c.line([c.bottom("d3"), c.top("upsert")])
c.label(xc + 9, (c.bottom("d3")[1] + c.top("upsert")[1]) / 2 + 3, "Да", "start")

# ветвь «Нет»: записи кончились -- к записи итогов в журнал
p = c.no("d2", x_lane)
c.line([p, (x_lane, p[1]), (x_lane, y_next), (xc, y_next), c.top("log")])

# возврат цикла: после добавления записи и после пропуска
c.line([c.bottom("upsert"), (xc, y_ret), (x_loop, y_ret),
        (x_loop, y_loop), (xc, y_loop)], arrow=True)
c.line([c.bottom("skip"), (xl, y_ret)])

# ошибка формата: журнал, затем к «Конец»
c.line([c.bottom("err"), (xl, c.gapy(5, 6, 0.5)), (x_out, c.gapy(5, 6, 0.5)),
        (x_out, y_err), (xc, y_err)], arrow=True)

c.line([c.bottom("log"), c.top("end")])

w, h = c.save("algorithm_import.svg")
print(f"import {w:.0f} x {h:.0f} pt")
