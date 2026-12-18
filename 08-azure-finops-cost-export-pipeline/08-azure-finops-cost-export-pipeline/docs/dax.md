# DAX reference

Reconstruction measures for the public dataset; not verified against the original model. Create each measure separately in Power BI.

```dax
Total Cloud Cost = SUM(AzureCostClean[Cost])
Total Billing Records = COUNTROWS(AzureCostClean)
Untagged Records = CALCULATE([Total Billing Records], KEEPFILTERS(AzureCostClean[TaggingStatus] = "Untagged"))
Billing Record Tag Coverage % = DIVIDE([Total Billing Records] - [Untagged Records], [Total Billing Records])
Untagged Records % = DIVIDE([Untagged Records], [Total Billing Records])
Unallocated Cloud Cost = CALCULATE([Total Cloud Cost], KEEPFILTERS(AzureCostClean[AllocationStatus] = "Unallocated"))
Unallocated Cost % = DIVIDE([Unallocated Cloud Cost], [Total Cloud Cost])
Average Daily Cost = AVERAGEX(VALUES(AzureCostClean[Date]), [Total Cloud Cost])
```

Average uses dates with records; use a calendar table for full-period averages. Format percentages as percentages and costs as GBP. For the daily trend use Total Cloud Cost by Date. Use the raw and clean totals separately for reconciliation without inconsistent slicer filters.
