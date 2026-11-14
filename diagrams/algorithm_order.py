# -*- coding: utf-8 -*-
"""Схема алгоритма оформления заказа."""
import sys
sys.dont_write_bytecode = True
from flowchart import Chart

c = Chart(ncols=3, col_w=118, col_gap=20, row_gap=13,
          left_margin=44, right_margin=24, font=9, lh=11, uniform=True)
L, C, R = 0, 1, 2

c.block("start",  C, 1, "start",    "Начало")
c.block("basket", C, 2, "process",  "Получить состав корзины")
c.block("d1",     C, 3, "decision", "Корзина пуста?")
c.block("e1",     R, 4, "process",  "Вывести сообщение о пустой корзине")
c.block("d2",     C, 4, "decision", "Всё в наличии?")
c.block("e2",     L, 5, "process",  "Вывести сообщение о нехватке товара")
c.block("calc",   C, 5, "process",  "Рассчитать цену со скидкой")
c.block("create", C, 6, "process",  "Создать заказ и его позиции")
c.block("res",    C, 7, "process",  "Зарезервировать товары на складе")
c.block("mail",   C, 8, "process",  "Отправить уведомление клиенту")
c.block("end",    C, 9, "start",    "Конец")

c.gap_after(8, 30)
c.layout()
c.draw_blocks()

xc, xl, xr = c.colx[C], c.colx[L], c.colx[R]
x_out = xl - 26
y1, y2 = c.gapy(8, 9, 0.72), c.gapy(8, 9, 0.34)

c.line([c.bottom("start"), c.top("basket")])
c.line([c.bottom("basket"), c.top("d1")])
p = c.yes("d1", xr)
c.line([p, (xr, p[1]), c.top("e1")])
c.line([c.bottom("d1"), c.top("d2")])
c.label(xc + 9, (c.bottom("d1")[1] + c.top("d2")[1]) / 2 + 3, "Нет", "start")
p = c.no("d2", xl)
c.line([p, (xl, p[1]), c.top("e2")])
c.line([c.bottom("d2"), c.top("calc")])
c.label(xc + 9, (c.bottom("d2")[1] + c.top("calc")[1]) / 2 + 3, "Да", "start")
c.line([c.bottom("calc"), c.top("create")])
c.line([c.bottom("create"), c.top("res")])
c.line([c.bottom("res"), c.top("mail")])
c.line([c.bottom("mail"), c.top("end")])

# обходные ветви сходятся к основной линии перед «Конец»
c.line([c.bottom("e1"), (xr, y2), (xc, y2)], arrow=True)
c.line([c.bottom("e2"), (xl, y1), (xc, y1)], arrow=True)

w, h = c.save("algorithm_order.svg")
print(f"order {w:.0f} x {h:.0f} pt")
