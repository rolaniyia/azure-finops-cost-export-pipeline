# Power Query reference

Reconstruction example, not an extraction of the original PBIX M code. Import the sanitised CSV as `AzureCostRaw` with headers, then create a reference query named `AzureCostClean`. In Advanced Editor use:

```powerquery
let
    Source = AzureCostRaw,
    Renamed = Table.RenameColumns(Source, {{"SubscriptionGuid","SubscriptionID"},{"ResourceLocation","Region"},{"UsageDateTime","Date"},{"PreTaxCost","Cost"},{"ServiceName","Service"},{"UsageQuantity","Quantity"},{"ResourceRate","Unit Rate"}}),
    Typed = Table.TransformColumnTypes(Renamed, {{"Date", type date},{"Cost", type number},{"Quantity", type number},{"Unit Rate", type number},{"Tags", type text}}, "en-US"),
    Year = Table.AddColumn(Typed,"BillingYear", each Date.Year([Date]), Int64.Type),
    Month = Table.AddColumn(Year,"BillingMonth", each Date.StartOfMonth([Date]), type date),
    Tagged = Table.AddColumn(Month,"TaggingStatus", each if [Tags] = null or Text.Trim([Tags]) = "" or Text.Trim([Tags]) = "{}" then "Untagged" else "Tagged", type text),
    Allocated = Table.AddColumn(Tagged,"AllocationStatus", each "Unallocated", type text),
    Charge = Table.AddColumn(Allocated,"ChargeStatus", each if [Cost] = null then "Missing Cost" else if [Cost] < 0 then "Negative Charge" else if [Cost] = 0 then "Zero Cost" else "Positive Charge", type text)
in
    Charge
```

The allocation rule intentionally marks this all-untagged sample unallocated. For future datasets parse tag JSON, validate a cost-centre mapping and only then classify ownership. Any nonempty tag is not necessarily a valid allocation tag. Keep raw staging unloaded if desired, but retain it for reconciliation. Do not round individual usage charges.
