# Azure FinOps | Cost Export, Data Transformation & Governance Pipeline

**Portfolio project 08 · Raphael Olaniyi · Azure lab implementation · December 2026**

![Azure](https://img.shields.io/badge/Azure-Cost%20Management-0078D4) ![Power BI](https://img.shields.io/badge/Power%20BI-Analytics-F2C811) ![FinOps](https://img.shields.io/badge/FinOps-Governance-00897B)

## Executive summary

I implemented a subscription-level Azure cost export, delivered usage records to Azure Blob Storage, prepared the data in Power Query and developed a Power BI governance dashboard. The project combines cloud operations with financial controls: traceability, reconciliation, cost visibility and allocation readiness. It uses actual usage from a Visual Studio Enterprise lab subscription, not an enterprise production tenant.

![Final dashboard](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/10-dashboard.png)

| KPI | Result |
|---|---:|
| Usage reporting period | 1–3 December 2026 |
| Pre-tax usage cost | £1.248514 |
| Billing records | 15 |
| Average daily cost | £0.416171 |
| Billing record tag coverage | 0% |
| Unallocated cost (tag-based model) | 100% |
| Backup cost | £0.972282 (~77.9%) |
| Storage cost | £0.276233 (~22.1%) |
| Raw-to-clean reconciliation | £0.00 (reported during lab) |

## Business problem and objectives

Cloud billing data is often difficult to allocate when ownership metadata is missing. This project establishes a repeatable extraction process, preserves financial precision, identifies missing tags and provides a management view of cost concentration. Success criteria: successful export, accessible CSV, preserved row count and cost totals, transparent governance KPIs and actionable recommendations.

## Architecture

```mermaid
flowchart TD
 A[Azure subscription] --> B[Cost Management daily export]
 B --> C[Azure Blob Storage]
 C --> D[Manifest and CSV partitions]
 D --> E[Power Query: AzureCostRaw]
 E --> F[Power Query: AzureCostClean]
 F --> G[Reconciliation and quality checks]
 G --> H[Power BI DAX measures]
 H --> I[Governance dashboard]
```

The Azure export is scheduled; the demonstrated Power BI ingestion uses a downloaded CSV. Direct Blob ingestion and automated Power BI refresh are future enhancements, not implemented claims.

## Tools and configuration

| Component | Configuration |
|---|---|
| Azure scope | Visual Studio Enterprise subscription |
| Storage | Standard StorageV2, LRS, West Europe, Hot tier |
| Container | `finops-exports` |
| Export | `azure-actual-cost-daily` |
| Dataset | Cost and usage details (usage only), 2019-11-01 |
| Frequency | Daily month-to-date |
| Destination directory | `actual-cost` |
| Format | CSV, partitioning enabled, overwrite enabled, no compression |
| Analytics | Power Query M, Power BI, DAX |

## Implementation walkthrough

### 1. Provision storage

In Azure Portal, create a resource group and a general-purpose v2 storage account. Choose Standard performance, LRS and Hot access tier for the small lab workload. Under Data storage → Containers, create a private container. Verify anonymous access is disabled. The lab used access-key authentication in the portal; for production prefer least-privilege Microsoft Entra access where supported and assess network restrictions before changing settings.

![Storage configuration](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/01-storage-account.png)

![Empty container](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/02-empty-container.png)

### 2. Configure Cost Management export

Open Cost Management → Exports at subscription scope. Create a daily month-to-date cost and usage details export, select the storage destination, set CSV format, enable partitioning and overwrite, and review the configuration. Ensure the destination subscription supports the dataset and that required permissions are available.

### 3. Troubleshoot provider registration

The first creation attempt failed with `RP Not Registered`. The error identified `Microsoft.CostManagementExports` as the required destination subscription provider. Navigate to Subscriptions → destination subscription → Resource providers, locate the namespace, register or re-register if appropriate, wait for Registered status, then retry export creation. Both Cost Management namespaces were shown as registered before the successful run. This was a provider-registration issue, not proof of an unsupported subscription.

![Initial failure](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/03-provider-error.png)

![Registered providers](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/04-provider-registration.png)

### 4. Execute and validate delivery

Select the export and choose Run now. Monitor run history until Succeeded. The screenshots show an in-progress run followed by success on 4 December 2026. The requested export window was 1–4 December; the delivered records cover 1–3 December. Billing data can arrive with a delay.

![Run in progress](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/05-export-running.png)

![Successful run](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/06-export-succeeded.png)

Open the destination container and navigate through the export name, billing-period folder and run folder. The output included `manifest.json` and `part_0_0001.csv`. The manifest describes the export output; use it to identify partitions when scaling ingestion. Do not append multiple overlapping month-to-date snapshots, as this can double count expenditure.

![Exported files](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/07-exported-files.png)

### 5. Prepare the billing dataset

Download the CSV privately. In Power BI Desktop select Get data → Text/CSV → Transform Data. Name the staging query `AzureCostRaw`, reference it as `AzureCostClean`, rename business fields and assign explicit types. Preserve cost precision, derive billing month/year, classify tag and allocation status, and distinguish missing, negative, zero and positive charges. Do not remove zero or negative charges merely because they are unusual. See [Power Query reference](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/power-query.md) for reproducible example logic using the sanitised dataset.

![Raw CSV excerpt](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/08-raw-csv.png)

![Power Query transformations](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/09-power-query.png)

### 6. Reconcile and validate

Compare raw and clean record counts and pre-tax cost totals for the same currency and period. The lab reported a zero difference; the included CSV independently reproduces 15 records and £1.248514324105258 in total (subject to decimal display precision). This is not a reconciliation to an invoice or a verification of the original PBIX model. Run the included Python validation script to reproduce source totals. Investigate any discrepancies before publishing.

### 7. Build the governance dashboard

Load the cleaned table and create measures for total cloud cost, average daily cost, billing record count, tag coverage and unallocated cost. Add date, service and resource-group slicers; show service and resource-group costs, daily trend, tagging status and a detailed governance table. Format GBP for management reporting while retaining source precision. See [DAX reference](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/dax.md).

## Management insights and recommendations

| Finding | Business implication | Recommended action |
|---|---|---|
| All 15 billing records lack tags | Ownership and showback are limited | Define CostCenter, Department, Owner and Environment tags; validate applicability and use Azure Policy in audit mode before enforcement |
| All cost is unallocated under the tag-based rule | Chargeback is not reliable | Establish a resource-group mapping fallback and a controlled shared-cost allocation method |
| Backup accounts for ~77.9% of usage cost | Primary area for investigation | Review retention, protected instances and recovery requirements with workload owners; do not delete backups solely to reduce cost |
| Export contains only three usage days | Insufficient evidence for forecasting | Collect complete billing periods and monitor export freshness |

No savings are claimed. Tag coverage measures billing rows, not the percentage of distinct Azure resources compliant with policy. Some charges may not support resource tags.

## Reproduce locally

1. Clone or download this repository.
2. Run `python 08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/scripts/validate_costs.py` from the repository root (Python 3, standard library only).
3. Open Power BI Desktop and import `08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/data/azure-cost-sanitised.csv`.
4. Follow the [Power Query reference](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/power-query.md) and [DAX reference](08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/dax.md).
5. Recreate visuals using the dashboard screenshot. The original PBIX is deliberately not distributed because its embedded data and connection metadata have not been cleared for publication.

## Repository contents

```text
README.md
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/data/azure-cost-sanitised.csv
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/power-query.md
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/dax.md
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/docs/validation.md
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/powerbi/README.md
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/scripts/validate_costs.py
08-azure-finops-cost-export-pipeline/08-azure-finops-cost-export-pipeline/screenshots/ (10 implementation images)
.gitignore
```

## Limitations and next steps

The dataset is small, single-currency, usage-only and pre-tax. It does not establish invoice accuracy, effective amortised costs, reservation savings or enterprise-scale performance. Screenshots are cropped/redacted and the public CSV substitutes subscription and resource-group identifiers and drops unnecessary identifying fields. Future work: manifest-aware ingestion, refresh automation, export monitoring, tagging policy, cost-centre mapping, multi-month forecasting and security hardening. Disable the scheduled lab export when no longer needed to avoid unnecessary storage charges.

## References

- [Azure Cost Management exports](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-export-acm-data)
- [Azure resource providers](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/resource-providers-and-types)
- [Power Query M reference](https://learn.microsoft.com/en-us/powerquery-m/)
- [DAX reference](https://learn.microsoft.com/en-us/dax/)

## Author

Raphael Olaniyi — Cloud Platform & FinOps Engineer | Finance transformation and cloud financial management.
[GitHub](https://github.com/rolaniyia) · [LinkedIn](https://www.linkedin.com/in/raphael-olaniyi/)
