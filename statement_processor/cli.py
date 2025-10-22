from __future__ import annotations
import argparse
from pathlib import Path
import sys
from typing import List, Dict, Any
import pandas as pd

from .utils import enumerate_input_files, format_mmddyyyy
from .drive import download_from_drive
from .parsing import parse_csv_or_excel, parse_pdf_statements


def collect_transactions(inputs: List[str]) -> list[dict[str, Any]]:
    files = enumerate_input_files(inputs)
    csv_xlsx = [p for p in files if p.suffix.lower() in {".csv", ".xlsx", ".xls"}]
    pdfs = [p for p in files if p.suffix.lower() == ".pdf"]

    rows: list[dict[str, Any]] = []
    rows.extend(parse_csv_or_excel(csv_xlsx))
    rows.extend(parse_pdf_statements(pdfs))

    # Drop rows without date
    rows = [r for r in rows if r.get("date") is not None]

    # Sort by date ascending
    rows.sort(key=lambda r: (r["date"], r.get("description", "")))

    # Reformat date and fill missing debit/credit with blanks
    for r in rows:
        r["Date"] = format_mmddyyyy(r["date"])  # Final presentation format
        r["Description"] = r.get("description", "")
        r["Debit"] = r.get("debit") if r.get("debit") not in (None, float("nan")) else ""
        r["Credit"] = r.get("credit") if r.get("credit") not in (None, float("nan")) else ""
        r.pop("date", None)
        r.pop("description", None)

    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Process bank statements and export unified CSV")
    parser.add_argument("inputs", nargs="*", help="Files or directories containing statements (csv, xlsx, xls, pdf)")
    parser.add_argument("--drive", nargs="*", help="Google Drive URLs or IDs for statements (file or folder)")
    parser.add_argument("--download-dir", default="./downloads", help="Local directory for Drive downloads")
    parser.add_argument("--output", "-o", default="transactions.csv", help="Output CSV file path")
    parser.add_argument("--no-source", action="store_true", help="Exclude source_file column in output")

    args = parser.parse_args(argv)

    input_paths: list[str] = []
    if args.inputs:
        input_paths.extend(args.inputs)

    if args.drive:
        # Download each drive item into download dir
        for item in args.drive:
            dl = download_from_drive(item, args.download_dir)
            if dl is not None:
                input_paths.append(str(dl))

    if not input_paths:
        print("No inputs provided. Pass local files/dirs or --drive URLs/IDs.")
        return 2

    rows = collect_transactions(input_paths)

    if not rows:
        print("No transactions found.")
        return 1

    columns = ["Date", "Description", "Debit", "Credit"]
    if not args.no_source:
        columns.append("source_file")
    df = pd.DataFrame(rows, columns=columns)
    df.to_csv(args.output, index=False)
    print(f"Wrote {len(df)} transactions to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
