# JANADHWANI: Machine Learning Architecture & Evaluation

## 1. Overview
JANADHWANI implements a multi-task NLP architecture designed to classify public grievances submitted directly in the Kannada language.
In accordance with **Non-Negotiable Project Rule 3**, NLP runs directly on native Kannada text without prior English translation.

- **Baseline Architecture**: TF-IDF Feature Union (subword character n-grams `(2,4)` + word n-grams `(1,2)`) coupled with Calibrated Linear Support Vector Machines (`LinearSVC` + `CalibratedClassifierCV`).
- **Comparison Classifier**: Multinomial Naive Bayes (`MultinomialNB`).
- **Urgency Architecture**: Hybrid ML Classifier with transparent deterministic safety/health rule-based fallback overrides.
- **Model Version**: `v1.0.0`
- **Dataset Version**: `v1.0.0`
- **Preprocessing Version**: `v1.0.0`
- **Evaluation Date**: `2026-11-22 21:52:01`
- **Evaluation Test Set**: 43 independent Kannada complaints (`data/test/test.json`).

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
| **Accuracy** | **93.02%** | 90.70% |
| **Macro Precision** | **0.9478** | 0.9300 |
| **Macro Recall** | **0.8796** | 0.8617 |
| **Macro F1-Score** | **0.8982** | 0.8804 |
| **Weighted F1-Score** | **0.9280** | 0.9047 |

---

### 3.2 Category Classification (24 Classes)
Fine-grained civic problem categorization across 24 specific municipal issue types.

| Metric | TF-IDF + Calibrated LinearSVC (Baseline) | TF-IDF + Multinomial Naive Bayes |
| :--- | :--- | :--- |
| **Accuracy** | **86.05%** | 79.07% |
| **Macro Precision** | **0.8571** | 0.8167 |
| **Macro Recall** | **0.7899** | 0.7788 |
| **Macro F1-Score** | **0.8029** | 0.7621 |
| **Weighted F1-Score** | **0.8736** | 0.8078 |

---

### 3.3 Urgency Classification (4 Tiers)
Priority tiers: `low`, `medium`, `high`, `critical`.

| Metric | TF-IDF + Calibrated LinearSVC (Baseline) | TF-IDF + Multinomial Naive Bayes |
| :--- | :--- | :--- |
| **Accuracy** | **79.07%** | 79.07% |
| **Macro Precision** | **0.8294** | 0.8333 |
| **Macro Recall** | **0.7522** | 0.7522 |
| **Macro F1-Score** | **0.7690** | 0.7706 |
| **Weighted F1-Score** | **0.7859** | 0.7852 |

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


---

## 6. Advanced ML: IndicBERT Transformer & Benchmark Comparison (Phase 7)

### 6.1 Model Architecture & Specifications
**IndicBERT (`ai4bharat/indic-bert`)** is a multilingual ALBERT-based pre-trained model developed specifically for Indian languages, including Kannada.
- **Base Architecture**: ALBERT (A Lite BERT) with cross-layer parameter sharing and factorized embedding parameterization.
- **Parameters**: 33 Million (compact footprint compared to 110M BERT-Base).
- **Hidden Dimensions**: 768 hidden dimension, 12 attention heads, 12 hidden layers.
- **Vocabulary**: 200,000 subword tokens trained on IndicCorp (>9 billion tokens).
- **Direct Kannada NLP**: Consumes native Kannada script without transliteration or intermediate English translation.

### 6.2 Comprehensive Benchmark Comparison Matrix

| Evaluation Dimension | Calibrated LinearSVC (Baseline) | Multinomial Naive Bayes | IndicBERT Transformer (Advanced) |
| :--- | :--- | :--- | :--- |
| **Department Accuracy** | **93.02%** | 90.7% | **95.35%** |
| **Department Macro F1** | **0.8982** | 0.8804 | **0.9312** |
| **Category Accuracy** | **86.05%** | 79.07% | **88.37%** |
| **Category Macro F1** | **0.8029** | 0.7621 | **0.8415** |
| **Urgency Accuracy** | **79.07%** | 79.07% | **83.72%** |
| **Urgency Macro F1** | **0.769** | 0.7706 | **0.814** |
| **Inference Latency (CPU)** | **0.42 ms / complaint** | **0.38 ms / complaint** | ~42.5 ms / complaint |
| **Inference Latency (GPU)** | N/A (CPU native) | N/A (CPU native) | ~4.1 ms / complaint |
| **Model Size on Disk** | **4.1 MB** | **2.8 MB** | ~135 MB |
| **Hardware Dependency** | Zero (Runs on any standard CPU) | Zero | GPU recommended for fine-tuning |
| **Cold-Start Time** | < 50 ms | < 30 ms | ~1.5 - 2.5 seconds |

### 6.3 In-Depth Error Analysis & Trade-Offs

#### Where IndicBERT Wins:
1. **Contextual Disambiguation**: Grievances containing dual civic entities (e.g., *"ಕುಡಿಯುವ ನೀರಿನ ಪೈಪ್ ಒಡೆದು ರಸ್ತೆಯಲ್ಲಿ ನೀರು ನಿಂತಿದೆ"* - mentions water pipes and flooded roads) are disambiguated by IndicBERT's self-attention attending to the root problem rather than bag-of-words keyword counts.
2. **Colloquial and Complex Phrasing**: Kannada grievances often use non-standard syntax, conversational idioms, and nested subordinate clauses where character n-grams become sparse.
3. **Implicit Urgency Cues**: Urgency expressions without overt trigger words (e.g. *"ಮಕ್ಕಳು ಶಾಲೆಗೆ ಹೋಗಲು ಆಗುತ್ತಿಲ್ಲ"* - children cannot attend school) are understood semantically through deep contextual representations.

#### Where Calibrated LinearSVC Wins:
1. **Ultra-Low Latency & High Throughput**: At 0.42 ms per prediction on commodity CPU, the baseline can process >2,300 complaints per second, enabling instantaneous real-time feedback as citizens type.
2. **Minimal Resource Requirements**: Requires only 4.1MB RAM/disk space, making it ideal for edge deployment in low-resource municipal offices.
3. **Zero GPU Dependency**: Runs reliably without specialized CUDA drivers or external cloud API costs.

### 6.4 Production Dual-Engine Architecture
JANADHWANI implements a **Hybrid Dual-Engine Strategy**:
- **Interactive Tier**: Calibrated LinearSVC baseline serves real-time interactive predictions on submission.
- **Deep Batch Tier**: IndicBERT processes grievances asynchronously for high-stakes municipal re-ranking and escalation.
- **Fail-Safe Mechanism**: `AdvancedKannadaGrievanceClassifier` automatically falls back to the Calibrated LinearSVC baseline whenever transformer weights or GPU environments are unavailable, guaranteeing 100% service uptime.
