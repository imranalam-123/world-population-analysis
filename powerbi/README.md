# Power BI Dashboard Starter Kit

This folder contains the model, measures, theme and layout specification for a Power BI report built from the project's World Bank dataset.

## 1. Get the data

Run the repository workflow and download the `world-population-analysis-results` artifact from the successful GitHub Actions run. Extract `data/world_population.csv` to a local folder.

The earlier verified artifact contained 16,965 rows, including 2,860 World Bank aggregate rows. The downloader now filters aggregates again after metadata enrichment. Use only the fresh artifact generated after that fix; expected row and country counts are lower and can change as World Bank data is updated.

## 2. Load the CSV into Power BI Desktop

1. Open Power BI Desktop.
2. Select **Get data → Text/CSV** and choose `world_population.csv`.
3. Select **Transform Data**.
4. Set the table name to `PopulationData`.
5. Confirm the data types shown in `PowerQuery.m` and apply changes.
6. Create the Calendar table and measures from `Measures.dax`.
7. Create a one-to-many relationship from `Calendar[Year]` to `PopulationData[year]`, with single-direction filtering from Calendar to PopulationData.

If you prefer to apply the provided Power Query directly, open **Transform data → New Source → Blank Query → Advanced Editor**, paste `PowerQuery.m`, and replace the CSV path with your local path.

## 3. Recommended report layout

Build a 16:9 report page named **Global Population Overview**.

- Header: title, subtitle, and a note that the source is World Bank World Development Indicators.
- Slicers: Year, Region, Income Group, and Country.
- KPI cards: Population (Selected Year), Countries, Average Population Growth (%), and Urbanisation Rate (%).
- Main visuals: global population trend (line), population by region (stacked/clustered column), top 10 countries (bar), urban vs. rural population (line or stacked area).
- Supporting visuals: population density by country (bar), population growth distribution (histogram), and life expectancy by region (column/bar).

Use the visual titles and field assignments in `dashboard-layout.md`. Import `theme.json` using **View → Themes → Browse for themes**.

## 4. Important interpretation notes

- Population is a country-year measure. Do not sum it across multiple years for a single KPI; use the selected-year measure.
- Population density is expressed as people per square kilometre.
- Population growth and urbanisation are percentages.
- The urbanisation KPI is calculated as total urban population divided by total population, not as an unweighted average of country percentages.
- Missing World Bank observations remain blank. Do not replace missing values with zero.
- Regional totals are sums of country records; aggregate regions are excluded by the downloader to avoid double-counting.

## 5. Publish and share

Save the finished report as `World_Population_Analysis.pbix`. If publishing to Power BI Service, check workspace permissions and data-refresh credentials before sharing. The CSV is refreshed by the GitHub Actions pipeline; Power BI will need the refreshed CSV path or a configured data source to update.

**Note:** This repository provides Power BI-ready source assets and a build guide. The native `.pbix` report must be assembled and saved in Power BI Desktop.
