"""Load the cleaned CSV into MySQL."""
from pathlib import Path
import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "world_population.csv"

def main():
    load_dotenv(ROOT / ".env")
    required = ["MYSQL_HOST", "MYSQL_PORT", "MYSQL_USER", "MYSQL_PASSWORD", "MYSQL_DATABASE"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise EnvironmentError(f"Missing .env settings: {', '.join(missing)}")
    if not CSV_PATH.exists():
        raise FileNotFoundError("Run python src/download_data.py first.")

    url = (
        f"mysql+pymysql://{os.getenv('MYSQL_USER')}:{os.getenv('MYSQL_PASSWORD')}"
        f"@{os.getenv('MYSQL_HOST')}:{os.getenv('MYSQL_PORT')}/{os.getenv('MYSQL_DATABASE')}"
    )
    engine = create_engine(url, pool_pre_ping=True)
    df = pd.read_csv(CSV_PATH)
    df["year"] = df["year"].astype("int16")
    for col in ["population", "urban_population", "rural_population"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").round().astype("Int64")

    with engine.begin() as connection:
        connection.execute(text("DELETE FROM population_data"))
    df.to_sql("population_data", con=engine, if_exists="append",
              index=False, chunksize=1000, method="multi")

    with engine.connect() as connection:
        count = connection.execute(text("SELECT COUNT(*) FROM population_data")).scalar()
        countries = connection.execute(
            text("SELECT COUNT(DISTINCT country_code) FROM population_data")
        ).scalar()
    print(f"Loaded {count:,} rows across {countries:,} countries.")

if __name__ == "__main__":
    main()
