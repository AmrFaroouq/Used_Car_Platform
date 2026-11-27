
DROP SCHEMA IF EXISTS dw CASCADE;
CREATE SCHEMA dw;

-- ============ 1) Dim_Car ============
CREATE TABLE dw.dim_car (
    car_id              INTEGER PRIMARY KEY,
    brand               VARCHAR(20)  NOT NULL,
    model               VARCHAR(100) NOT NULL,
    title               VARCHAR(150) NOT NULL,
    make_year           SMALLINT     NOT NULL,
    transmission        VARCHAR(15)  NOT NULL,
    fuel_type           VARCHAR(15)  NOT NULL,
    engine_capacity_cc  INTEGER      NOT NULL
);

-- ============ 2) Dim_Ownership ============
CREATE TABLE dw.dim_ownership (
    ownership_id   INTEGER PRIMARY KEY,
    reg_date       DATE        NOT NULL,   
    ownership      VARCHAR(15) NOT NULL,
    has_insurance  BOOLEAN     NOT NULL,
    spare_key      VARCHAR(3)  NOT NULL,
    reg_number     VARCHAR(10) NOT NULL
);

-- ============ 3) Fact_Car_Sales ============
CREATE TABLE dw.fact_car_sales (
    car_id        INTEGER NOT NULL REFERENCES dw.dim_car (car_id),
    ownership_id  INTEGER NOT NULL REFERENCES dw.dim_ownership (ownership_id),
    price         INTEGER NOT NULL,
    overall_cost  INTEGER NOT NULL,
    km_driven     INTEGER NOT NULL,
    PRIMARY KEY (car_id, ownership_id)
);

CREATE INDEX idx_fact_ownership ON dw.fact_car_sales (ownership_id);


INSERT INTO dw.dim_car (car_id, brand, model, title, make_year,
    transmission, fuel_type, engine_capacity_cc)
SELECT car_id, brand, model, title, make_year,
    transmission, fuel_type, engine_capacity_cc
FROM used_cars;

INSERT INTO dw.dim_ownership (ownership_id, reg_date, ownership,
    has_insurance, spare_key, reg_number)
SELECT car_id, reg_date, ownership,
    has_insurance, spare_key, reg_number
FROM used_cars;

INSERT INTO dw.fact_car_sales (car_id, ownership_id, price, overall_cost, km_driven)
SELECT car_id, car_id, price, overall_cost, km_driven
FROM used_cars;


SELECT 'used_cars'       AS tbl, COUNT(*) FROM used_cars
UNION ALL SELECT 'dim_car',         COUNT(*) FROM dw.dim_car
UNION ALL SELECT 'dim_ownership',   COUNT(*) FROM dw.dim_ownership
UNION ALL SELECT 'fact_car_sales',  COUNT(*) FROM dw.fact_car_sales;

SELECT
    c.brand,
    o.ownership,
    COUNT(*)            AS cars_count,
    ROUND(AVG(f.price)) AS avg_price
FROM dw.fact_car_sales f
JOIN dw.dim_car       c ON c.car_id       = f.car_id
JOIN dw.dim_ownership o ON o.ownership_id = f.ownership_id
GROUP BY c.brand, o.ownership
ORDER BY c.brand, o.ownership;


SELECT 'dim_car' AS tbl, COUNT(*) FROM dw.dim_car
UNION ALL SELECT 'dim_ownership', COUNT(*) FROM dw.dim_ownership
UNION ALL SELECT 'fact_car_sales', COUNT(*) FROM dw.fact_car_sales;


SELECT c.brand, c.fuel_type, ROUND(AVG(f.price)) AS avg_price
FROM dw.fact_car_sales f
JOIN dw.dim_car c ON c.car_id = f.car_id
GROUP BY c.brand, c.fuel_type
ORDER BY avg_price DESC;


SELECT o.ownership, o.has_insurance, ROUND(AVG(f.price)) AS avg_price
FROM dw.fact_car_sales f
JOIN dw.dim_ownership o ON o.ownership_id = f.ownership_id
GROUP BY o.ownership, o.has_insurance
ORDER BY o.ownership;