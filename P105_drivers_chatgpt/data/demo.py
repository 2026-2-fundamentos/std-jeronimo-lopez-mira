import csv
from collections import defaultdict
from pathlib import Path


DATA_DIR = Path(__file__).resolve().parent
INPUT_FILE = DATA_DIR / "timesheet.csv"
OUTPUT_FILE = DATA_DIR / "demo.csv"


def main():
    totals = defaultdict(lambda: [0.0, 0.0, 0])

    with INPUT_FILE.open("r", newline="", encoding="utf-8-sig") as source:
        for row in csv.DictReader(source):
            driver_id = row["driverId"]
            totals[driver_id][0] += float(row["hours-logged"])
            totals[driver_id][1] += float(row["miles-logged"])
            totals[driver_id][2] += 1

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.writer(destination)
        writer.writerow(
            ["driverId", "average-hours-logged", "average-miles-logged"]
        )
        for driver_id in sorted(totals, key=int):
            hours, miles, count = totals[driver_id]
            writer.writerow(
                [driver_id, f"{hours / count:.2f}", f"{miles / count:.2f}"]
            )


if __name__ == "__main__":
    main()
