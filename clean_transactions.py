#!/usr/bin/env python3
"""Clean SWYNEX Task 01 retail transaction records."""
import argparse
from pathlib import Path
import pandas as pd

def clean_file(input_path: Path, output_dir: Path) -> None:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    raw = pd.read_csv(input_path)
    required = {"order_id", "date", "region", "category", "quantity", "unit_price", "unit_cost", "returned"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    original_rows = len(raw)
    dedup = raw.drop_duplicates(keep="first").copy()
    dedup["parsed_date"] = pd.to_datetime(dedup["date"], format="%Y-%m-%d", errors="coerce")
    dedup["category"] = dedup["category"].astype("string").str.strip().str.title()

    bad_date = dedup["parsed_date"].isna()
    no_price = dedup["unit_price"].isna()
    bad = bad_date | no_price

    quarantine = dedup.loc[bad].copy()
    quarantine["quarantine_reason"] = [
        "; ".join(reason for condition, reason in [
            (bool(d), "invalid_date"), (bool(p), "missing_unit_price")
        ] if condition)
        for d, p in zip(bad_date[bad], no_price[bad])
    ]
    quarantine = quarantine.drop(columns=["parsed_date"])

    clean = dedup.loc[~bad].copy()
    clean["date"] = clean["parsed_date"].dt.strftime("%Y-%m-%d")
    clean = clean.drop(columns=["parsed_date"])
    clean["sales_amount"] = (clean["quantity"] * clean["unit_price"]).where(clean["returned"].eq(0), 0).round(2)

    output_dir.mkdir(parents=True, exist_ok=True)
    clean.to_csv(output_dir / "retail-sales-clean.csv", index=False)
    quarantine.to_csv(output_dir / "quarantined-records.csv", index=False)
    pd.DataFrame([
        ("input_rows", original_rows),
        ("exact_duplicate_rows_removed", original_rows - len(dedup)),
        ("rows_after_deduplication", len(dedup)),
        ("invalid_date_flags", int(bad_date.sum())),
        ("missing_unit_price_flags", int(no_price.sum())),
        ("quarantined_rows", len(quarantine)),
        ("accepted_clean_rows", len(clean)),
    ], columns=["metric", "value"]).to_csv(output_dir / "quality-log.csv", index=False)

    assert clean["date"].notna().all()
    assert clean["unit_price"].notna().all()
    print(f"Complete: {len(clean)} clean rows; {len(quarantine)} quarantined.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    clean_file(args.input_csv, args.output_dir)
