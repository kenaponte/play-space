from __future__ import annotations
from datetime import datetime, date
from typing import Optional
import re

_US_DATE_PATTERNS = [
    "%m/%d/%Y",
    "%m/%d/%y",
    "%m-%d-%Y",
    "%m-%d-%y",
    "%Y-%m-%d",
    "%Y/%m/%d",
]

_EU_DATE_PATTERNS = [
    "%d/%m/%Y",
    "%d/%m/%y",
    "%d-%m-%Y",
    "%d-%m-%y",
]

# Quick regex to detect common date-like prefixes
_DATE_PREFIX = re.compile(r"^(\d{1,4})[\-/](\d{1,2})[\-/](\d{1,4})")


def _try_parse(d: str, fmts: list[str]) -> Optional[date]:
    for fmt in fmts:
        try:
            return datetime.strptime(d, fmt).date()
        except Exception:
            continue
    return None


def parse_date_guess_us(raw: str) -> Optional[date]:
    """Parse a date string, preferring US formats.

    Tries several US-first patterns, then ISO, then EU as a fallback.
    Returns a date or None if parsing fails.
    """
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None

    # Normalize multiple spaces and common separators
    s = s.replace(".", "/").replace("\\", "/").replace(" ", "")

    # Try exact matches first
    d = _try_parse(s, _US_DATE_PATTERNS)
    if d:
        return d

    # Heuristic: if starts with 4-digit year, it is likely ISO/easy
    if re.match(r"^\d{4}[\-/]", s):
        d = _try_parse(s, ["%Y/%m/%d", "%Y-%m-%d"]) or d
        if d:
            return d

    # Fallback to EU styles if looks like day first (e.g., 31/01/2024)
    m = _DATE_PREFIX.match(s)
    if m:
        first, second, third = m.groups()
        # If first > 12 and second <= 12, likely EU
        try:
            if int(first) > 12 and int(second) <= 12:
                d = _try_parse(s, _EU_DATE_PATTERNS)
                if d:
                    return d
        except Exception:
            pass

    # Final attempt: try EU then US again
    return _try_parse(s, _EU_DATE_PATTERNS) or _try_parse(s, _US_DATE_PATTERNS)


def format_mmddyyyy(d: date) -> str:
    return d.strftime("%m/%d/%Y")
