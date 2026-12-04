
import csv
import re
import hashlib
from pathlib import Path

import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix,
    make_scorer
)


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_FOLDER = Path(__file__).parent

EXPANDED_DATA_PATH = PROJECT_FOLDER / "expanded_training_data.csv"
ORIGINAL_DATA_PATH = PROJECT_FOLDER / "training_data.csv"

MODEL_PATH = PROJECT_FOLDER / "ai_detector_model.joblib"

MINIMUM_WORDS = 30
MINIMUM_SAMPLES = 10

TEST_SIZE = 0.20
RANDOM_STATE = 42
MODEL_VERSION = 3


# ==========================================
# AI DETECTOR
# ==========================================

class AIDetector:

    def __init__(self):

        self.model = None
        self.training_count = 0
        self.metrics = {}
        self.classes = ["human", "ai"]
        self.training_error = None
        self.dataset_path = None

        try:

            if self.load_model():

                print("\nSaved AI Detector model loaded successfully!")

            else:

                print("\nTraining AI Detector...")

                self.train()

                print("\nAI Detector model trained successfully!")

        except Exception as error:

            self.training_error = str(error)

            print("\nAI Detector initialization failed:")
            print(error)

    # ======================================
    # TEXT PREPROCESSING
    # ======================================

    def preprocess_text(self, text):

        if not isinstance(text, str):
            return ""

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    # ======================================
    # SELECT DATASET
    # ======================================

    def get_dataset_path(self):

        if EXPANDED_DATA_PATH.exists():
            return EXPANDED_DATA_PATH

        if ORIGINAL_DATA_PATH.exists():
            return ORIGINAL_DATA_PATH

        raise FileNotFoundError(
            "Neither expanded_training_data.csv nor "
            "training_data.csv was found."
        )

    # ======================================
    # DATASET FINGERPRINT
    # ======================================

    def get_dataset_fingerprint(self, path):

        digest = hashlib.sha256()

        with path.open("rb") as file:

            for chunk in iter(
                lambda: file.read(1024 * 1024),
                b""
            ):

                digest.update(chunk)

        return digest.hexdigest()

    # ======================================
    # LOAD DATASET
    # ======================================

    def load_data(self):

        path = self.get_dataset_path()

        self.dataset_path = path

        texts = []
        labels = []

        with path.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:

                raise ValueError(
                    "Training CSV is empty or missing headers."
                )

            if not {"text", "label"}.issubset(
                set(reader.fieldnames)
            ):

                raise ValueError(
                    "CSV must contain text and label columns."
                )

            seen = {}

            for row in reader:

                text = self.preprocess_text(
                    row.get("text", "")
                )

                label = str(
                    row.get("label") or ""
                ).strip().lower()

                if not text:
                    continue

                if label not in ["human", "ai"]:
                    continue

                normalized_text = text.casefold()

                if normalized_text in seen:

                    if seen[normalized_text] != label:
                        seen[normalized_text] = None

                    continue

                seen[normalized_text] = label

            for text, label in seen.items():

                if label is not None:

                    texts.append(text)
                    labels.append(label)

        if not texts:

            raise ValueError(
                "No valid training examples found."
            )

        return texts, labels

    # ======================================
    # CREATE MODEL
    # ======================================

    def create_model(self):

        return Pipeline([

            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 2),
                    max_features=30000,
                    sublinear_tf=True,
                    min_df=1,
                    max_df=0.98,
                    strip_accents="unicode",
                    token_pattern=r"(?u)\b\w\w+\b"
                )
            ),

            (
                "classifier",
                LogisticRegression(
                    max_iter=1500,
                    class_weight="balanced",
                    C=1.0,
                    solver="liblinear",
                    random_state=RANDOM_STATE
                )
            )

        ])

    # ======================================
    # SAVE MODEL
    # ======================================

    def save_model(self, fingerprint):

        if self.model is None:

            raise RuntimeError(
                "Cannot save an untrained model."
            )

        model_data = {

            "model": self.model,
            "metrics": self.metrics,
            "training_count": self.training_count,
            "dataset_fingerprint": fingerprint,
            "dataset_path": self.dataset_path.name,
            "model_version": MODEL_VERSION

        }

        joblib.dump(model_data, MODEL_PATH)

        print("\nModel saved successfully:")
        print(MODEL_PATH)

    # ======================================
    # LOAD MODEL
    # ======================================

    def load_model(self):

        if not MODEL_PATH.exists():
            return False

        try:

            current_dataset = self.get_dataset_path()

            current_fingerprint = (
                self.get_dataset_fingerprint(current_dataset)
            )

            saved_data = joblib.load(MODEL_PATH)

            if not isinstance(saved_data, dict):
                return False

            if saved_data.get("model_version") != MODEL_VERSION:
                return False

            if (
                saved_data.get("dataset_fingerprint")
                != current_fingerprint
            ):

                print("\nDataset changed. Retraining model.")

                return False

            saved_model = saved_data.get("model")

            if saved_model is None:
                return False

            self.model = saved_model

            self.metrics = saved_data.get("metrics", {})

            self.training_count = saved_data.get(
                "training_count", 0
            )

            self.dataset_path = current_dataset

            self.training_error = None

            return True

        except Exception as error:

            print("\nCould not load saved model:")
            print(error)

            return False

    # ======================================
    # CROSS VALIDATION
    # ======================================

    def evaluate_cross_validation(self, texts, labels):

        class_counts = {
            label: labels.count(label)
            for label in ["human", "ai"]
        }

        folds = min(5, min(class_counts.values()))

        if folds < 2:

            raise ValueError(
                "Not enough examples for cross-validation."
            )

        cv = StratifiedKFold(
            n_splits=folds,
            shuffle=True,
            random_state=RANDOM_STATE
        )

        scoring = {

            "accuracy": "accuracy",

            "precision": make_scorer(
                precision_score,
                pos_label="ai",
                zero_division=0
            ),

            "recall": make_scorer(
                recall_score,
                pos_label="ai",
                zero_division=0
            ),

            "f1": make_scorer(
                f1_score,
                pos_label="ai",
                zero_division=0
            )

        }

        results = cross_validate(
            self.create_model(),
            texts,
            labels,
            cv=cv,
            scoring=scoring,
            return_train_score=False,
            n_jobs=-1
        )

        cv_metrics = {}

        for metric in scoring:

            scores = results["test_" + metric]

            cv_metrics[metric] = float(scores.mean())

            cv_metrics[metric + "_std"] = float(
                scores.std()
            )

        cv_metrics["folds"] = folds

        return cv_metrics

    # ======================================
    # TRAIN MODEL
    # ======================================

    def train(self):

        texts, labels = self.load_data()

        total_samples = len(texts)

        human_count = labels.count("human")
        ai_count = labels.count("ai")

        if total_samples < MINIMUM_SAMPLES:

            raise ValueError(
                f"At least {MINIMUM_SAMPLES} examples are required. "
                f"Found: {total_samples}"
            )

        if human_count < 5 or ai_count < 5:

            raise ValueError(
                "At least five examples from each class "
                "are required for reliable evaluation."
            )

        # ----------------------------------
        # HOLDOUT TRAINING AND TESTING
        # ----------------------------------

        X_train, X_test, y_train, y_test = train_test_split(
            texts,
            labels,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=labels
        )

        print("\nRunning 5-fold cross-validation...")

        cv_metrics = self.evaluate_cross_validation(
            texts,
            labels
        )

        print("\nTraining holdout evaluation model...")

        evaluation_model = self.create_model()

        evaluation_model.fit(X_train, y_train)

        predictions = evaluation_model.predict(X_test)

        tn, fp, fn, tp = confusion_matrix(
            y_test,
            predictions,
            labels=["human", "ai"]
        ).ravel()

        # ----------------------------------
        # HOLDOUT METRICS
        # ----------------------------------

        self.metrics = {

            "accuracy": float(
                accuracy_score(y_test, predictions)
            ),

            "precision": float(
                precision_score(
                    y_test,
                    predictions,
                    pos_label="ai",
                    zero_division=0
                )
            ),

            "recall": float(
                recall_score(
                    y_test,
                    predictions,
                    pos_label="ai",
                    zero_division=0
                )
            ),

            "f1_score": float(
                f1_score(
                    y_test,
                    predictions,
                    pos_label="ai",
                    zero_division=0
                )
            ),

            "test_samples": len(y_test),
            "training_samples": len(y_train),

            "true_negative": int(tn),
            "false_positive": int(fp),
            "false_negative": int(fn),
            "true_positive": int(tp),

            "human_samples": human_count,
            "ai_samples": ai_count,

            "cv_accuracy": cv_metrics["accuracy"],
            "cv_accuracy_std": cv_metrics["accuracy_std"],

            "cv_precision": cv_metrics["precision"],
            "cv_precision_std": cv_metrics["precision_std"],

            "cv_recall": cv_metrics["recall"],
            "cv_recall_std": cv_metrics["recall_std"],

            "cv_f1_score": cv_metrics["f1"],
            "cv_f1_score_std": cv_metrics["f1_std"],

            "cv_folds": cv_metrics["folds"]

        }

        # ----------------------------------
        # DISPLAY RESULTS
        # ----------------------------------

        print("\n" + "=" * 55)
        print("          HUMAN TEXT AI DETECTOR")
        print("              MODEL EVALUATION")
        print("=" * 55)

        print("\nDATASET INFORMATION")

        print("Dataset:", self.dataset_path.name)
        print("Total samples:", total_samples)
        print("Human samples:", human_count)
        print("AI samples:", ai_count)

        print("\nHOLDOUT EVALUATION")

        print("Training samples:", len(X_train))
        print("Testing samples:", len(X_test))

        print("\nCLASSIFICATION REPORT")

        print(
            classification_report(
                y_test,
                predictions,
                labels=["human", "ai"],
                zero_division=0
            )
        )

        print("\nHOLDOUT PERFORMANCE")

        for name in [
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ]:

            print(
                name.upper() + ":",
                round(self.metrics[name] * 100, 2),
                "%"
            )

        print("\nCROSS-VALIDATION RESULTS")

        for name in [
            "accuracy",
            "precision",
            "recall",
            "f1_score"
        ]:

            mean = cv_metrics[name]
            std = cv_metrics[name + "_std"]

            print(
                name.upper() + ":",
                round(mean * 100, 2),
                "% (+/-",
                round(std * 100, 2),
                "%)"
            )

        print("\nCONFUSION MATRIX")

        print("True Negative:", tn)
        print("False Positive:", fp)
        print("False Negative:", fn)
        print("True Positive:", tp)

        print("=" * 55)

        # ----------------------------------
        # TRAIN FINAL MODEL ON ALL DATA
        # ----------------------------------

        print("\nTraining final model using all examples...")

        self.model = self.create_model()

        self.model.fit(texts, labels)

        self.training_count = total_samples

        self.training_error = None

        fingerprint = self.get_dataset_fingerprint(
            self.dataset_path
        )

        self.save_model(fingerprint)

        return self.metrics

    # ======================================
    # PREDICT TEXT
    # ======================================

    def predict(self, text):

        if self.model is None:

            raise RuntimeError(
                "Model is not trained. "
                + str(self.training_error)
            )

        text = self.preprocess_text(text)

        if not text:

            raise ValueError(
                "Please enter some text."
            )

        word_count = len(text.split())

        if word_count < MINIMUM_WORDS:

            raise ValueError(
                f"Please enter at least {MINIMUM_WORDS} words. "
                f"Your text contains {word_count} words."
            )

        probabilities = self.model.predict_proba([text])[0]

        class_index = list(
            self.model.classes_
        ).index("ai")

        ai_probability = float(
            probabilities[class_index]
        )

        if ai_probability >= 0.5:

            prediction = "AI-like patterns"

        else:

            prediction = "Human-like patterns"

        return ai_probability, prediction

    # ======================================
    # GET MODEL INFORMATION
    # ======================================

    def get_model_info(self):

        return {

            "model_name": "TF-IDF + Logistic Regression",

            "model_version": MODEL_VERSION,

            "training_samples": self.training_count,

            "metrics": self.metrics.copy(),

            "model_trained": self.model is not None,

            "training_error": self.training_error,

            "dataset": (
                self.dataset_path.name
                if self.dataset_path
                else None
            ),

            "model_saved": MODEL_PATH.exists()

        }
