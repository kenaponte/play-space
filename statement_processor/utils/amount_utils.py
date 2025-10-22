from __future__ import annotations
from decimal import Decimal, InvalidOperation
from typing import Optional, Tuple
import re

_CURRENCY_CLEAN = re.compile(r"[,$\s]")


def parse_amount_to_decimal(raw: object) -> Optional[Decimal]:
    """Parse a currency string or number to Decimal.

    Accepts negatives with minus sign or parentheses.
    Returns Decimal or None if not parseable.
    """
    if raw is None:
        return None
    s = str(raw).strip()
    if s == "":
        return None

    # Parentheses indicate negatives
    is_negative = False
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1]
        is_negative = True

    s = _CURRENCY_CLEAN.sub("", s)
    s = s.replace("+", "")

    try:
        value = Decimal(s)
        if is_negative:
            value = -value
        return value
    except (InvalidOperation, ValueError):
        # Some locales use comma as decimal sep, dot as thousand sep
        alt = s.replace(".", "").replace(",", ".")
        try:
            value = Decimal(alt)
            if is_negative:
                value = -value
            return value
        except Exception:
            return None


def split_debit_credit(amount: Optional[Decimal]) -> Tuple[Optional[Decimal], Optional[Decimal]]:
    """Split a signed amount into (debit, credit) where
    - debit is positive value for outflows (amount < 0)
    - credit is positive value for inflows (amount > 0)
    Returns decimals or None.
    """
    if amount is None:
        return (None, None)
    if amount < 0:
        return (-amount, None)
    if amount > 0:
        return (None, amount)
    return (Decimal("0"), Decimal("0"))
