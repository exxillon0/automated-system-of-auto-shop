#!/usr/bin/env python3
# Генератор логической и физической схем БД (Graphviz/neato, фиксированная сетка).
# Запуск: python3 gen_schemas.py && ./render.sh logical.pdf 1.0 11 && ./render.sh physical.pdf 1.0 10
import subprocess, os

D = os.path.dirname(os.path.abspath(__file__))

LOGICAL = {
 'user': ('Пользователь', ['PK user_id', 'email (UQ)', 'password_hash', 'full_name, phone', 'role', 'discount_percent', 'locale']),
 'car': ('Автомобиль (Гараж)', ['PK car_id', 'FK user_id', 'vin (UQ)', 'model, year']),
 'category': ('Категория', ['PK category_id', 'FK parent_id', 'name_ru, name_en']),
 'part': ('Запчасть', ['PK part_id', 'FK category_id', 'sku (UQ)', 'name_ru, name_en', 'part_status', 'needs_coding', 'price, currency']),
 'supplier': ('Поставщик', ['PK supplier_id', 'name', 'contact_email, phone', 'city']),
 'stock_item': ('Складской остаток', ['PK stock_item_id', 'FK part_id', 'FK supplier_id', 'warehouse_code', 'quantity, reserved_quantity']),
 'part_compatibility': ('Совместимость', ['PK compatibility_id', 'FK part_id', 'model', 'vin_from, vin_to']),
 'cart_item': ('Позиция корзины', ['PK cart_item_id', 'FK user_id', 'FK part_id', 'quantity']),
 'customer_order': ('Заказ', ['PK order_id', 'FK user_id', 'status', 'total_price, currency', 'currency_rate', 'shipping_address']),
 'order_item': ('Позиция заказа', ['PK order_item_id', 'FK order_id', 'FK part_id', 'quantity', 'unit_price', 'discount_percent']),
 'currency_rate': ('Курс валют', ['PK rate_id', 'currency (UQ)', 'rate_to_base']),
 'import_log': ('Журнал импорта', ['PK import_id', 'FK admin_id', 'file_name, file_format', 'direction, entity', 'rows_count']),
 'report': ('Отчёт', ['PK report_id', 'FK admin_id', 'report_type, file_format', 'file_path']),
}

PHYSICAL = {
 'user': [('user_id', 'BIGINT', 'PK'), ('email', 'VARCHAR(255)', 'UQ'), ('password_hash', 'VARCHAR(255)', ''), ('full_name', 'VARCHAR(255)', ''), ('phone', 'VARCHAR(32)', ''), ('role', "ENUM('guest','client','admin')", ''), ('is_email_confirmed', 'BOOLEAN', ''), ('locale', "ENUM('ru','en')", ''), ('discount_percent', 'TINYINT', ''), ('created_at', 'DATETIME', '')],
 'car': [('car_id', 'BIGINT', 'PK'), ('user_id', 'BIGINT', 'FK'), ('vin', 'CHAR(17)', 'UQ'), ('model', "ENUM('Model S','Model 3','Model X','Model Y')", ''), ('year', 'SMALLINT', ''), ('nickname', 'VARCHAR(64)', '')],
 'category': [('category_id', 'INT', 'PK'), ('parent_id', 'INT', 'FK'), ('name_ru', 'VARCHAR(128)', ''), ('name_en', 'VARCHAR(128)', '')],
 'part': [('part_id', 'BIGINT', 'PK'), ('sku', 'VARCHAR(64)', 'UQ'), ('category_id', 'INT', 'FK'), ('name_ru', 'VARCHAR(255)', ''), ('name_en', 'VARCHAR(255)', ''), ('description', 'TEXT', ''), ('part_status', "ENUM('original','oem','used')", ''), ('needs_coding', 'BOOLEAN', ''), ('price', 'DECIMAL(10,2)', ''), ('currency', 'CHAR(3)', ''), ('weight_kg', 'DECIMAL(6,2)', ''), ('photo_path', 'VARCHAR(255)', ''), ('created_at', 'DATETIME', '')],
 'supplier': [('supplier_id', 'INT', 'PK'), ('name', 'VARCHAR(128)', ''), ('contact_email', 'VARCHAR(255)', ''), ('contact_phone', 'VARCHAR(32)', ''), ('city', 'VARCHAR(64)', '')],
 'stock_item': [('stock_item_id', 'BIGINT', 'PK'), ('part_id', 'BIGINT', 'FK'), ('supplier_id', 'INT', 'FK'), ('warehouse_code', 'VARCHAR(32)', ''), ('quantity', 'INT', ''), ('reserved_quantity', 'INT', '')],
 'part_compatibility': [('compatibility_id', 'BIGINT', 'PK'), ('part_id', 'BIGINT', 'FK'), ('model', "ENUM('Model S','3','X','Y')", ''), ('vin_from', 'CHAR(17)', ''), ('vin_to', 'CHAR(17)', ''), ('note', 'VARCHAR(255)', '')],
 'cart_item': [('cart_item_id', 'BIGINT', 'PK'), ('user_id', 'BIGINT', 'FK'), ('part_id', 'BIGINT', 'FK'), ('quantity', 'INT', ''), ('added_at', 'DATETIME', '')],
 'customer_order': [('order_id', 'BIGINT', 'PK'), ('user_id', 'BIGINT', 'FK'), ('status', "ENUM('new','paid','shipped','delivered','cancelled')", ''), ('total_price', 'DECIMAL(10,2)', ''), ('currency', 'CHAR(3)', ''), ('currency_rate', 'DECIMAL(8,4)', ''), ('shipping_address', 'VARCHAR(255)', ''), ('created_at', 'DATETIME', '')],
 'order_item': [('order_item_id', 'BIGINT', 'PK'), ('order_id', 'BIGINT', 'FK'), ('part_id', 'BIGINT', 'FK'), ('quantity', 'INT', ''), ('unit_price', 'DECIMAL(10,2)', ''), ('discount_percent', 'TINYINT', '')],
 'currency_rate': [('rate_id', 'INT', 'PK'), ('currency', 'CHAR(3)', 'UQ'), ('rate_to_base', 'DECIMAL(8,4)', ''), ('updated_at', 'DATETIME', '')],
 'import_log': [('import_id', 'BIGINT', 'PK'), ('file_name', 'VARCHAR(255)', ''), ('file_format', "ENUM('csv','json','xml')", ''), ('direction', "ENUM('import','export')", ''), ('entity', 'VARCHAR(64)', ''), ('rows_count', 'INT', ''), ('admin_id', 'BIGINT', 'FK'), ('created_at', 'DATETIME', '')],
 'report': [('report_id', 'BIGINT', 'PK'), ('report_type', "ENUM('receipt','sales','stock')", ''), ('file_format', "ENUM('pdf','docx','xlsx')", ''), ('file_path', 'VARCHAR(255)', ''), ('admin_id', 'BIGINT', 'FK'), ('created_at', 'DATETIME', '')],
}

