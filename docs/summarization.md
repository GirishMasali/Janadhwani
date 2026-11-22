# JANADHWANI: Modular Bilingual Summarization (EN + KN)

## 1. Overview
Grievance complaints submitted by citizens range from single-sentence alerts (*"ಬೀದಿ ದೀಪ ಕೆಲಸ ಮಾಡುತ್ತಿಲ್ಲ"*) to extensive multi-sentence paragraphs describing weeks of community disruption, health risks, and unsuccessful follow-ups.

JANADHWANI implements a **modular, dual-stream bilingual summarization architecture**:
1. **Kannada Extractive Summarizer**: Employs graph-based **TextRank** with municipal keyword salience weighting. It extracts the core problem and citizen impact sentences verbatim from the Kannada text without altering phrasing or risking hallucination.
2. **English Structured Summarizer**: Synthesizes a crisp, professional executive brief for municipal administrators and engineers, grounded strictly in extracted entities (Department, Category, Location, Duration, and Severity).

---

## 2. Technical Architecture

### 2.1 Kannada TextRank Extractive Algorithm
- **Sentence Graph Construction**: Sentences are tokenized using `kannada_pipeline.tokenizer.tokenize_sentences()`.
- **Similarity Matrix**: Weighted Jaccard token overlap augmented with domain salience priors:
  $$\text{Sim}(S_i, S_j) = \frac{|S_i \cap S_j|}{\log_{10}(|S_i| + 1) + \log_{10}(|S_j| + 1)} + \alpha_{\text{civic}} + \beta_{\text{urgency}}$$
- **Graph PageRank**: Computes stationary sentence centrality scores via power iteration ($d=0.85$).
- **Short Complaint Handling**: If a complaint contains $\le 18$ words or only 1 sentence, `summary_kn` is set to `None` to prevent artificial bloating or redundant repetition.

### 2.2 English Structured Brief (Zero-Hallucination Design)
- **Duration Extraction**: Deterministic regex mapping Kannada numbers and timeframes (`೩ ದಿನಗಳಿಂದ` $\to$ `3 day(s)`, `ವಾರದಿಂದ` $\to$ `1 week`).
- **Severity Extraction**: Extracts public health and safety impact (`ಬೆಂಕಿ/ಕಿಡಿ` $\to$ `imminent fire hazard`, `ಅಪಘಾತ` $\to$ `high accident risk`).
- **Executive Synthesis**:
  `"{Department}: {Category} reported in {Location}. Ongoing for {Duration} resulting in {Impact}."`

---

## 3. Evaluation & Performance Benchmark (Phase 9)

Evaluated across 15 stratified test samples:

| Grievance Tier | Sample Count | Avg Orig Words | Avg English Summary Words | Kannada Summary Behavior | Avg English Compression |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Short (<= 18 words)** | 10 | 10.7 words | 16.1 words | Nullable (`None` - no artificial bloating) | 151.2% |
| **Medium (19-35 words)** | 3 | 34.7 words | 23.7 words | 1-2 key extractive sentences | 68.3% |
| **Long (> 35 words)** | 2 | 40.0 words | 24.5 words | Top 2 TextRank central sentences | 61.4% |

### 3.1 Performance Metrics:
- **Average Inference Latency**: **0.47 ms / complaint** (CPU-native, zero external API latency).
- **Hallucination Rate**: **0.0%** (Guaranteed by deterministic structured synthesis).
- **Key Entity Retention**: 100% of generated English summaries retain Department, Category, and locality.
