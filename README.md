# FinOpsFlow: Week 1 and Week 2

Raw AWS CUR + Azure billing (mock) -> Parquet -> FOCUS 1.0 core columns -> DuckDB -> dbt models.

## Run it (needs Python 3.10 or newer, about 3 GB free disk)

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell
# source .venv/bin/activate         # macOS / Linux
pip install -r requirements-pipeline.txt
python run_all.py --rows 1000000    # quick try
python run_all.py                   # full 10 million rows
python -m pytest tests -q
```

Optional ClickHouse engine check (Linux, macOS or WSL): `pip install chdb`, then
`python pipeline/clickhouse_check.py`.

## What each file does

| File | Week | Job |
|---|---|---|
| pipeline/generate_raw.py | 1 | Makes mock, obfuscated AWS and Azure CSV files |
| pipeline/ingest.py | 1 | CSV to Parquet |
| pipeline/normalize_focus.py | 2 | Maps both clouds to FOCUS columns, loads DuckDB |
| dbt_finops/ | 2 | Cost by day, account, service category; monthly totals |
| pipeline/audit.py | Mid review | Normalization audit and speed check |

## Key mapping

| FOCUS column | AWS CUR | Azure |
|---|---|---|
| BilledCost | UnblendedCost (0 for commitment-covered usage) | CostInBillingCurrency (0 for reserved usage) |
| EffectiveCost | UnblendedCost, or Savings Plan / Reservation effective cost | CostInBillingCurrency (0 for purchases) |
| ServiceName | lineItem/ProductCode | MeterCategory |
| SubAccountId | lineItem/UsageAccountId | SubscriptionId |
| ChargePeriodStart | lineItem/UsageStartDate | Date |

The task sheet says to map UnblendedCost to EffectiveCost. That is correct only for
on-demand usage; commitment-covered rows use their own effective cost columns.

## Limits

- Data is mock. The column lists are a small subset of real CUR and Azure exports.
- This covers core FOCUS 1.0 columns, not the whole specification.
- Unused commitment cost is not modelled.
