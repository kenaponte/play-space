from __future__ import annotations
from pathlib import Path
from typing import Optional
import subprocess
import shlex

# Lightweight Google Drive download using gdown.
# Supports file URLs and folder IDs (requires --folder).


def download_from_drive(url_or_id: str, output_dir: str | Path) -> Optional[Path]:
    """Download a Google Drive file or folder to output_dir using gdown.

    Attempts folder first; on failure, retries as a single file.
    Returns the local path to the downloaded location, or None on failure.
    """
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    # Allow users to pass entire URL or just the id
    target = url_or_id
    if "/d/" in url_or_id or "id=" in url_or_id:
        # pass URL directly
        pass
    else:
        # assume it's an id; turn into a drive file url
        target = f"https://drive.google.com/uc?id={url_or_id}"

    folder_cmd = f"gdown --fuzzy --folder -O {shlex.quote(str(out))} {shlex.quote(target)}"
    try:
        subprocess.run(folder_cmd, shell=True, check=True)
        return out
    except Exception:
        # Try as a single file download
        file_cmd = f"gdown --fuzzy -O {shlex.quote(str(out))} {shlex.quote(target)}"
        try:
            subprocess.run(file_cmd, shell=True, check=True)
            return out
        except Exception:
            return None
