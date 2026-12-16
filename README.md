# World Population Analysis

An end-to-end demographic analytics project using **MySQL, Python, Pandas, Matplotlib and Seaborn** to explore global population patterns, population growth, density, urbanisation and regional differences.

## Objectives
- Retrieve country-year demographic indicators from the World Bank API.
- Clean, validate and reshape the data with Pandas.
- Store the cleaned dataset in MySQL.
- Analyse trends with aggregations, joins, CTEs and window functions.
- Generate 8 visualisations for communicating demographic patterns.

## Tech stack
MySQL 8+, Python 3.10+, Pandas, NumPy, Requests, SQLAlchemy, PyMySQL, Matplotlib and Seaborn.

## Data indicators
| Measure | World Bank indicator |
|---|---|
| Total population | SP.POP.TOTL |
| Population growth (%) | SP.POP.GROW |
| Population density | EN.POP.DNST |
| Urban population | SP.URB.TOTL |
| Rural population | SP.RUR.TOTL |
| Life expectancy | SP.DYN.LE00.IN |

## Repository structure
```
world-population-analysis/
├── data/                       # Downloaded CSV (not committed)
├── outputs/charts/             # Generated charts (not committed)
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
├── src/
│   ├── download_data.py
│   ├── load_mysql.py
│   └── analyze.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## Run the project

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/imranalam-123/world-population-analysis.git
cd world-population-analysis
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

2. Download and prepare the data:

```bash
python src/download_data.py
```

3. Create the MySQL schema:

```bash
mysql -u root -p < sql/schema.sql
```

4. Copy `.env.example` to `.env`, then enter your local MySQL credentials. Never commit `.env`.

5. Load the dataset and generate charts:

```bash
python src/load_mysql.py
python src/analyze.py
```

6. Run the SQL analyses in `sql/analysis_queries.sql` using MySQL Workbench or the MySQL command line.

## SQL analysis
The SQL script includes more than 15 queries using aggregations, joins, CTEs and window functions, including `LAG`, `DENSE_RANK`, `ROW_NUMBER` and running totals. Topics include country rankings, regional trends, annual population changes, density, urbanisation, regional population shares, missing data and decade summaries.

## Visualisations
The Python workflow generates charts for:
1. Global population trend
2. Top 10 most populous countries
3. Regional population trend
4. Population density comparison
5. Population growth distribution
6. Urban vs. rural population
7. Urbanisation rates
8. Demographic correlation heatmap

## Data source and methodology
World Bank World Development Indicators API: https://api.worldbank.org/ and https://data.worldbank.org/.

The downloader filters out aggregate regions to avoid double-counting country-level records. Missing indicator values are retained as nulls rather than filled with invented values. Latest available years can differ by indicator. The downloaded row count depends on API coverage and should be measured after running the workflow; no fixed row count is assumed.

## Resume description
**World Population Analysis | MySQL, Python, Pandas, Matplotlib, Seaborn**
- Built an end-to-end demographic analytics workflow integrating World Bank population indicators into a structured country-year dataset using Python and MySQL.
- Developed 15+ SQL analyses using joins, aggregations, CTEs and window functions to investigate population trends, density, growth and urbanisation.
- Created 7+ visualisations with Pandas, Matplotlib and Seaborn to communicate global population patterns and regional disparities.

Verify the actual data volume and generated outputs before claiming specific row counts or chart counts on a resume.


## Automated run
A GitHub Actions workflow is included at `.github/workflows/run-analysis.yml`. It starts a temporary MySQL 8 service, downloads World Bank data, loads the schema and dataset, executes the SQL analysis, generates charts, and uploads the CSV and chart images as a downloadable workflow artifact. It runs on pushes to `main` and can also be started manually from the Actions tab.


## Interactive dashboard

The interactive **Global Population Insights** dashboard is available from the `docs/` folder and is deployed with GitHub Pages. It loads World Bank indicators directly in the browser and provides year, region and country filters, KPI cards, trend charts, regional comparisons and a country detail table.

Dashboard URL: https://imranalam-123.github.io/world-population-analysis/

The first page load downloads indicator series from the World Bank API and may take a short time. An internet connection is required.
