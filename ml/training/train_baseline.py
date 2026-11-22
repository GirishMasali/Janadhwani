"""
JANADHWANI Baseline ML Training Script
Trains TF-IDF + Calibrated LinearSVC and MultinomialNB models for:
1. Department classification (7 classes)
2. Category classification (24 classes)
3. Urgency classification (4 classes)

Features:
- Subword character n-grams (char_wb, 2-5) + word n-grams (1-2) tailored for Kannada morphology.
- Models saved with joblib under ml/models/.
"""

import json
import os
import sys
import joblib
import pandas as pd
from datetime import datetime
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.svm import LinearSVC

# Add project root to sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, BASE_DIR)

from backend.app.nlp.preprocessing import kannada_pipeline, PREPROCESSING_VERSION
from backend.app.nlp.preprocessing.pipeline import kannada_text_preprocessor

MODEL_VERSION = "v1.0.0"
RANDOM_STATE = 42


def build_kannada_feature_extractor() -> FeatureUnion:
    """Constructs a linguistically motivated feature union combining word-level TF-IDF

    and subword character-level n-grams tailored for Kannada inflectional morphology.
    """
    word_vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=1,
        sublinear_tf=True,
        preprocessor=kannada_text_preprocessor
    )

    char_vectorizer = TfidfVectorizer(
        analyzer="char_wb",
        ngram_range=(2, 4),
        min_df=2,
        sublinear_tf=True,
        preprocessor=kannada_text_preprocessor
    )

    return FeatureUnion([
        ("word_tfidf", word_vectorizer),
        ("char_tfidf", char_vectorizer)
    ])


def train_models():
    train_path = os.path.join(BASE_DIR, "data", "train", "train.json")
    val_path = os.path.join(BASE_DIR, "data", "validation", "validation.json")
    models_dir = os.path.join(BASE_DIR, "ml", "models")
    os.makedirs(models_dir, exist_ok=True)

    print(f"Loading training data from {train_path}...")
    with open(train_path, "r", encoding="utf-8") as f:
        train_data = json.load(f)
    with open(val_path, "r", encoding="utf-8") as f:
        val_data = json.load(f)

    # Combine train + validation for full final baseline training
    combined_data = train_data + val_data
    df_train = pd.DataFrame(combined_data)

    X_train = df_train["text"].tolist()
    y_dept = df_train["department"].tolist()
    y_cat = df_train["category"].tolist()
    y_urg = df_train["urgency"].tolist()

    print(f"Total training samples: {len(X_train)}")

    # 1. Department Models (SVM & Naive Bayes)
    print("\n--- Training Department Classifiers (7 classes) ---")
    dept_svm_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", CalibratedClassifierCV(LinearSVC(C=1.0, random_state=RANDOM_STATE, max_iter=2000), cv=3))
    ])
    dept_svm_pipe.fit(X_train, y_dept)
    joblib.dump(dept_svm_pipe, os.path.join(models_dir, "department_model.joblib"))

    dept_nb_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", MultinomialNB(alpha=0.1))
    ])
    dept_nb_pipe.fit(X_train, y_dept)
    joblib.dump(dept_nb_pipe, os.path.join(models_dir, "department_nb_model.joblib"))
    print("Saved department_model.joblib & department_nb_model.joblib")

    # 2. Category Models (SVM & Naive Bayes)
    print("\n--- Training Category Classifiers (24 classes) ---")
    cat_svm_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", CalibratedClassifierCV(LinearSVC(C=1.0, random_state=RANDOM_STATE, max_iter=2000), cv=3))
    ])
    cat_svm_pipe.fit(X_train, y_cat)
    joblib.dump(cat_svm_pipe, os.path.join(models_dir, "category_model.joblib"))

    cat_nb_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", MultinomialNB(alpha=0.1))
    ])
    cat_nb_pipe.fit(X_train, y_cat)
    joblib.dump(cat_nb_pipe, os.path.join(models_dir, "category_nb_model.joblib"))
    print("Saved category_model.joblib & category_nb_model.joblib")

    # 3. Urgency Models (SVM & Naive Bayes)
    print("\n--- Training Urgency Classifiers (4 tiers) ---")
    urg_svm_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", CalibratedClassifierCV(LinearSVC(C=1.0, random_state=RANDOM_STATE, max_iter=2000), cv=3))
    ])
    urg_svm_pipe.fit(X_train, y_urg)
    joblib.dump(urg_svm_pipe, os.path.join(models_dir, "urgency_model.joblib"))

    urg_nb_pipe = Pipeline([
        ("features", build_kannada_feature_extractor()),
        ("clf", MultinomialNB(alpha=0.1))
    ])
    urg_nb_pipe.fit(X_train, y_urg)
    joblib.dump(urg_nb_pipe, os.path.join(models_dir, "urgency_nb_model.joblib"))
    print("Saved urgency_model.joblib & urgency_nb_model.joblib")

    print(f"\nAll baseline models successfully trained and exported under {models_dir}")


if __name__ == "__main__":
    train_models()
