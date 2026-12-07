# -*- coding: utf-8 -*-
"""Схема алгоритма оформления заказа.

Единственный источник схемы — algorithm_order_gost.py
(PNG 216 dpi + PDF + .drawio). Этот файл оставлен для старых вызовов
и просто запускает генератор.
"""
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(HERE, "algorithm_order_gost.py"), run_name="__main__")
