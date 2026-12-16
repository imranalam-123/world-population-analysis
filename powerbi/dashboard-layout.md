# Global Population Insights — Report Layout

Build a 16:9 Power BI report page. Use a light neutral background and a navy/teal accent palette.

## Header
- Title: Global Population Insights
- Subtitle: Population, growth, urbanisation and demographic indicators | World Bank WDI
- Add a small note: "Country/economy-level observations; latest year varies by indicator."

## Slicers (top row)
- Calendar[Year] — dropdown or between slicer; single-select is best for year-on-year KPIs.
- PopulationData[region]
- PopulationData[income_group]
- PopulationData[country_name]

## KPI cards
1. Population (Selected Year)
2. Countries
3. Average Population Growth (%)
4. Urbanisation Rate (%)

## Main visuals
| Visual | Type | Fields |
|---|---|---|
| Global population trend | Line | X: Calendar[Year], Y: Population |
| Population by region | Stacked column | X: Calendar[Year], Y: Population, Legend: region |
| Top 10 populous countries | Clustered bar | Y: country_name, X: Population; visual filter Top N = 10 by Population |
| Urban vs rural population | Line | X: Calendar[Year], Y: Urban Population and Rural Population |
| Population density by country | Bar | Y: country_name, X: Population Density (Average); filter to latest year |
| Population growth distribution | Column/histogram | Axis: population_growth_pct (bins), Values: count of country_code |
| Life expectancy by region | Clustered bar | Axis: region, Values: Average Life Expectancy (Years) |

## Formatting
- Population: display units Auto (millions/billions), 0 decimals.
- Percentages: 1 decimal place.
- Density: people per square kilometre, 1 decimal place.
- Life expectancy: years, 1 decimal place.
- Sort Top 10 countries descending by Population.
- Enable cross-filtering from country and region visuals to trend charts.
- Use descriptive titles that reflect the selected year and filters.

## Data caveats
- Use the corrected CSV generated after the aggregate-filter fix in src/download_data.py. The earlier artifact had 2,860 aggregate rows and should not be used for final report totals.
- Do not sum population across multiple years for a single KPI. Use Population (Selected Year) or apply a single-year slicer.
- Missing World Bank values are blanks, not zeros.
