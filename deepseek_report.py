#!/usr/bin/env python3
"""Print DeepSeek token usage and cost report by API key from exported zip or CSV.

Usage:
  python3 deepseek_report.py                          # auto-find zip/csv in . or usage_data/
  python3 deepseek_report.py report.zip                # extract zip, find amount CSV, report
  python3 deepseek_report.py amount-2026-6.csv         # report from CSV directly
  python3 deepseek_report.py a.zip b.csv               # mix of zips and CSVs
"""

import csv
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path


def parse_amount_csv(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(r)
    return rows


def cost_per_key(rows: list[dict]) -> dict:
    """Aggregate cost by API key name and model. Returns {key_name: {model: cost}}."""
    data = defaultdict(lambda: defaultdict(float))
    for r in rows:
        key_name = r["api_key_name"].strip()
        model = r["model"].strip()
        price_str = r.get("price", "").strip()
        amount_str = r.get("amount", "").strip()
        if price_str and amount_str:
            data[key_name][model] += float(price_str) * int(amount_str)
            data[key_name]["__total__"] += float(price_str) * int(amount_str)
    return data


def print_table(data: dict, currency: str = "USD"):
    models = sorted({m for kd in data.values() for m in kd if m != "__total__"})
    header = ["API Key Name"] + models + ["TOTAL"]
    rows = []
    for key_name in sorted(data.keys()):
        row = [key_name]
        total = data[key_name]["__total__"]
        for m in models:
            row.append(f"{data[key_name].get(m, 0):.2f}")
        row.append(f"{total:.2f}")
        rows.append(row)

    cols = len(header)
    widths = [max(len(str(rows[r][c])) for r in range(len(rows))) for c in range(cols)]
    widths = [max(w, len(h)) for w, h in zip(widths, header)]

    def fmt_row(vals):
        return "  ".join(f"{v:>{w}}" for v, w in zip(vals, widths))

    print(fmt_row(header))
    print("  ".join("─" * w for w in widths))
    for row in rows:
        print(fmt_row(row))

    grand_total = sum(data[k]["__total__"] for k in data)
    print(f"\nGrand total: {grand_total:.2f} {currency}")


def collect_csvs(path: Path) -> list[Path]:
    """Resolve a path to a list of amount-*.csv files (handles zips and dirs)."""
    path = path.expanduser().resolve()
    if not path.exists():
        print(f"Skipping: {path} does not exist", file=sys.stderr)
        return []

    if path.suffix == ".zip":
        tmpdir = tempfile.mkdtemp(prefix="deepseek_report_")
        with zipfile.ZipFile(path) as zf:
            zf.extractall(tmpdir)
        csvs = sorted(Path(tmpdir).glob("amount-*.csv"))
        if not csvs:
            print(f"No amount-*.csv found in {path}", file=sys.stderr)
        return csvs

    if path.is_dir():
        return sorted(path.glob("amount-*.csv"))

    if path.suffix == ".csv":
        return [path]

    return []


def find_default_inputs() -> list[Path]:
    """Auto-discover zips, falling back to CSVs in . and usage_data/."""
    all_zips = sorted(Path(".").glob("*.zip")) + sorted(Path("usage_data").glob("*.zip"))
    if all_zips:
        return all_zips
    csvs = sorted(Path(".").glob("amount-*.csv")) + sorted(Path("usage_data").glob("amount-*.csv"))
    return csvs


def main():
    if len(sys.argv) > 1:
        inputs = [Path(a) for a in sys.argv[1:]]
    else:
        inputs = find_default_inputs()
        if not inputs:
            print("Usage: deepseek_report.py [file.zip|amount.csv ...]")
            print("       Place exported zip in . or usage_data/ for auto-detection.")
            sys.exit(1)

    all_rows = []
    for inp in inputs:
        for csv_path in collect_csvs(inp):
            all_rows.extend(parse_amount_csv(str(csv_path)))

    if not all_rows:
        print("No amount data found.", file=sys.stderr)
        sys.exit(1)

    data = cost_per_key(all_rows)
    print_table(data)


if __name__ == "__main__":
    main()
