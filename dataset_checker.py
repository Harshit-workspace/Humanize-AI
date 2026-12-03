
import csv
from pathlib import Path
from collections import Counter


# ==========================================
# DATASET CONFIGURATION
# ==========================================

PROJECT_FOLDER = Path(__file__).parent

EXPANDED_DATASET = PROJECT_FOLDER / "expanded_training_data.csv"
ORIGINAL_DATASET = PROJECT_FOLDER / "training_data.csv"


# ==========================================
# CHECK DATASET
# ==========================================

def check_dataset(file_path=None):

    # Use expanded dataset by default
    if file_path is None:

        if EXPANDED_DATASET.exists():
            file_path = EXPANDED_DATASET

        else:
            file_path = ORIGINAL_DATASET

    file_path = Path(file_path)

    if not file_path.exists():

        return {
            "error": f"Dataset file not found: {file_path}"
        }

    total_rows = 0
    valid_rows = 0
    empty_texts = 0
    missing_labels = 0
    invalid_labels = 0
    duplicates = 0

    label_counts = Counter()
    seen_texts = set()

    allowed_labels = {"human", "ai"}

    try:

        with file_path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:

                return {
                    "error": "CSV file has no header."
                }

            required_columns = {"text", "label"}

            if not required_columns.issubset(
                set(reader.fieldnames)
            ):

                return {
                    "error": "CSV must contain text and label columns."
                }

            for row in reader:

                total_rows += 1

                text = (
                    row.get("text") or ""
                ).strip()

                label = (
                    row.get("label") or ""
                ).strip().lower()

                if not text:
                    empty_texts += 1

                if not label:

                    missing_labels += 1
                    continue

                if label not in allowed_labels:

                    invalid_labels += 1
                    continue

                if not text:
                    continue

                normalized_text = text.casefold()

                if normalized_text in seen_texts:

                    duplicates += 1

                else:

                    seen_texts.add(normalized_text)

                label_counts[label] += 1

                valid_rows += 1

    except Exception as error:

        return {
            "error": str(error)
        }

    human_count = label_counts["human"]
    ai_count = label_counts["ai"]

    if human_count == 0 and ai_count == 0:

        balance = "No valid labelled records"

    elif human_count == ai_count:

        balance = "Balanced"

    else:

        balance = "Imbalanced"

    return {

        "dataset_file": file_path.name,

        "total_rows": total_rows,

        "valid_rows": valid_rows,

        "human_count": human_count,

        "ai_count": ai_count,

        "empty_texts": empty_texts,

        "missing_labels": missing_labels,

        "invalid_labels": invalid_labels,

        "duplicates": duplicates,

        "balance": balance

    }
