import json
import os
import pandas as pd
import pytest

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

EXPECTED_DEPARTMENTS = {
    "water_supply",
    "electricity",
    "roads",
    "sanitation",
    "street_lights",
    "public_transport",
    "other"
}

EXPECTED_CATEGORIES = {
    "no_supply", "pipeline_leakage", "contamination", "low_pressure",
    "power_outage", "transformer_issue", "meter_issue",
    "pothole", "damaged_road", "road_blockage", "drainage_issue",
    "garbage_accumulation", "waste_collection_problem", "public_toilet_issue", "sewage_problem",
    "light_not_working", "multiple_lights_not_working", "damaged_pole", "poor_illumination",
    "bus_delay", "bus_availability", "bus_stop_issue", "overcrowding",
    "general_complaint"
}

EXPECTED_URGENCIES = {"low", "medium", "high", "critical"}


def test_dataset_files_exist_in_all_formats():
    """Verify raw, processed, and split files exist in both JSON and CSV formats."""
    expected_files = [
        "data/raw/kannada_grievances_raw.json",
        "data/raw/kannada_grievances_raw.csv",
        "data/processed/kannada_grievances_clean.json",
        "data/processed/kannada_grievances_clean.csv",
        "data/train/train.json",
        "data/train/train.csv",
        "data/validation/validation.json",
        "data/validation/validation.csv",
        "data/test/test.json",
        "data/test/test.csv",
        "data/duplicate_pairs_eval.json",
        "data/duplicate_pairs_eval.csv",
        "docs/dataset.md",
    ]
    for rel_path in expected_files:
        full_path = os.path.join(BASE_DIR, rel_path)
        assert os.path.exists(full_path), f"Required file missing: {rel_path}"
        assert os.path.getsize(full_path) > 0, f"File is empty: {rel_path}"


def test_dataset_schema_and_integrity():
    """Verify that every record contains valid, non-null fields and conforms to taxonomy."""
    clean_path = os.path.join(BASE_DIR, "data", "processed", "kannada_grievances_clean.json")
    with open(clean_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert len(data) >= 250, f"Dataset has too few records: {len(data)}"

    found_depts = set()
    found_cats = set()
    found_urgencies = set()

    for item in data:
        assert "id" in item and item["id"]
        assert "text" in item and len(item["text"].strip()) >= 10
        assert item["language"] == "kn"

        dept = item["department"]
        cat = item["category"]
        urg = item["urgency"]

        assert dept in EXPECTED_DEPARTMENTS
        assert cat in EXPECTED_CATEGORIES
        assert urg in EXPECTED_URGENCIES

        found_depts.add(dept)
        found_cats.add(cat)
        found_urgencies.add(urg)

    assert found_depts == EXPECTED_DEPARTMENTS
    assert found_cats == EXPECTED_CATEGORIES
    assert found_urgencies == EXPECTED_URGENCIES


def test_split_counts_and_zero_leakage():
    """Verify that train, validation, and test splits sum up to full clean dataset and have zero overlap."""
    train_path = os.path.join(BASE_DIR, "data", "train", "train.json")
    val_path = os.path.join(BASE_DIR, "data", "validation", "validation.json")
    test_path = os.path.join(BASE_DIR, "data", "test", "test.json")
    clean_path = os.path.join(BASE_DIR, "data", "processed", "kannada_grievances_clean.json")

    with open(train_path, "r", encoding="utf-8") as f:
        train_data = json.load(f)
    with open(val_path, "r", encoding="utf-8") as f:
        val_data = json.load(f)
    with open(test_path, "r", encoding="utf-8") as f:
        test_data = json.load(f)
    with open(clean_path, "r", encoding="utf-8") as f:
        clean_data = json.load(f)

    # Count integrity
    assert len(train_data) + len(val_data) + len(test_data) == len(clean_data)
    assert len(train_data) > 0
    assert len(val_data) > 0
    assert len(test_data) > 0

    # Cross-split leakage check: exact text sets
    train_texts = {d["text"].strip() for d in train_data}
    val_texts = {d["text"].strip() for d in val_data}
    test_texts = {d["text"].strip() for d in test_data}

    assert len(train_texts & val_texts) == 0, "Train and Validation have overlapping text!"
    assert len(train_texts & test_texts) == 0, "Train and Test have overlapping text!"
    assert len(val_texts & test_texts) == 0, "Validation and Test have overlapping text!"


def test_duplicate_pairs_evaluation_dataset():
    """Verify the labeled pair evaluation benchmark for Phase 8."""
    dup_path = os.path.join(BASE_DIR, "data", "duplicate_pairs_eval.json")
    with open(dup_path, "r", encoding="utf-8") as f:
        pairs = json.load(f)

    assert len(pairs) >= 16
    positives = [p for p in pairs if p["is_duplicate"] is True]
    negatives = [p for p in pairs if p["is_duplicate"] is False]

    assert len(positives) >= 6
    assert len(negatives) >= 6

    for p in pairs:
        assert "pair_id" in p
        assert "text_a" in p and len(p["text_a"]) > 5
        assert "text_b" in p and len(p["text_b"]) > 5
        assert "is_duplicate" in p
        assert isinstance(p["is_duplicate"], bool)
        assert "relationship_type" in p


def test_dataset_documentation_consistency():
    """Verify docs/dataset.md contains the exact computed record count and integrity disclaimer."""
    doc_path = os.path.join(BASE_DIR, "docs", "dataset.md")
    with open(doc_path, "r", encoding="utf-8") as f:
        doc_text = f.read()

    assert "Demo/Sample Data" in doc_text
    assert "283" in doc_text  # Script-computed exact count
    assert "Zero Data Leakage Guarantee" in doc_text
    assert "water_supply" in doc_text
    assert "pipeline_leakage" in doc_text
