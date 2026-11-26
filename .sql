SELECT COUNT(*) FROM used_cars;

-- عدد العربيات في كل ماركة
SELECT brand, COUNT(*) AS cars_count
FROM used_cars
GROUP BY brand
ORDER BY cars_count DESC;

-- متوسط السعر حسب نوع الوقود
SELECT fuel_type, ROUND(AVG(price)) AS avg_price
FROM used_cars
GROUP BY fuel_type
ORDER BY avg_price DESC;

-- متوسط السعر حسب سنة الصنع
SELECT make_year, ROUND(AVG(price)) AS avg_price
FROM used_cars
GROUP BY make_year
ORDER BY make_year;