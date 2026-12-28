"""Summarize purchase order line values by vendor and currency."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path


REQUIRED_COLUMNS = {"po_number", "vendor", "item", "quantity", "unit_price", "currency"}


def summarize(path):
    """Return (vendor, currency, total) tuples, ordered by total descending."""
    totals = defaultdict(Decimal)
    with Path(path).open(newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
        for row in reader:
            try:
                vendor = (row["vendor"] or "").strip()
                currency = (row["currency"] or "").strip().upper()
                quantity = Decimal(row["quantity"] or "")
                price = Decimal(row["unit_price"] or "")
                if not vendor or not currency or not quantity.is_finite() or not price.is_finite():
                    raise ValueError("vendor, currency and finite numeric values are required")
                totals[vendor, currency] += quantity * price
            except (InvalidOperation, ValueError) as exc:
                raise ValueError(f"Invalid data on CSV line {reader.line_num}: {exc}") from exc
    return sorted(((vendor, currency, total) for (vendor, currency), total in totals.items()),
                  key=lambda entry: (-entry[2], entry[0], entry[1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", nargs="?", default="purchase_orders.csv")
    args = parser.parse_args()
    try:
        totals = summarize(args.csv_file)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"Error: {exc}\n")
    for vendor, currency, total in totals:
        print(f"{vendor}: {currency} {total:,.2f}")


if __name__ == "__main__":
    main()
