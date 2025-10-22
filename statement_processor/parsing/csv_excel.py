from __future__ import annotations
from pathlib import Path
from typing import Iterable, List, Dict, Any
import pandas as pd
from dateutil import parser as dateparser

from ..utils.date_utils import parse_date_guess_us
from ..utils.amount_utils import parse_amount_to_decimal


COMMON_DATE_COLS = [
    "Date", "Transaction Date", "Posting Date", "Posted Date", "Txn Date", "Date Posted",
    "START_DATE", "DATE", "Trans Date", "Posted",
]
COMMON_DESC_COLS = [
    "Description", "Details", "Transaction Description", "Memo", "Description 1", "Name",
]
COMMON_AMOUNT_COLS = [
    "Amount", "Transaction Amount", "Debit/Credit", "Debit", "Credit", "Amount(USD)", "Amount ($)",
]
COMMON_DEBIT_COLS = ["Debit", "Withdrawal", "Outflow", "Out" ]
COMMON_CREDIT_COLS = ["Credit", "Deposit", "Inflow", "In" ]


def _first_existing(df: pd.DataFrame, candidates: List[str]) -> str | None:
    for c in candidates:
        if c in df.columns:
            return c
    # try case-insensitive match
    normalized = {col.lower(): col for col in df.columns}
    for c in candidates:
        lc = c.lower()
        if lc in normalized:
            return normalized[lc]
    return None


def _normalize_rows(df: pd.DataFrame, source: Path) -> List[Dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    date_col = _first_existing(df, COMMON_DATE_COLS)
    desc_col = _first_existing(df, COMMON_DESC_COLS)

    debit_col = _first_existing(df, COMMON_DEBIT_COLS)
    credit_col = _first_existing(df, COMMON_CREDIT_COLS)
    amount_col = _first_existing(df, COMMON_AMOUNT_COLS)

    if date_col is None:
        # attempt to find any column that looks like a date
        for col in df.columns:
            sample = str(df[col].iloc[0]) if len(df) else ""
            if any(k in col.lower() for k in ["date", "post", "txn", "time"]):
                date_col = col
                break

    for _, r in df.iterrows():
        desc = str(r.get(desc_col, "")).strip() if desc_col else ""
        # Determine amount
        debit_val = None
        credit_val = None

        if debit_col and pd.notna(r.get(debit_col)):
            debit_val = parse_amount_to_decimal(r.get(debit_col))
        if credit_col and pd.notna(r.get(credit_col)):
            credit_val = parse_amount_to_decimal(r.get(credit_col))

        amt = None
        if amount_col and pd.notna(r.get(amount_col)):
            amt = parse_amount_to_decimal(r.get(amount_col))
            # If debit/credit columns not provided, infer sign from e.g., "DR"/"CR"
            ttype = str(r.get("Type", "")).upper()
            if amt is not None and (debit_val is None and credit_val is None):
                if "DR" in ttype and amt > 0:
                    debit_val, credit_val = amt, None
                elif "CR" in ttype and amt > 0:
                    debit_val, credit_val = None, amt
                else:
                    # fall back: negative => debit
                    if amt < 0:
                        debit_val, credit_val = -amt, None
                    elif amt > 0:
                        debit_val, credit_val = None, amt
                    else:
                        debit_val, credit_val = None, None

        # Parse date
        d = None
        if date_col and pd.notna(r.get(date_col)):
            d = parse_date_guess_us(str(r.get(date_col)))
        if d is None:
            # last resort try dateutil
            try:
                d = dateparser.parse(str(r.get(date_col, ""))).date()
            except Exception:
                d = None

        rows.append({
            "date": d,
            "description": desc,
            "debit": float(debit_val) if debit_val is not None else None,
            "credit": float(credit_val) if credit_val is not None else None,
            "source_file": str(source),
        })
    return rows


def parse_csv_or_excel(paths: Iterable[Path]) -> List[Dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in paths:
        suf = p.suffix.lower()
        try:
            if suf == ".csv":
                # letting pandas infer encoding; chardet is available if needed
                df = pd.read_csv(p)
            elif suf in {".xlsx", ".xls"}:
                df = pd.read_excel(p)
            else:
                continue
        except Exception:
            # skip unreadable files
            continue
        results.extend(_normalize_rows(df, p))
    return results
