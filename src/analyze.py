"""Exploratory analysis and chart generation."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "world_population.csv"
CHART_DIR = ROOT / "outputs" / "charts"
sns.set_theme(style="whitegrid", palette="deep")

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(CHART_DIR / filename, dpi=180, bbox_inches="tight")
    plt.close()
    print(f"Saved {filename}")

def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError("Run python src/download_data.py first.")
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["population"] = pd.to_numeric(df["population"], errors="coerce")

    print(f"Rows: {len(df):,}")
    print(f"Countries: {df.country_code.nunique():,}")
    print(f"Duplicate country-year keys: {df.duplicated(['country_code','year']).sum()}")
    print("Missing values (%):")
    print((df.isna().mean() * 100).round(2))
    print(df.describe(include="all").transpose())

    # 1. Global population trend
    global_trend = df.groupby("year", as_index=False)["population"].sum(min_count=1)
    plt.figure(figsize=(11, 5))
    sns.lineplot(data=global_trend, x="year", y="population", linewidth=2.5)
    plt.title("Global Population Trend")
    plt.xlabel("Year"); plt.ylabel("Population")
    save_chart("01_global_population_trend.png")

    latest_year = df.loc[df.population.notna(), "year"].max()
    latest = df[df.year.eq(latest_year)].dropna(subset=["population"]).copy()

    # 2. Top 10 populous countries
    top10 = latest.nlargest(10, "population").sort_values("population")
    plt.figure(figsize=(10, 6))
    sns.barplot(data=top10, x="population", y="country_name")
    plt.title(f"10 Most Populous Countries ({int(latest_year)})")
    plt.xlabel("Population"); plt.ylabel("")
    save_chart("02_top_10_populous_countries.png")

    # 3. Regional population trend
    regional = df.dropna(subset=["region", "population"]).groupby(
        ["year", "region"], as_index=False
    )["population"].sum()
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=regional, x="year", y="population", hue="region")
    plt.title("Population Trend by Region")
    plt.xlabel("Year"); plt.ylabel("Population")
    save_chart("03_regional_population_trend.png")

    # 4. Population density
    density = latest.dropna(subset=["population_density"]).nlargest(15, "population_density")
    plt.figure(figsize=(10, 7))
    sns.barplot(data=density.sort_values("population_density"),
                x="population_density", y="country_name")
    plt.title(f"15 Highest Population Densities ({int(latest_year)})")
    plt.xlabel("People per sq. km"); plt.ylabel("")
    save_chart("04_population_density.png")

    # 5. Population growth distribution
    growth = df.dropna(subset=["population_growth_pct"])
    plt.figure(figsize=(10, 5))
    sns.histplot(data=growth, x="population_growth_pct", bins=45, kde=True)
    plt.title("Distribution of Annual Population Growth")
    plt.xlabel("Annual population growth (%)")
    save_chart("05_population_growth_distribution.png")

    # 6. Urban vs rural population
    urban_rural = df.groupby("year", as_index=False)[
        ["urban_population", "rural_population"]
    ].sum(min_count=1).melt(
        id_vars="year", var_name="settlement_type", value_name="population"
    )
    plt.figure(figsize=(11, 5))
    sns.lineplot(data=urban_rural, x="year", y="population", hue="settlement_type")
    plt.title("Global Urban and Rural Population")
    plt.xlabel("Year"); plt.ylabel("Population")
    save_chart("06_urban_vs_rural_population.png")

    # 7. Urbanisation rate
    urban = latest.dropna(subset=["urbanisation_pct"]).nlargest(15, "urbanisation_pct")
    plt.figure(figsize=(10, 7))
    sns.barplot(data=urban.sort_values("urbanisation_pct"),
                x="urbanisation_pct", y="country_name")
    plt.title(f"15 Highest Urbanisation Rates ({int(latest_year)})")
    plt.xlabel("Urban population (% of total)"); plt.ylabel("")
    save_chart("07_urbanisation_rate.png")

    # 8. Demographic correlation heatmap
    numeric_cols = [
        "population", "population_growth_pct", "population_density",
        "urban_population", "rural_population", "life_expectancy", "urbanisation_pct"
    ]
    corr = latest[numeric_cols].corr(numeric_only=True)
    plt.figure(figsize=(10, 7))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0)
    plt.title(f"Demographic Indicator Correlations ({int(latest_year)})")
    save_chart("08_demographic_correlation_heatmap.png")
    print(f"Charts saved in {CHART_DIR}")

if __name__ == "__main__":
    main()
