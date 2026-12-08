// Create text parameter DeliveryFolder pointing to ONE explicit immutable export run.
// This function NEVER chooses the latest directory; duplicate the call for each listed CSV.
// Cast numeric columns with Table.TransformColumnTypes(..., ..., "en-US"); CSV decimal dot.
(filename as text) as table =>
let
    Source = Csv.Document(File.Contents(DeliveryFolder & "\" & filename),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers))
in
    Nulls
