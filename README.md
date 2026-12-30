# Clean Transaction Records — SWYNEX Task 01

## Project
Simulated retail profitability practice project. The supplied data is fictional practice data.

## Files
- `retail-sales-raw.csv`: original input copy (unchanged).
- `retail-sales-clean.csv`: accepted, cleaned records.
- `quarantined-records.csv`: rows excluded because of invalid dates and/or missing unit prices.
- `quality-log.csv`: row counts and quality checks.
- `validation-results.csv`: three validation cases with expected and observed results.
- `clean_transactions.py`: reproducible cleaning script.

## Method
1. Read the original CSV without overwriting it.
2. Remove exact full-row duplicates, keeping the first copy. Rows are not removed merely because their amounts match.
3. Parse dates strictly using `%Y-%m-%d`.
4. Trim category whitespace and convert category labels to title case.
5. Quarantine rows with invalid dates or missing `unit_price`. If a row has both issues, it is counted once and both reasons are recorded.
6. For accepted rows, calculate `sales_amount = quantity * unit_price` for non-returned records. For returned records, set `sales_amount` to 0.

## Observed results
- Input rows: 525
- Exact duplicate copies removed: 25
- Rows after exact duplicate removal: 500
- Invalid-date flags after deduplication: 10
- Missing-unit-price flags after deduplication: 8
- Rows quarantined (union): 17
- Accepted clean rows: 483

Reconciliation: `525 = 25 + 17 + 483`.

## Assumptions
- Exact duplicates mean all original field values match; only extra copies are removed.
- `order_id` is treated as text.
- Dates must match `YYYY-MM-DD`; invalid values are quarantined.
- Returned transactions are assigned `sales_amount = 0` for this practice output. No refund amount or return-reason field was supplied, so no refund calculation is attempted.
- The raw file is preserved unchanged.

## Limitations
- This is a simulated dataset, not a real client dataset.
- No business rules were supplied for negative prices, discounts, tax, shipping, or refund amounts; no such values are invented.
- The validation T02 case documents expected missing-input behavior; run the script with a nonexistent input path to reproduce the `FileNotFoundError` check.

## Reproduce
Requires Python 3 and pandas:
```bash
python -m pip install pandas
python clean_transactions.py retail-sales-raw.csv
```
The script writes the clean CSV, quarantine CSV, and quality log to the selected output folder. `validation-results.csv` records the three checks performed for this submission.
