from __future__ import annotations
from pathlib import Path
from typing import Iterable, List, Dict, Any
import pdfplumber
import re
from decimal import Decimal
from ..utils.date_utils import parse_date_guess_us
from ..utils.amount_utils import parse_amount_to_decimal, split_debit_credit

# This is a heuristic PDF parser: tries to identify rows containing
# date, description, amount. Banks differ a lot; we capture common patterns.

DATE_RE = re.compile(r"\b(\d{1,2}[\-/]\d{1,2}[\-/]\d{2,4}|\d{4}[\-/]\d{1,2}[\-/]\d{1,2})\b")
AMOUNT_RE = re.compile(r"(?<![\d.])[-(]?(?:\d{1,3}(?:,\d{3})*|\d+)(?:\.\d{2})?[)]?(?![\d.])")


def _extract_lines_from_pdf(p: Path) -> List[str]:
    lines: list[str] = []
    try:
        with pdfplumber.open(p) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                # split into lines, remove extra spaces
                for raw_line in text.splitlines():
                    line = " ".join(raw_line.split())
                    if line:
                        lines.append(line)
    except Exception:
        return []
    return lines


def _parse_lines(lines: List[str], source: Path) -> List[Dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    # Strategy: find lines with a date token then search for an amount near end.
    for line in lines:
        date_match = DATE_RE.search(line)
        if not date_match:
            continue
        d = parse_date_guess_us(date_match.group(0))
        if not d:
            continue

        # Prefer last amount on the line as transaction amount
        amounts = list(AMOUNT_RE.finditer(line))
        amount_val: Decimal | None = None
        if amounts:
            amt_str = amounts[-1].group(0)
            amount_val = parse_amount_to_decimal(amt_str)

        # Build description by removing the matched date and amount substring
        desc = line
        if date_match:
            desc = desc.replace(date_match.group(0), "").strip(" -:\t")
        if amounts:
            desc = desc.replace(amounts[-1].group(0), "").strip(" -:\t")

        debit, credit = split_debit_credit(amount_val) if amount_val is not None else (None, None)

        rows.append({
            "date": d,
            "description": desc,
            "debit": float(debit) if debit is not None else None,
            "credit": float(credit) if credit is not None else None,
            "source_file": str(source),
        })
    return rows


def parse_pdf_statements(paths: Iterable[Path]) -> List[Dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for p in paths:
        if p.suffix.lower() != ".pdf":
            continue
        lines = _extract_lines_from_pdf(p)
        if not lines:
            continue
        results.extend(_parse_lines(lines, p))
    return results
