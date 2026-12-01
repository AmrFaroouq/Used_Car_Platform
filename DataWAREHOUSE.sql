
IF OBJECT_ID('dbo.Dim_Car', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Dim_Car (
        car_id INT IDENTITY(1,1) PRIMARY KEY,
        brand NVARCHAR(100),
        model NVARCHAR(150),
        title NVARCHAR(255),
        make_year INT,
        transmission NVARCHAR(50),
        fuel_type NVARCHAR(50),
        engine_capacity_cc INT
    );
END;

-- جدول بُعد الملكية والتسجيل (Dim_Ownership)
IF OBJECT_ID('dbo.Dim_Ownership', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Dim_Ownership (
        ownership_id INT IDENTITY(1,1) PRIMARY KEY,
        reg_year INT,
        ownership NVARCHAR(50),
        has_insurance BIT,
        spare_key BIT,
        reg_number NVARCHAR(100)
    );
END;

-- جدول حقائق المبيعات (Fact_Car_Sales)
IF OBJECT_ID('dbo.Fact_Car_Sales', 'U') IS NULL
BEGIN
    CREATE TABLE dbo.Fact_Car_Sales (
        sale_id INT IDENTITY(1,1) PRIMARY KEY,
        car_id INT NOT NULL,
        ownership_id INT NOT NULL,
        price DECIMAL(18, 2),
        overall_cost DECIMAL(18, 2),
        km_driven INT,
        CONSTRAINT FK_Fact_DimCar FOREIGN KEY (car_id) REFERENCES dbo.Dim_Car(car_id),
        CONSTRAINT FK_Fact_DimOwnership FOREIGN KEY (ownership_id) REFERENCES dbo.Dim_Ownership(ownership_id)
    );
END;

-- ============================================================================
-- 2. تعبئة جداول الأبعاد (DML) بالسجلات الجديدة فقط دون تكرار
-- ============================================================================

-- تعبئة Dim_Car
INSERT INTO dbo.Dim_Car (brand, model, title, make_year, transmission, fuel_type, engine_capacity_cc)
SELECT DISTINCT
    r.brand,
    r.model,
    r.title,
    r.make_year,
    r.transmission,
    r.fuel_type,
    r.[engine_capacity(CC)]
FROM dbo.raw_used_cars r
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.Dim_Car d
    WHERE ISNULL(d.brand, '') = ISNULL(r.brand, '')
      AND ISNULL(d.model, '') = ISNULL(r.model, '')
      AND ISNULL(d.title, '') = ISNULL(r.title, '')
      AND ISNULL(d.make_year, 0) = ISNULL(r.make_year, 0)
      AND ISNULL(d.transmission, '') = ISNULL(r.transmission, '')
      AND ISNULL(d.fuel_type, '') = ISNULL(r.fuel_type, '')
      AND ISNULL(d.engine_capacity_cc, 0) = ISNULL(r.[engine_capacity(CC)], 0)
);

-- تعبئة Dim_Ownership
INSERT INTO dbo.Dim_Ownership (reg_year, ownership, has_insurance, spare_key, reg_number)
SELECT DISTINCT
    r.reg_year,
    r.ownership,
    r.has_insurance,
    r.spare_key,
    r.reg_number
FROM dbo.raw_used_cars r
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.Dim_Ownership o
    WHERE ISNULL(o.reg_year, 0) = ISNULL(r.reg_year, 0)
      AND ISNULL(o.ownership, '') = ISNULL(r.ownership, '')
      AND ISNULL(o.has_insurance, 0) = ISNULL(r.has_insurance, 0)
      AND ISNULL(o.spare_key, 0) = ISNULL(r.spare_key, 0)
      AND ISNULL(o.reg_number, '') = ISNULL(r.reg_number, '')
);

-- ============================================================================
-- 3. تحديث جدول الحقائق (Fact_Car_Sales) وربط المفاتيح الأجنبية (FKs)
-- ============================================================================

TRUNCATE TABLE dbo.Fact_Car_Sales;

INSERT INTO dbo.Fact_Car_Sales (car_id, ownership_id, price, overall_cost, km_driven)
SELECT
    d.car_id,
    o.ownership_id,
    r.price,
    r.overall_cost,
    r.km_driven
FROM dbo.raw_used_cars r
INNER JOIN dbo.Dim_Car d
    ON ISNULL(d.brand, '') = ISNULL(r.brand, '')
   AND ISNULL(d.model, '') = ISNULL(r.model, '')
   AND ISNULL(d.title, '') = ISNULL(r.title, '')
   AND ISNULL(d.make_year, 0) = ISNULL(r.make_year, 0)
   AND ISNULL(d.transmission, '') = ISNULL(r.transmission, '')
   AND ISNULL(d.fuel_type, '') = ISNULL(r.fuel_type, '')
   AND ISNULL(d.engine_capacity_cc, 0) = ISNULL(r.[engine_capacity(CC)], 0)
INNER JOIN dbo.Dim_Ownership o
    ON ISNULL(o.reg_year, 0) = ISNULL(r.reg_year, 0)
   AND ISNULL(o.ownership, '') = ISNULL(r.ownership, '')
   AND ISNULL(o.has_insurance, 0) = ISNULL(r.has_insurance, 0)
   AND ISNULL(o.spare_key, 0) = ISNULL(r.spare_key, 0)
   AND ISNULL(o.reg_number, '') = ISNULL(r.reg_number, '');


