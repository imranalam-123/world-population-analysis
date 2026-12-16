CREATE DATABASE IF NOT EXISTS world_population;
USE world_population;

DROP TABLE IF EXISTS population_data;

CREATE TABLE population_data (
    country_code CHAR(3) NOT NULL,
    country_name VARCHAR(150) NOT NULL,
    region VARCHAR(100),
    income_group VARCHAR(100),
    year SMALLINT NOT NULL,
    population BIGINT,
    population_growth_pct DECIMAL(8,4),
    population_density DECIMAL(12,4),
    urban_population BIGINT,
    rural_population BIGINT,
    life_expectancy DECIMAL(6,2),
    urbanisation_pct DECIMAL(8,4),
    PRIMARY KEY (country_code, year),
    INDEX idx_year (year),
    INDEX idx_region_year (region, year),
    INDEX idx_population (population)
);
