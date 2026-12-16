"""Download World Bank population indicators into a clean country-year CSV."""
from pathlib import Path
import requests
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
OUTPUT = DATA_DIR / "world_population.csv"
START_YEAR, END_YEAR = 1960, 2024

INDICATORS = {
    "population": "SP.POP.TOTL",
    "population_growth_pct": "SP.POP.GROW",
    "population_density": "EN.POP.DNST",
    "urban_population": "SP.URB.TOTL",
    "rural_population": "SP.RUR.TOTL",
    "life_expectancy": "SP.DYN.LE00.IN",
}

def fetch_indicator(name: str, code: str) -> pd.DataFrame:
    """Fetch all pages for one indicator from the World Bank API."""
    url = f"https://api.worldbank.org/v2/country/all/indicator/{code}"
    params = {"format": "json", "per_page": 20000, "date": f"{START_YEAR}:{END_YEAR}"}
    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list) or len(payload) < 2 or payload[1] is None:
        raise RuntimeError(f"No usable data returned for {code}")
    rows = list(payload[1])
    pages = int(payload[0].get("pages", 1))
    for page in range(2, pages + 1):
        page_params = {**params, "page": page}
        page_response = requests.get(url, params=page_params, timeout=60)
        page_response.raise_for_status()
        page_payload = page_response.json()
        if len(page_payload) > 1 and page_payload[1]:
            rows.extend(page_payload[1])

    records = []
    for item in rows:
        country = item.get("country") or {}
        region = item.get("region") or {}
        records.append({
            "country_code": item.get("countryiso3code"),
            "country_name": country.get("value"),
            "region": region.get("value"),
            "year": item.get("date"),
            name: item.get("value"),
        })
    df = pd.DataFrame(records)
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df[name] = pd.to_numeric(df[name], errors="coerce")
    return df

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    combined = None
    for name, code in INDICATORS.items():
        print(f"Fetching {name} ({code})...")
        current = fetch_indicator(name, code)
        if combined is None:
            combined = current
        else:
            combined = combined.merge(
                current[["country_code", "year", name]],
                on=["country_code", "year"], how="outer"
            )

    # Remove World Bank aggregate entities to prevent double-counting.
    combined = combined[
        combined["country_code"].notna()
        & combined["country_code"].astype(str).str.len().eq(3)
        & combined["region"].ne("Aggregates")
    ].copy()

    # Enrich with income group and authoritative country-region metadata.
    country_response = requests.get(
        "https://api.worldbank.org/v2/country",
        params={"format": "json", "per_page": 400}, timeout=60
    )
    country_response.raise_for_status()
    country_payload = country_response.json()
    country_rows = country_payload[1] if len(country_payload) > 1 and country_payload[1] else []
    metadata = [{
        "country_code": c.get("id"),
        "income_group": (c.get("incomeLevel") or {}).get("value"),
        "api_region": (c.get("region") or {}).get("value"),
    } for c in country_rows]
    combined = combined.merge(pd.DataFrame(metadata), on="country_code", how="left")
    combined["region"] = combined["api_region"].fillna(combined["region"])
    combined.drop(columns=["api_region"], inplace=True)

    # Filter again after metadata enrichment: the API region field can reintroduce
    # aggregate entities (for example, World and income-group totals).
    combined = combined[
        combined["region"].ne("Aggregates")
        & combined["income_group"].ne("Aggregates")
    ].copy()

    combined["year"] = combined["year"].astype("Int64")
    combined = combined.dropna(subset=["country_code", "year"])
    combined["year"] = combined["year"].astype(int)
    combined = combined.drop_duplicates(["country_code", "year"]).sort_values(
        ["country_name", "year"]
    )
    combined["urbanisation_pct"] = (
        combined["urban_population"] / combined["population"] * 100
    ).where(combined["population"].gt(0))

    columns = [
        "country_code", "country_name", "region", "income_group", "year",
        "population", "population_growth_pct", "population_density",
        "urban_population", "rural_population", "life_expectancy", "urbanisation_pct"
    ]
    combined = combined[columns]
    combined.to_csv(OUTPUT, index=False)
    print(f"Saved {OUTPUT}")
    print(f"Rows: {len(combined):,} | Countries: {combined.country_code.nunique():,}")
    print(f"Year range: {combined.year.min()}–{combined.year.max()}")
    print(f"Duplicate country-year keys: {combined.duplicated(['country_code','year']).sum()}")
    print("Missing-value percentage:")
    print((combined.isna().mean() * 100).round(2).sort_values(ascending=False))

if __name__ == "__main__":
    main()
