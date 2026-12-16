let
    // Replace this path with the location where you extracted data/world_population.csv.
    Source = Csv.Document(
        File.Contents("C:\\YOUR\\PATH\\world_population.csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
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
    CleanedText = Table.TransformColumns(
        ChangedTypes,
        {
            {"country_code", each if _ = null then null else Text.Upper(Text.Trim(_)), type text},
            {"country_name", each if _ = null then null else Text.Trim(_), type text},
            {"region", each if _ = null then null else Text.Trim(_), type text},
            {"income_group", each if _ = null then null else Text.Trim(_), type text}
        }
    )
in
    CleanedText
