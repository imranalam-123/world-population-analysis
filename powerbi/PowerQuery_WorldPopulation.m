let
    // Update this path to the location of data/world_population.csv on your computer.
    Source = Csv.Document(
        File.Contents("C:\\YOUR\\PROJECT\\data\\world_population.csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"country_code", type text},
            {"country_name", type text},
            {"region", type text},
            {"income_group", type text},
            {"year", Int64.Type},
            {"population", Int64.Type},
            {"population_growth_pct", type number},
            {"population_density", type number},
            {"urban_population", Int64.Type},
            {"rural_population", Int64.Type},
            {"life_expectancy", type number},
            {"urbanisation_pct", type number}
        },
        "en-US"
    ),
    CleanText = Table.TransformColumns(
        ChangedTypes,
        {
            {"country_code", each Text.Upper(Text.Trim(_)), type text},
            {"country_name", each Text.Trim(_), type text}
        }
    ),
    ValidCountryYear = Table.SelectRows(
        CleanText,
        each [country_code] <> null and [country_code] <> ""
            and [year] <> null
    )
in
    ValidCountryYear
