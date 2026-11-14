# Модель данных и архитектура системы (единая для диаграмм и текста)

Система: веб-магазин автозапчастей для Tesla. СУБД MySQL, доступ через прямые SQL-запросы (PyMySQL), Flask. Роли: гость, клиент, администратор.

## Сущности БД (физические имена таблиц — snake_case)

1. user (пользователь): user_id PK, email UNIQUE, password_hash, full_name, phone, role ENUM('guest','client','admin'), is_email_confirmed, locale ENUM('ru','en'), discount_percent, created_at
2. car (автомобиль клиента, «Гараж»): car_id PK, user_id FK->user, vin CHAR(17) UNIQUE, model ENUM('Model S','Model 3','Model X','Model Y'), year, nickname
3. category (категория): category_id PK, parent_id FK->category NULL (иерархия), name_ru, name_en
4. part (запчасть): part_id PK, sku (артикул) UNIQUE, category_id FK->category, name_ru, name_en, description, part_status ENUM('original','oem','used') — оригинал/OEM/с разборки, needs_coding BOOLEAN (требует программной привязки), price, currency, weight_kg, photo_path, created_at
5. supplier (поставщик): supplier_id PK, name, contact_email, contact_phone, city
6. stock_item (складской остаток): stock_item_id PK, part_id FK->part, supplier_id FK->supplier, warehouse_code, quantity, reserved_quantity
7. part_compatibility (матрица совместимости): compatibility_id PK, part_id FK->part, model ENUM(...), vin_from CHAR(17), vin_to CHAR(17), note — привязка артикула к диапазонам VIN и модели
8. cart_item (корзина): cart_item_id PK, user_id FK->user, part_id FK->part, quantity, added_at; UNIQUE(user_id, part_id)
9. customer_order (заказ): order_id PK, user_id FK->user, status ENUM('new','paid','shipped','delivered','cancelled'), total_price, currency, currency_rate, shipping_address, created_at
10. order_item (позиция заказа): order_item_id PK, order_id FK->customer_order, part_id FK->part, quantity, unit_price, discount_percent
11. currency_rate (курс валют): rate_id PK, currency CHAR(3), rate_to_base DECIMAL, updated_at
12. import_log (журнал импорта/экспорта): import_id PK, file_name, file_format ENUM('csv','json','xml'), direction ENUM('import','export'), entity, rows_count, admin_id FK->user, created_at
13. report (отчёт): report_id PK, report_type ENUM('receipt','sales','stock'), file_format ENUM('pdf','docx','xlsx'), file_path, admin_id FK->user, created_at

## Связи (для ER Чена, мощности)
- user — car : 1:N (клиент хранит несколько VIN)
- category — part : 1:N; category — category (parent_id) : N:1 иерархия
- part — stock_item : 1:N; supplier — stock_item : 1:N
- part — part_compatibility : 1:N (диапазоны VIN)
- user — cart_item : 1:N; part — cart_item : 1:N
- user — customer_order : 1:N; customer_order — order_item : 1:N; part — order_item : 1:N
- user (admin) — import_log : 1:N; user (admin) — report : 1:N
- currency_rate — самостоятельный справочник (используется при расчёте цены заказа)

## Ключевые процессы (для схем алгоритмов и последовательности)
1. Подбор запчастей по VIN: ввод 17-значного VIN → валидация (длина, символы, WMI Tesla) → определение модели → выборка part_compatibility по диапазону → вывод совместимых деталей с остатками.
2. Оформление заказа: корзина → проверка остатков → расчёт цены (конвертация валюты, персональная скидка) → создание customer_order + order_item в одной транзакции → списание reserved_quantity → уведомление по e-mail.
3. Импорт каталога: выбор файла (CSV/JSON/XML) → разбор формата → валидация строк (артикул уникален, категория существует) → INSERT/UPDATE в part/category → запись в import_log.

## Архитектура (для C4-контекста и развертывания)
- Браузер (гость/клиент/администратор) → веб-приложение Flask (Python) → MySQL; внешние службы: SMTP (подтверждение e-mail), сервис курсов валют.
