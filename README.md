# Change Data Capture (CDC) with Delta MERGE INTO

A Delta Lake pipeline demonstrating **upsert (update-or-insert) logic** using real-time stock market data fetched directly from Yahoo Finance, built to handle both new records and updates to existing records safely.

## Overview

Most simple pipelines only ever append new rows. Real-world data frequently requires **updating existing records** rather than blindly appending — this project uses `MERGE INTO` to implement that pattern correctly, and directly verifies its most important property: **idempotency** (safe to re-run without creating duplicates).

## Data Source

Real historical stock price data for AAPL, fetched live via the [`yfinance`](https://pypi.org/project/yfinance/) Python library, which retrieves data directly from Yahoo Finance — no manual file downloads required.

## Architecture

```
Initial fetch (Jan–Jun 2024)  →  stock_prices (Delta table, baseline)
                                          │
Overlapping fetch (late May–Jul 2024)    │
        →  new_stock_data (temp view)    │
                                          ▼
                              MERGE INTO stock_prices
                              ON matching Date:
                                MATCHED   → UPDATE
                                UNMATCHED → INSERT
```

## Key Result: Verified Idempotency

During development, the `MERGE INTO` statement was executed twice in succession (once to confirm the query plan, once with result inspection added). Rather than treating this as an error to hide, the outcome was used to directly verify MERGE's core safety property:

| Run | New Rows Inserted | Existing Rows Updated |
|---|---|---|
| 1st execution | 23 | 0 |
| 2nd execution (same statement, same data) | 0 | 23 |

A targeted query for a specific date (`2024-06-17`) confirmed **exactly one row** existed after both executions — no duplication occurred despite the repeated run. This is the practical reason production pipelines use `MERGE INTO` rather than plain `INSERT`: job retries, pipeline restarts, or accidental re-runs cannot silently create duplicate records.

## Key Engineering Decisions

- **Flattening multi-index columns from `yfinance`**: newer versions of the library return column names as tuples (e.g., `('Close', 'AAPL')`) to support multi-ticker requests. These were flattened to plain strings before writing to Delta, since Delta does not permit special characters like parentheses in column names.
- **Using a temporary view for the MERGE source**: rather than persisting the incoming data as its own permanent table, `createOrReplaceTempView` was used, since the incoming batch only needs to exist long enough to be merged into the target table.
- **Verifying idempotency empirically rather than assuming it**: rather than simply trusting that `MERGE INTO` prevents duplicates, this project directly tested that claim by re-running the same merge and confirming row-level uniqueness afterward.

## Tech Stack
`Databricks` · `Delta Lake (MERGE INTO)` · `PySpark` · `yfinance` · `Python`

## Future Work
- Simulate genuine price corrections (e.g., dividend-adjusted historical prices) rather than relying on accidental re-execution to demonstrate the UPDATE path
- Extend to multiple tickers simultaneously, handling the full multi-index column structure `yfinance` returns natively
- Add Delta Lake's Change Data Feed (CDF) to formally capture and query the history of what changed and when