EDGES = [
 ('car', 'user', 'N:1'), ('category', 'category', 'N:1 родитель'), ('part', 'category', 'N:1'),
 ('stock_item', 'part', 'N:1'), ('stock_item', 'supplier', 'N:1'), ('part_compatibility', 'part', 'N:1'),
 ('cart_item', 'user', 'N:1'), ('cart_item', 'part', 'N:1'), ('customer_order', 'user', 'N:1'),
 ('order_item', 'customer_order', 'N:1'), ('order_item', 'part', 'N:1'),
 ('import_log', 'user', 'N:1 админ'), ('report', 'user', 'N:1 админ'),
]

# позиции (столбец, строка) сетки: слева направо, сверху вниз
POS_LOGICAL = {
 'category': (0, 0), 'user': (1, 0), 'supplier': (2, 0),
 'part': (0, 1), 'car': (1, 1), 'import_log': (2, 1),
 'stock_item': (0, 2), 'part_compatibility': (1, 2), 'cart_item': (2, 2),
 'customer_order': (1, 3), 'report': (2, 3),
 'order_item': (1, 4), 'currency_rate': (2, 4),
}
POS_PHYSICAL = {
 'user': (0, 0), 'category': (1, 0), 'supplier': (2, 0), 'currency_rate': (3, 0),
 'car': (0, 1), 'part': (1, 1), 'import_log': (2, 1), 'report': (3, 1),
 'stock_item': (0, 2), 'part_compatibility': (1, 2), 'cart_item': (2, 2), 'customer_order': (3, 2),
 'order_item': (1, 3),
}

FONT = 'Liberation Sans'


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def logical_node(name, cap, rows):
    s = f'  {name} [label=<\n   <TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="3">\n'
    s += f'    <TR><TD BGCOLOR="#2C5F8D"><FONT COLOR="white"><B>{name}</B> — {esc(cap)}</FONT></TD></TR>\n'
    for r in rows:
        s += f'    <TR><TD ALIGN="LEFT">{esc(r)}</TD></TR>\n'
    s += '   </TABLE>>];\n'
    return s


def physical_node(name, cols):
    s = f'  {name} [label=<\n   <TABLE BORDER="0" CELLBORDER="1" CELLSPACING="0" CELLPADDING="2">\n'
    s += f'    <TR><TD BGCOLOR="#2C5F8D"><FONT COLOR="white"><B>{name}</B></FONT></TD></TR>\n'
    for cname, ctype, key in cols:
        pre = f'<B>{key}</B> ' if key else ''
        s += f'    <TR><TD ALIGN="LEFT">{pre}{esc(cname)} <FONT POINT-SIZE="9">{esc(ctype)}</FONT></TD></TR>\n'
    s += '   </TABLE>>];\n'
    return s


def build(schema, tables_fn, pos, pitch_x, pitch_y, fname, fontsize):
    lines = ['digraph G {\n layout=neato; splines=spline; overlap=false; esep="+10";\n']
    lines.append(f' node [shape=plaintext, fontname="{FONT}", fontsize={fontsize}];\n')
    lines.append(f' edge [fontname="{FONT}", fontsize=9, color="#2C5F8D", penwidth=1.2];\n')
    for name, spec in schema.items():
        lines.append(tables_fn(name, *spec) if isinstance(spec, tuple) else tables_fn(name, spec))
        c, r = pos[name]
        lines.append(f'  {name} [pos="{c * pitch_x * 72},{-r * pitch_y * 72}!"];\n')
    for a, b, lbl in EDGES:
        lines.append(f'  {a} -> {b} [label="{lbl}", arrowhead=crow, arrowtail=none, dir=both];\n')
    lines.append('}\n')
    dot = os.path.join(D, fname + '.dot')
    with open(dot, 'w') as f:
        f.write(''.join(lines))
    subprocess.run(['neato', '-n2', '-Tpdf', dot, '-o', os.path.join(D, fname + '.pdf')], cwd=D, check=True)


build(LOGICAL, logical_node, POS_LOGICAL, 2.4, 2.3, 'logical', 12)
build(PHYSICAL, physical_node, POS_PHYSICAL, 2.55, 3.15, 'physical', 10)

for f in ('logical', 'physical'):
    out = subprocess.run(['pdfinfo', f + '.pdf'], cwd=D, capture_output=True, text=True).stdout
    print(f, [l for l in out.splitlines() if 'Page size' in l])
