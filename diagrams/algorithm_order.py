# -*- coding: utf-8 -*-
"""Схема алгоритма оформления заказа.

Совместимость: единственный источник схемы — gen_order_drawio.py
(.drawio + .svg + .pdf + превью PNG). Этот файл оставлен для старых
вызовов и просто запускает новый генератор.
"""
import os
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(HERE, "gen_order_drawio.py"), run_name="__main__")
