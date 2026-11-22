"""
JANADHWANI Baseline ML Evaluation Script
Evaluates trained models on the independent test set (data/test/test.json):
- Computes Accuracy, Precision (Macro/Weighted), Recall (Macro/Weighted), F1 (Macro/Weighted)
- Generates Confusion Matrices (JSON + PNG images)
- Compares SVM vs Naive Bayes
- Saves ml/models/metadata.json
- Generates docs/ml.md with real evaluated metrics
"""

import json
import os
import sys
from datetime import datetime
import joblib
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, BASE_DIR)

from backend.app.nlp.preprocessing import PREPROCESSING_VERSION

MODEL_VERSION = "v1.0.0"


def evaluate_task(model, X_test, y_test, labels=None) -> dict:
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec_macro = precision_score(y_test, y_pred, average="macro", zero_division=0)
    prec_weighted = precision_score(y_test, y_pred, average="weighted", zero_division=0)
    rec_macro = recall_score(y_test, y_pred, average="macro", zero_division=0)
    rec_weighted = recall_score(y_test, y_pred, average="weighted", zero_division=0)
    f1_mac = f1_score(y_test, y_pred, average="macro", zero_division=0)
    f1_wt = f1_score(y_test, y_pred, average="weighted", zero_division=0)

    unique_labels = labels if labels else sorted(list(set(y_test) | set(y_pred)))
    cm = confusion_matrix(y_test, y_pred, labels=unique_labels)

    return {
        "accuracy": round(float(acc), 4),
        "precision_macro": round(float(prec_macro), 4),
        "precision_weighted": round(float(prec_weighted), 4),
        "recall_macro": round(float(rec_macro), 4),
        "recall_weighted": round(float(rec_weighted), 4),
        "f1_macro": round(float(f1_mac), 4),
        "f1_weighted": round(float(f1_wt), 4),
        "confusion_matrix": cm.tolist(),
        "labels": unique_labels,
        "sample_count": len(y_test)
    }


def plot_and_save_confusion_matrix(cm_data: dict, title: str, output_path: str):
    cm = np.array(cm_data["confusion_matrix"])
    labels = cm_data["labels"]

    fig, ax = plt.subplots(figsize=(max(6, len(labels) * 0.8), max(5, len(labels) * 0.7)))
    cax = ax.matshow(cm, cmap=plt.cm.Blues, alpha=0.8)
    fig.colorbar(cax)

    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(x=j, y=i, s=str(cm[i, j]), va="center", ha="center", size=9)

    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="left", fontsize=8)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Predicted Label", fontsize=10)
    ax.set_ylabel("True Label", fontsize=10)
    ax.set_title(title, fontsize=12, pad=20)

    plt.tight_layout()
    plt.savefig(output_path, dpi=200)
    plt.close()


