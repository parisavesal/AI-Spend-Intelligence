// In Power Query, create a Text parameter named DataFolder (absolute path to data/processed).
// Create a blank query named LoadCsv, paste this function into Advanced Editor.
(file as text, types as list) as table =>
let
    Source = Csv.Document(File.Contents(DataFolder & "/" & file), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, types, "en-US")
in
    Typed
