# deepseek-report

Print DeepSeek token usage and cost report by API key from exported ZIP or CSV.

Parses DeepSeek usage data exports (ZIP archives or `amount-*.csv` files), aggregates costs per API key and model, and prints a formatted table.

## Usage

```bash
# Auto-detect zip/csv in current dir or usage_data/
python3 deepseek_report.py

# From exported ZIP
python3 deepseek_report.py report.zip

# From CSV directly
python3 deepseek_report.py amount-2026-6.csv

# Mix of zips and CSVs
python3 deepseek_report.py a.zip b.csv
```

## Example output

```
API Key Name        deepseek-chat    deepseek-reasoner    TOTAL
───────────────────────────────────────────────────────────────
my-key-1                     1.23                 4.56     5.79
my-key-2                     0.10                 0.00     0.10

Grand total: 5.89 USD
```

## How to export usage data

1. Go to [DeepSeek Platform](https://platform.deepseek.com) → **Usage** tab
2. Click **Export Data**, select a month range
3. Download the ZIP — contains `amount-*.csv` files
4. Run `deepseek_report.py` with the downloaded ZIP

## Requirements

Python 3.9+ (no external dependencies).
