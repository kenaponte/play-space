from __future__ import annotations
from pathlib import Path
from typing import Iterable, List

SUPPORTED_EXTS = {".csv", ".xlsx", ".xls", ".pdf"}


def enumerate_input_files(inputs: Iterable[str]) -> List[Path]:
    """Expand folders and files; filter to supported extensions."""
    collected: list[Path] = []
    for item in inputs:
        p = Path(item)
        if p.is_dir():
            for sub in p.rglob("*"):
                if sub.is_file() and sub.suffix.lower() in SUPPORTED_EXTS:
                    collected.append(sub)
        elif p.is_file() and p.suffix.lower() in SUPPORTED_EXTS:
            collected.append(p)
    # stable sort by path for determinism
    return sorted(collected, key=lambda x: str(x).lower())
