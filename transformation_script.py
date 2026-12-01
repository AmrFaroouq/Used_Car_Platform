import logging
import sys
import numpy as np
import pandas as pd

# إعداد سجل العمليات (Logging)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("/opt/airflow/logs/pipeline.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("used_car_transformation")


def transform_used_cars(
    input_path: str = "/opt/airflow/data/pre-owned cars.csv",
    output_path: str = "/opt/airflow/data/used_cars_cleaned.csv",
) -> str:
    try:
        logger.info(f"Reading raw dataset from: {input_path}")
        df_clean = pd.read_csv(input_path)

        # توحيد أسماء الأعمدة (حروف صغيرة واستبدال المسافات بـ _)
        df_clean.columns = df_clean.columns.str.strip().str.replace(" ", "_").str.lower()
        logger.info(f"Initial dataset shape: {df_clean.shape}")

        # 1. حذف الصفوف المكررة والصفوف التي تفتقد الماركة أو الموديل
        df_clean = df_clean.drop_duplicates()
        df_clean = df_clean.dropna(subset=["brand", "model"])

        # 2. تعويض القيم المفقودة في سعة المحرك بالوسيط (Median)
        df_clean["engine_capacity(cc)"] = df_clean["engine_capacity(cc)"].fillna(
            df_clean["engine_capacity(cc)"].median()
        )

        # 3. استبعاد القيم غير المنطقية (الأسعار، سنوات الصنع، الكيلومترات، وسعة المحرك)
        df_clean = df_clean[
            (df_clean["price"] > 0)
            & (df_clean["make_year"].between(1900, 2026))
            & (df_clean["km_driven"] >= 0)
            & (df_clean["engine_capacity(cc)"] > 0)
        ]

        # 4. توحيد عمود reg_year كسنة رقمية صحيحة وتعويض القيم المفقودة منه
        parsed_years = pd.to_datetime(df_clean["reg_year"], errors="coerce").dt.year
        df_clean["reg_year"] = parsed_years.fillna(
            pd.to_numeric(df_clean["reg_year"], errors="coerce")
        )

        rng = np.random.default_rng(42)
        mask = df_clean["reg_year"].isna()
        n = mask.sum()

        if n > 0:
            offset = rng.choice([0, 1], size=n, p=[0.91, 0.09])
            df_clean.loc[mask, "reg_year"] = (
                df_clean.loc[mask, "make_year"].astype(int) + offset
            ).clip(upper=2026)

        df_clean["reg_year"] = df_clean["reg_year"].astype(int)

        # 5. توحيد القيم المنطقية (has_insurance و spare_key) إلى 1 و 0
        for col in ["has_insurance", "spare_key"]:
            if col in df_clean.columns:
                df_clean[col] = (
                    df_clean[col]
                    .astype(str)
                    .str.strip()
                    .str.lower()
                    .map({"true": 1, "yes": 1, "1": 1, "false": 0, "no": 0, "0": 0})
                    .fillna(0)
                    .astype(int)
                )

        # 6. حفظ الملف النظيف النهائي
        df_clean.to_csv(output_path, index=False)
        logger.info(f"Cleaned dataset saved to {output_path} | Final shape: {df_clean.shape}")

        return output_path

    except FileNotFoundError:
        logger.error(f"Input file not found: {input_path}")
        raise
    except Exception as e:
        logger.error(f"Error during transformation: {e}")
        raise


if __name__ == "__main__":
    # للتجربة المحلية المباشرة على Windows غيّر المسارين إلى "data/pre-owned cars.csv" و "data/used_cars_cleaned.csv"
    transform_used_cars()