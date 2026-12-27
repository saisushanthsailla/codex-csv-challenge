import argparse
import csv
from pathlib import Path


def clean_csv(source: Path, destination: Path) -> None:
    with source.open(newline="", encoding="utf-8-sig") as input_file:
        reader = csv.reader(input_file)
        header = next(reader, None)
        if not header or any(not name.strip() for name in header):
            raise ValueError("CSV must have a nonempty header")
        if len(set(header)) != len(header) or "missing_fields" in header:
            raise ValueError("CSV headers must be unique and exclude missing_fields")
        rows = list(reader)

    unique_rows = list(dict.fromkeys(tuple(row) for row in rows))
    flagged_rows = 0
    with destination.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.writer(output_file)
        writer.writerow([*header, "missing_fields"])
        for row in unique_rows:
            if len(row) != len(header):
                raise ValueError("Row length does not match the CSV header")
            missing = [name for name, value in zip(header, row) if not value.strip()]
            flagged_rows += bool(missing)
            writer.writerow([*row, "; ".join(missing)])

    print(f"Input rows: {len(rows)}")
    print(f"Output rows: {len(unique_rows)}")
    print(f"Exact duplicates removed: {len(rows) - len(unique_rows)}")
    print(f"Rows flagged for missing values: {flagged_rows}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Deduplicate a CSV and flag missing values.")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    clean_csv(args.source, args.destination)
