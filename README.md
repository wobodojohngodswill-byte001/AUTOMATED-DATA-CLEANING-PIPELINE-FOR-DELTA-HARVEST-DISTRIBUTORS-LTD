# AUTOMATED DATA CLEANING PIPELINE FOR DELTA HARVEST DISTRIBUTION LTD.
A Python script that reads raw CSV files, cleans them with pandas, saves a dated cleaned file, maintains a master dataset, and logs what it did.

## What it does

1. Creates the data folders if they don't exist.
2. Looks for CSV files in `data/raw/`.
3. Cleans each file:
   - makes column names lowercase, with underscores instead of spaces
   - removes any row with a missing value
   - converts `warehouse_region`, `product_name` and `category` to Title Case
   - converts `sku_code` to uppercase, then rebuilds it as the first 3 characters, `_`, and the last 3 characters
   - parses `date`, reading ambiguous dates as day first (unreadable dates are left blank)
4. Combines the cleaned files and saves them to `data/cleaned/`.
5. Creates the master file and removes duplicate rows.
6. Records the processed filenames and writes a log.

## Requirements

- Python 3
- pandas 2.0 or later

```bash
pip install "pandas>=2.0"
```

## Folder structure

The script uses the **parent** of the folder you run it from as the project root, so run it from a subfolder such as `scripts/`.

```
project/
├── scripts/
│   └── PROJECT.py
├── data/
│   ├── raw/                  # put your input CSV files here
│   ├── cleaned/              # Cleaned_Data_YYYY-MM-DD.csv
│   ├── combined/             # master_data.csv
│   └── logs/                 # pipepline_YYYY-MM-DD.log
└── processed_files.txt       # names of processed files
```

## Input format

Each CSV file needs these columns (capital letters and spaces in the headers are handled):

| Column | Description |
|---|---|
| `date` | Date of the record |
| `sku_code` | Product code |
| `product_name` | Name of the product |
| `category` | Product category |
| `warehouse_region` | Warehouse region |
| `qty_sold` | Quantity sold |

## How to run

```bash
cd scripts
python PROJECT.py
```

## Known issues

- **Fewer than 20 input files causes a crash.** Leftover inspection lines use `all_data[19]`. Delete them before running.
- **The master file is not updated after the first run.** When `master_data.csv` exists, the new data is never added to it.
- **Processed files are processed again.** The script compares file paths with filenames, so nothing is ever skipped.
- **The date column is saved as `data-fixed`.** It should be renamed back to `date`.
- **Failed files are still marked as processed.** This will cause them to be skipped once the filename comparison is fixed.
- **The run stops if every file fails to clean**, because there is nothing to combine.
