import pandas as pd
import numpy as np

# Load dataset
df = pd.read_csv("data/pre-owned cars.csv")

# 1. Dataset dimensions
print("Dataset shape:", df.shape)

# 2. Missing values
print("\nMissing values per column:")
print(df.isnull().sum())

# 3. Duplicate rows
print("\nDuplicate rows:", df.duplicated().sum())

# 4. Data types
print("\nData types:")
print(df.dtypes)

# 5. Statistical summary
print("\nStatistical summary:")
print(df.describe(include="all").T)

# 6. Sample data
print("\nFirst 5 rows:")
print(df.head())

df_clean = df.copy()
print("Original dataset shape", df_clean.shape)
df_clean = df_clean.drop_duplicates()

print("\nDataset shape before cleaning:")
print(df_clean.isnull().sum())

df_clean = df_clean.dropna(subset=["brand", "model"])

df_clean["engine_capacity(CC)"] = df_clean["engine_capacity(CC)"].fillna(
    df_clean["engine_capacity(CC)"].median()
)

print("\nMissing values after cleaning:")
print(df_clean.isnull().sum())

print("\nDataset shape after cleaning:")
print(df_clean.shape)

print("\nMake year sample:")
print(df_clean[["make_year", "reg_year"]].head(10))

print("\nMake year and reg year info:")
print(df_clean[["make_year", "reg_year"]].describe())


# Check invalid prices
invalid_prices = df_clean[df_clean["price"] <= 0]
print("Invalid prices:", len(invalid_prices))

# Check invalid car manufacturing years
invalid_years = df_clean[
    (df_clean["make_year"] < 1900) |
    (df_clean["make_year"] > 2026)
]
print("Invalid manufacturing years:", len(invalid_years))

# Check invalid mileage
invalid_mileage = df_clean[df_clean["km_driven"] < 0]
print("Invalid mileage:", len(invalid_mileage))

# Check invalid engine capacity
invalid_engine = df_clean[df_clean["engine_capacity(CC)"] <= 0]
print("Invalid engine capacity:", len(invalid_engine))


# Fill missing reg_year
rng = np.random.default_rng(42)

mask = df_clean["reg_year"].isna()
n = mask.sum()

offset = rng.choice([0, 1], size=n, p=[0.91, 0.09])
years = (df_clean.loc[mask, "make_year"].astype(int) + offset).clip(upper=2026)
months = rng.integers(1, 13, size=n)

df_clean.loc[mask, "reg_year"] = (
    "1/" + pd.Series(months, index=years.index).astype(str) + "/" + years.astype(str)
)

print("\nreg_year missing after imputation:", df_clean["reg_year"].isna().sum())


# Save cleaned data
df_clean.to_csv("data/used_cars_cleaned.csv", index=False)

print("\nCleaned data saved successfully!")

# Check the cleaned CSV file
df_check = pd.read_csv("data/used_cars_cleaned.csv")

# Show first 5 rows
print(df_check.head())

# Show rows and columns
print("\nDataset shape:")
print(df_check.shape)

# Check missing values
print("\nMissing values:")
print(df_check.isnull().sum())

df_clean.to_csv("data/used_cars_cleaned.csv", index=False)

if df_check.isnull().sum().sum() == 0:
    print("All missing values are zero")
else:
    print("There are still missing values")
    print(df_check.isnull().sum()[df_check.isnull().sum() > 0])


import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


def load_to_postgres(df):
    out = df.rename(columns={
        "engine_capacity(CC)": "engine_capacity_cc",
        "reg_year": "reg_date",
    }).copy()

    # تحويل التاريخ والأرقام لأنواع الجدول
    out["reg_date"] = pd.to_datetime(out["reg_date"], dayfirst=True)
    for c in ["make_year", "engine_capacity_cc", "km_driven", "price", "overall_cost"]:
        out[c] = out[c].astype(int)

    out = out[[
        "brand", "model", "transmission", "make_year", "reg_date", "fuel_type",
        "engine_capacity_cc", "km_driven", "ownership", "price", "overall_cost",
        "has_insurance", "spare_key", "reg_number", "title",
    ]]

    url = URL.create(
        "postgresql+psycopg2",
        username="postgres",
        password="postgres",
        host="localhost",
        port=5432,
        database="used_car_platform",
    )
    engine = create_engine(url)

    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE used_cars RESTART IDENTITY"))

    out.to_sql("used_cars", engine, if_exists="append",
               index=False, method="multi", chunksize=500)
    print(f"تم تحميل {len(out)} صف في used_cars")


load_to_postgres(df_clean)