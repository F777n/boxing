-- ============================================================
-- Скрипт для PostgreSQL (pgAdmin → Query Tool)
-- Проект: интернет-магазин боксёрских принадлежностей (boxing)
-- ============================================================
--
-- ВАЖНО (Django):
--   Обычно таблицы создаёт команда:  python manage.py migrate
--   Этот скрипт нужен, если в отчёте требуют SQL вручную
--   или только для создания пустой базы данных.
--
-- ============================================================
-- ШАГ 1. Создать базу (выполнить на сервере postgres, БД postgres)
-- ============================================================

-- Если база уже есть — эту строку пропустите.
CREATE DATABASE "db-boxing-yp"
    WITH ENCODING 'UTF8'
    LC_COLLATE = 'Russian_Russia.1251'
    LC_CTYPE = 'Russian_Russia.1251'
    TEMPLATE template0;

-- Подключитесь в pgAdmin к базе db-boxing-yp, затем выполняйте ШАГ 2.


-- ============================================================
-- ШАГ 2. Таблицы приложения shop (логическая → физическая модель)
-- ============================================================

-- Удаление (только если пересоздаёте с нуля; порядок из-за FK)
-- DROP TABLE IF EXISTS shop_orderitem CASCADE;
-- DROP TABLE IF EXISTS shop_order CASCADE;
-- DROP TABLE IF EXISTS shop_product CASCADE;
-- DROP TABLE IF EXISTS shop_customer CASCADE;
-- DROP TABLE IF EXISTS shop_brand CASCADE;
-- DROP TABLE IF EXISTS shop_category CASCADE;


-- 1. Категории
CREATE TABLE shop_category (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);

COMMENT ON TABLE shop_category IS 'Категории товаров (перчатки, защита и т.д.)';


-- 2. Бренды
CREATE TABLE shop_brand (
    id      BIGSERIAL PRIMARY KEY,
    name    VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(80)  NOT NULL
);

COMMENT ON TABLE shop_brand IS 'Производители боксёрской экипировки';


-- 3. Товары
CREATE TABLE shop_product (
    id          BIGSERIAL PRIMARY KEY,
    name        VARCHAR(150)   NOT NULL,
    category_id BIGINT         NOT NULL REFERENCES shop_category(id) ON DELETE RESTRICT,
    brand_id    BIGINT         NOT NULL REFERENCES shop_brand(id)    ON DELETE RESTRICT,
    price       NUMERIC(10, 2) NOT NULL,
    stock       INTEGER        NOT NULL DEFAULT 0 CHECK (stock >= 0),
    description TEXT           NOT NULL DEFAULT ''
);

CREATE INDEX shop_product_category_id_idx ON shop_product (category_id);
CREATE INDEX shop_product_brand_id_idx    ON shop_product (brand_id);

COMMENT ON TABLE shop_product IS 'Товары магазина';


-- 4. Клиенты
CREATE TABLE shop_customer (
    id        BIGSERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    phone     VARCHAR(20)  NOT NULL,
    email     VARCHAR(254) NOT NULL DEFAULT '',
    city      VARCHAR(80)  NOT NULL
);

COMMENT ON TABLE shop_customer IS 'Покупатели';


-- 5. Заказы
CREATE TABLE shop_order (
    id          BIGSERIAL PRIMARY KEY,
    customer_id BIGINT      NOT NULL REFERENCES shop_customer(id) ON DELETE CASCADE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    status      VARCHAR(20) NOT NULL DEFAULT 'new'
        CHECK (status IN ('new', 'paid', 'sent', 'done'))
);

CREATE INDEX shop_order_customer_id_idx ON shop_order (customer_id);

COMMENT ON TABLE shop_order IS 'Заказы клиентов';


-- 6. Позиции заказа
CREATE TABLE shop_orderitem (
    id         BIGSERIAL PRIMARY KEY,
    order_id   BIGINT  NOT NULL REFERENCES shop_order(id)   ON DELETE CASCADE,
    product_id BIGINT  NOT NULL REFERENCES shop_product(id) ON DELETE RESTRICT,
    quantity   INTEGER NOT NULL DEFAULT 1 CHECK (quantity >= 1)
);

CREATE INDEX shop_orderitem_order_id_idx   ON shop_orderitem (order_id);
CREATE INDEX shop_orderitem_product_id_idx ON shop_orderitem (product_id);

COMMENT ON TABLE shop_orderitem IS 'Состав заказа (товар + количество)';


-- ============================================================
-- ШАГ 3. Примеры данных (для демонстрации в отчёте)
-- ============================================================

INSERT INTO shop_category (name, description) VALUES
    ('Перчатки', 'Боксёрские и тренировочные перчатки'),
    ('Защита', 'Шлемы, капы, бинты'),
    ('Инвентарь', 'Груши, лапы, скакалки');

INSERT INTO shop_brand (name, country) VALUES
    ('Everlast', 'США'),
    ('Venum', 'Таиланд'),
    ('Green Hill', 'Россия');

INSERT INTO shop_product (name, category_id, brand_id, price, stock, description) VALUES
    ('Перчатки 12 oz', 1, 1, 4990.00, 15, 'Для спарринга'),
    ('Бинты 4.5 м', 2, 3, 590.00, 50, 'Хлопок'),
    ('Боксёрская груша 40 кг', 3, 2, 8500.00, 8, 'Наполнитель в комплекте');

INSERT INTO shop_customer (full_name, phone, email, city) VALUES
    ('Иванов Иван', '+79001234567', 'ivanov@mail.ru', 'Москва'),
    ('Петров Пётр', '+79007654321', '', 'Казань');

INSERT INTO shop_order (customer_id, status) VALUES
    (1, 'new'),
    (2, 'paid');

INSERT INTO shop_orderitem (order_id, product_id, quantity) VALUES
    (1, 1, 1),
    (1, 2, 2),
    (2, 3, 1);


-- ============================================================
-- ШАГ 4. Проверка
-- ============================================================

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name LIKE 'shop_%'
ORDER BY table_name;

-- SELECT * FROM shop_product;
