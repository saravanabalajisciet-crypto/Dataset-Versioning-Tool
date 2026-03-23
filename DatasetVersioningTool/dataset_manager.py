import os
import csv
import json
import logging
from datetime import datetime


# ===================================
# BASE DIRECTORY (IMPORTANT FIX)
# ===================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ===================================
# LOGGING CONFIG
# ===================================
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "dataset.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ===================================
# VERSION MANAGEMENT
# ===================================
def get_version():
    version_path = os.path.join(BASE_DIR, "version.txt")

    if not os.path.exists(version_path):
        with open(version_path, "w") as f:
            f.write("0")

    with open(version_path, "r") as f:
        version = int(f.read().strip())

    return version


def update_version(new_version):
    version_path = os.path.join(BASE_DIR, "version.txt")
    with open(version_path, "w") as f:
        f.write(str(new_version))


# ===================================
# LOAD CSV
# ===================================
def load_csv(filename):
    file_path = os.path.join(BASE_DIR, filename)

    with open(file_path, "r") as file:
        reader = list(csv.DictReader(file))

    logging.info("CSV loaded successfully.")
    return reader


# ===================================
# CLEAN DATA
# ===================================
def clean_data(rows):
    cleaned = []
    removed_count = 0

    for row in rows:
        if all(row.values()):
            cleaned.append(row)
        else:
            removed_count += 1

    logging.info(f"Removed {removed_count} rows with missing values.")
    return cleaned, removed_count


# ===================================
# SAVE NEW VERSION
# ===================================
def save_version(cleaned_data, version):
    versions_dir = os.path.join(BASE_DIR, "versions")
    os.makedirs(versions_dir, exist_ok=True)

    filename = os.path.join(versions_dir, f"data_v{version}.csv")

    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=cleaned_data[0].keys())
        writer.writeheader()
        writer.writerows(cleaned_data)

    logging.info(f"Saved dataset version {version}")
    return filename


# ===================================
# GENERATE REPORT
# ===================================
def generate_report(version, original_count, cleaned_count, removed_count):
    report = {
        "version": version,
        "original_rows": original_count,
        "cleaned_rows": cleaned_count,
        "removed_rows": removed_count,
        "timestamp": str(datetime.now())
    }

    report_path = os.path.join(BASE_DIR, "report.json")

    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)

    logging.info("Report generated.")


# ===================================
# MAIN PROCESS
# ===================================
def run_pipeline():
    logging.info("Dataset versioning started.")

    version = get_version() + 1

    # ✅ Now it loads raw.csv from same folder
    data = load_csv("raw.csv")
    original_count = len(data)

    cleaned_data, removed_count = clean_data(data)
    cleaned_count = len(cleaned_data)

    filename = save_version(cleaned_data, version)
    update_version(version)

    generate_report(version, original_count, cleaned_count, removed_count)

    logging.info("Dataset versioning completed.")
    print(f"Dataset saved as {filename}")


if __name__ == "__main__":
    run_pipeline()
