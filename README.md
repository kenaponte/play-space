## Bank Statement Processor

A Python CLI to aggregate multiple bank statements (CSV/Excel/PDF), normalize transactions, and export a single CSV in chronological order.

### Features
- **Multiple formats**: `.csv`, `.xlsx/.xls`, `.pdf` (heuristic parsing)
- **Google Drive support**: download files or folders via `--drive`
- **Normalized output**: `Date` (MM/DD/YYYY), `Description`, `Debit`, `Credit` (+ optional `source_file`)
- **Chronological sorting**: ascending by date

### Setup
```bash
python3 -m pip install -r requirements.txt
```

### Usage

- Local files and folders:
```bash
python3 -m statement_processor ./statements_folder -o transactions.csv
```

- Google Drive file or folder (URL or ID). Downloads into `./downloads` by default:
```bash
python3 -m statement_processor \
  --drive "https://drive.google.com/drive/folders/XXXXXXXX" \
  --drive "https://drive.google.com/file/d/YYYYYYYY" \
  --download-dir ./downloads \
  -o transactions.csv
```

- Hide the `source_file` column in the output:
```bash
python3 -m statement_processor ./statements_folder -o transactions.csv --no-source
```

### Output Columns
- `Date`: formatted as MM/DD/YYYY
- `Description`: transaction memo/details
- `Debit`: positive value for outflows (blank if none)
- `Credit`: positive value for inflows (blank if none)
- `source_file`: original file path (omit with `--no-source`)

### Notes
- PDF parsing is heuristic and may not capture every bank layout perfectly. If a PDF is not parsed well, try exporting it as CSV/Excel from your bank website when possible.
- Date parsing prefers US formats, with fallbacks for ISO/EU.
