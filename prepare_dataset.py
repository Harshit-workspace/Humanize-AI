
import csv
import random
from pathlib import Path

from datasets import load_dataset


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_FOLDER = Path(__file__).parent

OUTPUT_FILE = PROJECT_FOLDER / "expanded_training_data.csv"
ORIGINAL_FILE = PROJECT_FOLDER / "training_data.csv"

DATASET_URL = (
    "https://huggingface.co/datasets/"
    "Hello-SimpleAI/HC3/resolve/refs%2Fconvert%2Fparquet/"
    "all/train/0000.parquet"
)

MAX_EXAMPLES_PER_CLASS = 500
RANDOM_SEED = 42


# ==========================================
# CLEAN TEXT
# ==========================================

def clean_text(text):

    if not isinstance(text, str):
        return ""

    return " ".join(text.split()).strip()


# ==========================================
# LOAD ORIGINAL DATA
# ==========================================

def load_original_data():

    human_texts = []
    ai_texts = []

    if not ORIGINAL_FILE.exists():
        print("Original training_data.csv not found.")
        return human_texts, ai_texts

    with ORIGINAL_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            text = clean_text(row.get("text", ""))
            label = row.get("label", "").strip().lower()

            if len(text.split()) < 5:
                continue

            if label == "human":
                human_texts.append(text)

            elif label == "ai":
                ai_texts.append(text)

    return human_texts, ai_texts


# ==========================================
# PREPARE DATASET
# ==========================================

def prepare_dataset():

    print("=" * 55)
    print("       HUMAN TEXT AI - DATASET PREPARATION")
    print("=" * 55)

    print("\nLoading original training data...")

    original_human, original_ai = load_original_data()

    print("Original human examples:", len(original_human))
    print("Original AI examples:", len(original_ai))

    print("\nDownloading HC3 Parquet dataset...")

    dataset = load_dataset(
        "parquet",
        data_files=DATASET_URL,
        split="train"
    )

    human_texts = []
    ai_texts = []

    print("\nProcessing HC3 examples...")

    for row in dataset:

        human_answers = row.get("human_answers", [])
        ai_answers = row.get("chatgpt_answers", [])

        if isinstance(human_answers, str):
            human_answers = [human_answers]

        if isinstance(ai_answers, str):
            ai_answers = [ai_answers]

        for text in human_answers:

            text = clean_text(text)

            if len(text.split()) >= 30:
                human_texts.append(text)

        for text in ai_answers:

            text = clean_text(text)

            if len(text.split()) >= 30:
                ai_texts.append(text)

    # Remove duplicates
    human_texts = list(dict.fromkeys(human_texts))
    ai_texts = list(dict.fromkeys(ai_texts))

    random.seed(RANDOM_SEED)

    random.shuffle(human_texts)
    random.shuffle(ai_texts)

    # Select balanced HC3 examples
    sample_count = min(
        MAX_EXAMPLES_PER_CLASS,
        len(human_texts),
        len(ai_texts)
    )

    if sample_count == 0:
        raise ValueError("No suitable HC3 examples found.")

    human_texts = human_texts[:sample_count]
    ai_texts = ai_texts[:sample_count]

    # Preserve original examples
    human_texts.extend(original_human)
    ai_texts.extend(original_ai)

    # Remove duplicates again
    human_texts = list(dict.fromkeys(human_texts))
    ai_texts = list(dict.fromkeys(ai_texts))

    random.shuffle(human_texts)
    random.shuffle(ai_texts)

    # ======================================
    # SAVE DATASET
    # ======================================

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow(["text", "label"])

        for text in human_texts:
            writer.writerow([text, "human"])

        for text in ai_texts:
            writer.writerow([text, "ai"])

    print("\nDATASET PREPARATION COMPLETE")
    print("-" * 40)

    print("Human examples:", len(human_texts))
    print("AI examples:", len(ai_texts))
    print("Total examples:", len(human_texts) + len(ai_texts))

    print("\nSaved file:")
    print(OUTPUT_FILE)

    print("\nOriginal training_data.csv remains unchanged.")

    print("=" * 55)


# ==========================================
# RUN PROGRAM
# ==========================================

if __name__ == "__main__":

    try:
        prepare_dataset()

    except Exception as error:

        print("\nDATASET PREPARATION ERROR")
        print(error)