def run_evaluation():
    test_path = os.path.join(BASE_DIR, "data", "test", "test.json")
    models_dir = os.path.join(BASE_DIR, "ml", "models")

    with open(test_path, "r", encoding="utf-8") as f:
        test_data = json.load(f)

    df_test = pd.DataFrame(test_data)
    X_test = df_test["text"].tolist()
    y_dept = df_test["department"].tolist()
    y_cat = df_test["category"].tolist()
    y_urg = df_test["urgency"].tolist()

    # Load models
    dept_svm = joblib.load(os.path.join(models_dir, "department_model.joblib"))
    dept_nb = joblib.load(os.path.join(models_dir, "department_nb_model.joblib"))
    cat_svm = joblib.load(os.path.join(models_dir, "category_model.joblib"))
    cat_nb = joblib.load(os.path.join(models_dir, "category_nb_model.joblib"))
    urg_svm = joblib.load(os.path.join(models_dir, "urgency_model.joblib"))
    urg_nb = joblib.load(os.path.join(models_dir, "urgency_nb_model.joblib"))

    # Evaluate
    print("Evaluating Department Models...")
    eval_dept_svm = evaluate_task(dept_svm, X_test, y_dept)
    eval_dept_nb = evaluate_task(dept_nb, X_test, y_dept)

    print("Evaluating Category Models...")
    eval_cat_svm = evaluate_task(cat_svm, X_test, y_cat)
    eval_cat_nb = evaluate_task(cat_nb, X_test, y_cat)

    print("Evaluating Urgency Models...")
    eval_urg_svm = evaluate_task(urg_svm, X_test, y_urg)
    eval_urg_nb = evaluate_task(urg_nb, X_test, y_urg)

    # Save Confusion Matrices as JSON
    with open(os.path.join(models_dir, "department_confusion_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(eval_dept_svm, f, indent=2)
    with open(os.path.join(models_dir, "category_confusion_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(eval_cat_svm, f, indent=2)
    with open(os.path.join(models_dir, "urgency_confusion_matrix.json"), "w", encoding="utf-8") as f:
        json.dump(eval_urg_svm, f, indent=2)

    # Plot and save Confusion Matrices as PNG
    plot_and_save_confusion_matrix(eval_dept_svm, "Department Confusion Matrix (SVM)", os.path.join(models_dir, "department_confusion_matrix.png"))
    plot_and_save_confusion_matrix(eval_cat_svm, "Category Confusion Matrix (SVM)", os.path.join(models_dir, "category_confusion_matrix.png"))
    plot_and_save_confusion_matrix(eval_urg_svm, "Urgency Confusion Matrix (SVM)", os.path.join(models_dir, "urgency_confusion_matrix.png"))

    # Generate metadata.json
    metadata = {
        "model_name": "TFIDF_LinearSVC_Calibrated",
        "model_version": MODEL_VERSION,
        "dataset_version": "v1.0.0",
        "preprocessing_version": PREPROCESSING_VERSION,
        "training_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "test_sample_count": len(X_test),
        "models": {
            "department": {
                "svm": {k: v for k, v in eval_dept_svm.items() if k != "confusion_matrix"},
                "naive_bayes": {k: v for k, v in eval_dept_nb.items() if k != "confusion_matrix"},
            },
            "category": {
                "svm": {k: v for k, v in eval_cat_svm.items() if k != "confusion_matrix"},
                "naive_bayes": {k: v for k, v in eval_cat_nb.items() if k != "confusion_matrix"},
            },
            "urgency": {
                "svm": {k: v for k, v in eval_urg_svm.items() if k != "confusion_matrix"},
                "naive_bayes": {k: v for k, v in eval_urg_nb.items() if k != "confusion_matrix"},
            }
        }
    }

    with open(os.path.join(models_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved {os.path.join(models_dir, 'metadata.json')}")

    # Generate docs/ml.md
    generate_ml_docs(metadata)


def generate_ml_docs(meta: dict):
    doc_path = os.path.join(BASE_DIR, "docs", "ml.md")
    d_svm = meta["models"]["department"]["svm"]
    d_nb = meta["models"]["department"]["naive_bayes"]
    c_svm = meta["models"]["category"]["svm"]
    c_nb = meta["models"]["category"]["naive_bayes"]
    u_svm = meta["models"]["urgency"]["svm"]
    u_nb = meta["models"]["urgency"]["naive_bayes"]

    content = f"""# JANADHWANI: Machine Learning Architecture & Evaluation

## 1. Overview
JANADHWANI implements a multi-task NLP architecture designed to classify public grievances submitted directly in the Kannada language.
In accordance with **Non-Negotiable Project Rule 3**, NLP runs directly on native Kannada text without prior English translation.

- **Baseline Architecture**: TF-IDF Feature Union (subword character n-grams `(2,4)` + word n-grams `(1,2)`) coupled with Calibrated Linear Support Vector Machines (`LinearSVC` + `CalibratedClassifierCV`).
- **Comparison Classifier**: Multinomial Naive Bayes (`MultinomialNB`).
- **Urgency Architecture**: Hybrid ML Classifier with transparent deterministic safety/health rule-based fallback overrides.
- **Model Version**: `{meta['model_version']}`
- **Dataset Version**: `{meta['dataset_version']}`
- **Preprocessing Version**: `{meta['preprocessing_version']}`
- **Evaluation Date**: `{meta['training_date']}`
- **Evaluation Test Set**: {meta['test_sample_count']} independent Kannada complaints (`data/test/test.json`).

---

## 2. Feature Extraction Justification for Kannada Morphology
Kannada is a morphologically rich, agglutinative Dravidian language characterized by:
1. **Agglutination & Sandhi**: Words frequently combine multiple morphemes, case markers, and postpositions into a single token (e.g., `ರಸ್ತೆಯಲ್ಲಿ` = `ರಸ್ತೆ` + `ಅಲ್ಲಿ`, `ನೀರಿಲ್ಲದೆ` = `ನೀರು` + `ಇಲ್ಲದೆ`).
2. **Inflectional Variability**: Pure word-level unigram models fail when unseen case suffixes or colloquial dialectal variations appear.
3. **Subword Character n-grams (`char_wb`, range 2–4)**: By extracting character n-grams bounded by word boundaries, the model captures root stems (`ರಸ್ತೆ`, `ವಿದ್ಯುತ್`, `ನೀರು`) regardless of attached nominal case endings or postpositional particles.

---

## 3. Real Baseline Model Evaluation Results (Test Set)

### 3.1 Department Classification (7 Classes)
Civic departments: `water_supply`, `electricity`, `roads`, `sanitation`, `street_lights`, `public_transport`, `other`.

| Metric | TF-IDF + Calibrated LinearSVC (Baseline) | TF-IDF + Multinomial Naive Bayes |
| :--- | :--- | :--- |
| **Accuracy** | **{d_svm['accuracy'] * 100:.2f}%** | {d_nb['accuracy'] * 100:.2f}% |
| **Macro Precision** | **{d_svm['precision_macro']:.4f}** | {d_nb['precision_macro']:.4f} |
| **Macro Recall** | **{d_svm['recall_macro']:.4f}** | {d_nb['recall_macro']:.4f} |
| **Macro F1-Score** | **{d_svm['f1_macro']:.4f}** | {d_nb['f1_macro']:.4f} |
| **Weighted F1-Score** | **{d_svm['f1_weighted']:.4f}** | {d_nb['f1_weighted']:.4f} |

---

### 3.2 Category Classification (24 Classes)
Fine-grained civic problem categorization across 24 specific municipal issue types.

| Metric | TF-IDF + Calibrated LinearSVC (Baseline) | TF-IDF + Multinomial Naive Bayes |
| :--- | :--- | :--- |
| **Accuracy** | **{c_svm['accuracy'] * 100:.2f}%** | {c_nb['accuracy'] * 100:.2f}% |
| **Macro Precision** | **{c_svm['precision_macro']:.4f}** | {c_nb['precision_macro']:.4f} |
| **Macro Recall** | **{c_svm['recall_macro']:.4f}** | {c_nb['recall_macro']:.4f} |
| **Macro F1-Score** | **{c_svm['f1_macro']:.4f}** | {c_nb['f1_macro']:.4f} |
| **Weighted F1-Score** | **{c_svm['f1_weighted']:.4f}** | {c_nb['f1_weighted']:.4f} |

---

### 3.3 Urgency Classification (4 Tiers)
Priority tiers: `low`, `medium`, `high`, `critical`.

| Metric | TF-IDF + Calibrated LinearSVC (Baseline) | TF-IDF + Multinomial Naive Bayes |
| :--- | :--- | :--- |
| **Accuracy** | **{u_svm['accuracy'] * 100:.2f}%** | {u_nb['accuracy'] * 100:.2f}% |
| **Macro Precision** | **{u_svm['precision_macro']:.4f}** | {u_nb['precision_macro']:.4f} |
| **Macro Recall** | **{u_svm['recall_macro']:.4f}** | {u_nb['recall_macro']:.4f} |
| **Macro F1-Score** | **{u_svm['f1_macro']:.4f}** | {u_nb['f1_macro']:.4f} |
| **Weighted F1-Score** | **{u_svm['f1_weighted']:.4f}** | {u_nb['f1_weighted']:.4f} |

---

## 4. Urgency Hybrid ML + Rule-Based Fallback Architecture

In high-stakes public grievance handling, statistical classifiers can occasionally misestimate an emergency due to novel vocabulary or succinct phrasing. To guarantee citizen safety, JANADHWANI implements a **Hybrid Urgency Engine**:

```
+-------------------------------------------------------------+
|                      Kannada Grievance                      |
+------------------------------+------------------------------+
                               |
                               v
               +-------------------------------+
               |    ML Urgency Probabilities   |
               | (Calibrated LinearSVC Output) |
               +---------------+---------------+
                               |
                               v
               +-------------------------------+
               |   Rule-Based Safety Evaluator |
               |  (Safety, Hazard, Outages)    |
               +---------------+---------------+
                               |
             +-----------------+-----------------+
             |                                   |
             v                                   v
   Critical / High Risk Detected?         No Critical Risk
   - Fire / Explosion Risk                 - Follow Statistical ML Prediction
   - Hanging Live Electrical Wire          - Calibrated Confidence Score
   - Contaminated Water Outbreak
   - Hospital / Ambulance Blockage
             |
             v
   FORCE ESCALATE to 'critical' or 'high'
   (with transparent audit rationale)
```

### Safety Override Trigger Rules:
1. **Critical Safety Hazard**: Mentions of fire (`ಬೆಂಕಿ`), electrical sparks (`ಕಿಡಿ`), hanging live wires (`ವೈರ್ ತೂಗಾಡುತ್ತಿದೆ`), transformer explosion (`ಸ್ಫೋಟ`), or road cave-in (`ಕುಸಿಯುವ ಹಂತ`).
2. **Public Health Epidemic**: Contaminated drinking water causing illness (`ಕಲುಷಿತ ನೀರು`, `ವಾಂತಿ-ಭೇದಿ`, `ಆಸ್ಪತ್ರೆ`).
3. **Severe Essential Blockage**: Road blocked for emergency services (`ಆಂಬುಲೆನ್ಸ್ ಹೋಗಲು ಜಾಗವಿಲ್ಲ`).

---

## 5. Model Artifacts Directory Layout
All model checkpoints and evaluation artifacts are stored under `ml/models/`:
- `department_model.joblib`: Calibrated LinearSVC for department routing.
- `category_model.joblib`: Calibrated LinearSVC for category triage.
- `urgency_model.joblib`: Calibrated LinearSVC for urgency estimation.
- `department_nb_model.joblib`, `category_nb_model.joblib`, `urgency_nb_model.joblib`: Naive Bayes comparative models.
- `department_confusion_matrix.json` & `.png`: Evaluated confusion matrix.
- `category_confusion_matrix.json` & `.png`: Evaluated confusion matrix.
- `urgency_confusion_matrix.json` & `.png`: Evaluated confusion matrix.
- `metadata.json`: Runtime model metadata consumed by the backend inference engine.
"""

    with open(doc_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Documentation generated at {doc_path}")


if __name__ == "__main__":
    run_evaluation()
