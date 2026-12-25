"""Load and sanity-check the labeled test set in eval/labels.csv.

Run from the repo root:
    .venv\\Scripts\\python -m virc.labels
"""

import csv
import sys
from collections import Counter
from pathlib import Path

from virc import taxonomy

REPO = Path(__file__).resolve().parents[1]
LABELS = REPO / "eval" / "labels.csv"
PHOTOS = REPO / "data" / "photos"
MIN_PER_CATEGORY = 3  # with fewer photos than this, per-category accuracy is just noise


def load_labels(path: Path) -> list[dict[str, str]]:
    """Read the labels file into one dict per row, keyed by column name.

    newline="" is what the csv module asks for; utf-8-sig also handles the
    invisible marker (BOM) Excel adds when it saves a CSV.
    """
    labels = []
    with open(path, newline="", encoding="utf-8-sig") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            labels.append(row)
    return labels


def check_row(row: dict[str, str]) -> list[str]:
    """Return every problem with one row. An empty list means the row is fine."""
    row_issues = []
    full = PHOTOS / row["filename"]
    if not full.exists():
        row_issues.append(f"{row['filename']}: photo not found.")

    for column, value in row.items():
        if column == "filename":
            continue
        if not taxonomy.is_valid(column, value):
            row_issues.append(f"{row['filename']}: {value!r} is not a valid {column}.")
    return row_issues


def count_by(rows: list[dict[str, str]], field: str) -> Counter[str]:
    """How many rows have each value of `field`, e.g. Counter({"jeans": 4, "hoodie": 2})."""
    return Counter(row[field] for row in rows)


def main() -> None:
    """Check the whole labels file, print every problem, and exit 1 if there were any."""
    labels = load_labels(LABELS)
    issues = []
    if not labels:
        issues.append(f"{LABELS.name} has no rows yet.")
    for row in labels:
        issues.extend(check_row(row))

    filename_counts = count_by(labels, "filename")
    for filename, count in filename_counts.items():
        if count > 1:
            issues.append(f"{filename}: listed {count} times.")

    photos_per_category = count_by(labels, "category")
    for category, count in photos_per_category.most_common():
        print(f"{category}: {count}")
        if count < MIN_PER_CATEGORY:
            issues.append(f"{category}: only {count} photos. (Needs at least {MIN_PER_CATEGORY})")

    # Only categories I own are in the test set (decision 002), so an empty
    # category is information, not a problem.
    empty_categories = taxonomy.all_categories().difference(photos_per_category)
    print(f"\nNot in the test set ({len(empty_categories)}):")
    for category in sorted(empty_categories):
        print(f"  {category}")

    if issues:
        print("\nProblems:")
    for issue in issues:
        print(issue)
    if issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
