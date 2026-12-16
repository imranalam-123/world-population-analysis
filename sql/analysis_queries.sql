USE world_population;

-- 1. Latest available population for every country.
WITH latest_year AS (
  SELECT country_code, MAX(year) AS max_year
  FROM population_data WHERE population IS NOT NULL GROUP BY country_code
)
SELECT p.country_name, p.region, p.year, p.population
FROM population_data p JOIN latest_year l
  ON p.country_code=l.country_code AND p.year=l.max_year
ORDER BY p.population DESC;

-- 2. Top 10 most populous countries in the latest year.
SELECT country_name, population FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data WHERE population IS NOT NULL)
ORDER BY population DESC LIMIT 10;

-- 3. Ten least populous countries in the latest year.
SELECT country_name, population FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data WHERE population IS NOT NULL)
  AND population IS NOT NULL ORDER BY population LIMIT 10;

-- 4. Population by region and year.
SELECT region, year, SUM(population) AS regional_population
FROM population_data GROUP BY region, year ORDER BY year, regional_population DESC;

-- 5. Global population trend.
SELECT year, SUM(population) AS global_population
FROM population_data GROUP BY year ORDER BY year;

-- 6. Year-over-year country population change using LAG.
WITH changes AS (
  SELECT country_name, year, population,
         LAG(population) OVER (PARTITION BY country_code ORDER BY year) AS previous_population
  FROM population_data
)
SELECT *, population-previous_population AS absolute_change
FROM changes WHERE previous_population IS NOT NULL
ORDER BY year DESC, absolute_change DESC;

-- 7. Population growth ranking within each region and year.
SELECT country_name, region, year, population_growth_pct,
       DENSE_RANK() OVER (PARTITION BY region, year ORDER BY population_growth_pct DESC) AS growth_rank
FROM population_data WHERE population_growth_pct IS NOT NULL;

-- 8. Top five countries by population within each region (latest year).
WITH ranked AS (
  SELECT country_name, region, year, population,
         ROW_NUMBER() OVER (PARTITION BY region ORDER BY population DESC) AS region_rank
  FROM population_data
  WHERE year=(SELECT MAX(year) FROM population_data WHERE population IS NOT NULL)
)
SELECT * FROM ranked WHERE region_rank<=5 ORDER BY region, region_rank;

-- 9. Highest population density in the latest available year.
SELECT country_name, population_density, year FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data WHERE population_density IS NOT NULL)
  AND population_density IS NOT NULL ORDER BY population_density DESC LIMIT 15;

-- 10. Urbanisation rate by country in latest available year.
SELECT country_name, region, year, urbanisation_pct FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data WHERE urbanisation_pct IS NOT NULL)
  AND urbanisation_pct IS NOT NULL ORDER BY urbanisation_pct DESC;

-- 11. Countries with urbanisation above 80%.
SELECT country_name, region, urbanisation_pct FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data WHERE urbanisation_pct IS NOT NULL)
  AND urbanisation_pct>80 ORDER BY urbanisation_pct DESC;

-- 12. Regional share of global population by year.
WITH regional AS (
  SELECT year, region, SUM(population) AS regional_population
  FROM population_data GROUP BY year, region
), global AS (
  SELECT year, SUM(population) AS global_population
  FROM population_data GROUP BY year
)
SELECT r.year, r.region, r.regional_population, g.global_population,
       ROUND(100*r.regional_population/NULLIF(g.global_population,0),2) AS population_share_pct
FROM regional r JOIN global g ON r.year=g.year ORDER BY r.year, population_share_pct DESC;

-- 13. Five-year population change (annual observations).
WITH five_year AS (
  SELECT country_code, country_name, year, population,
         LAG(population,5) OVER (PARTITION BY country_code ORDER BY year) AS population_five_years_earlier
  FROM population_data
)
SELECT country_name, year, population, population_five_years_earlier,
       population-population_five_years_earlier AS five_year_change
FROM five_year WHERE population_five_years_earlier IS NOT NULL
ORDER BY five_year_change DESC;

-- 14. Running sum of annual regional population observations.
WITH regional AS (
  SELECT region, year, SUM(population) AS regional_population
  FROM population_data GROUP BY region, year
)
SELECT region, year, regional_population,
       SUM(regional_population) OVER (PARTITION BY region ORDER BY year
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative_annual_population_sum
FROM regional ORDER BY region, year;

-- 15. Missing-value profile by country.
SELECT country_code, country_name,
       SUM(population IS NULL) AS missing_population,
       SUM(population_growth_pct IS NULL) AS missing_growth,
       SUM(population_density IS NULL) AS missing_density,
       SUM(urban_population IS NULL) AS missing_urban_population,
       SUM(life_expectancy IS NULL) AS missing_life_expectancy,
       COUNT(*) AS observed_years
FROM population_data GROUP BY country_code, country_name
ORDER BY missing_population DESC, country_name;

-- 16. Compare growth and density in the latest year where both are available.
SELECT country_name, region, population_growth_pct, population_density
FROM population_data
WHERE year=(SELECT MAX(year) FROM population_data
  WHERE population_growth_pct IS NOT NULL AND population_density IS NOT NULL)
  AND population_growth_pct IS NOT NULL AND population_density IS NOT NULL
ORDER BY population_growth_pct DESC;

-- 17. Decade-level population observation summary.
SELECT FLOOR(year/10)*10 AS decade_start, MIN(year) AS first_year, MAX(year) AS last_year,
       AVG(population) AS average_country_population,
       SUM(population) AS sum_of_country_population_observations
FROM population_data GROUP BY FLOOR(year/10)*10 ORDER BY decade_start;

-- 18. Countries with largest population increase since 2000.
WITH endpoints AS (
  SELECT country_code, country_name,
    MAX(CASE WHEN year=2000 THEN population END) AS population_2000,
    MAX(CASE WHEN year=(SELECT MAX(year) FROM population_data) THEN population END) AS latest_population
  FROM population_data GROUP BY country_code, country_name
)
SELECT country_name, population_2000, latest_population,
       latest_population-population_2000 AS population_increase
FROM endpoints WHERE population_2000 IS NOT NULL AND latest_population IS NOT NULL
ORDER BY population_increase DESC LIMIT 20;
