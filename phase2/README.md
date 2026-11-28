# ExoGraph: A Knowledge-Grounded Intelligent System for Exoplanet Habitability Reasoning
## Phase 2 Final Submission Package (Modules M4 & M5)

**Course:** Knowledge Representation & Reasoning (AI3001)  
**Instructor:** Ms. Mehreen Javaid  
**Submission Deadline:** Sunday, 29 November 2026, 11:55 PM (PKT)  

**Team Members:**
- **Aasiya Batool** (24i-0075) — *Lead: Hybrid Reasoning & TransE Embeddings*
- **Iswa Khan** (24i-0120) — *Lead: Application Interface & Provenance Visualization*
- **Maheen Irfan** (24i-2519) — *Lead: KG-Grounded RAG & Comparative Benchmark*

---

## 1. Project Overview & Option D (Hybrid Reasoning)

ExoGraph addresses the fundamental issue of LLM hallucination in scientific domains by grounding question-answering in verified empirical astrophysics data from the **NASA Exoplanet Archive**. 

We implemented **Option D: Hybrid Rule + TransE Embedding Reasoning**:
1. **Tier 1 (Symbolic Deduction):** OWL 2 / SWRL rules (`HZ-1` and `HZ-2`) enforce hard physical laws: candidate worlds must be rocky ($R_p \le 1.6 R_\oplus$) and orbit strictly within stellar habitable zone boundaries derived from the Kopparapu (2013) climate model.
2. **Tier 2 (Inductive Embeddings):** TransE (Bordes et al., 2013) models relations as vector translations in $\mathbb{R}^{50}$ ($h + r \approx t$). Candidates surviving Tier 1 are ranked by continuous cosine proximity to the canonical Earth vector.
3. **KG-Grounded LLM Application:** A Streamlit interface that interprets natural language queries, retrieves verified graph context, and produces grounded answers with strict provenance separation (explicit facts vs. inferred rules vs. embedding predictions).

---

## 2. Directory Structure

```
phase2/
├── embeddings/
│   ├── train_transe.py              <-- Pure-NumPy TransE embedding training script
│   ├── transe_model.pkl             <-- Trained TransE model weights & entity mappings
│   └── similarity_benchmark.json    <-- MRR/Hits@10 metrics & Earth-similarity scores
│
├── reasoner/
│   └── hybrid_reasoner.py           <-- Option D Two-Tier Hybrid Reasoning Engine
│
├── app/
│   ├── kg_rag_pipeline.py           <-- KG retrieval & context synthesis pipeline
│   └── streamlit_app.py             <-- Interactive Streamlit Web Application
│
├── evaluation/
│   ├── evaluate_10_cqs.py           <-- 10-CQ comparative evaluation runner
│   └── evaluation_results.json      <-- Benchmark results (LLM-Only vs. KG-Grounded)
│
└── report/
    ├── Phase2_Report.tex            <-- Professional LaTeX source report
    ├── Phase2_Report.pdf            <-- Compiled formal submission PDF report
    └── generate_phase2_pdf.py       <-- Script to recompile PDF report
```

---

## 3. How to Run the Phase 2 Pipeline Locally

### Prerequisites
```bash
pip install rdflib numpy pandas streamlit reportlab
```

### 1. Run the Option D Hybrid Reasoner
```powershell
python phase2/reasoner/hybrid_reasoner.py
```
*Output:* Deduces verified habitable candidates (**GJ 1002 b**, **TRAPPIST-1 e**, **TOI-700 d**) and ranks them by TransE Earth-similarity.

### 2. Launch the Streamlit Web Application
```powershell
streamlit run phase2/app/streamlit_app.py
```
*Access:* Open your browser at `http://localhost:8501`. Test queries, view interactive provenance tabs, and test insufficient-evidence handling.

### 3. Run the 10-CQ Comparative Evaluation Benchmark
```powershell
python phase2/evaluation/evaluate_10_cqs.py
```
*Output:* Compares LLM-only vs. KG-grounded across 10 competency questions, verifying an **80% accuracy gain**.

---

## 4. Key Performance Highlights

- **TransE Link Prediction Evaluation:**
  - Mean Reciprocal Rank (MRR): **0.4244**
  - Hits@1: **28.0%** | Hits@3: **55.0%** | Hits@10: **71.3%**
- **10-CQ Comparative Evaluation:**
  - Condition A (LLM Only): **20% Correct (2/10)**, 0% evidence availability.
  - Condition B (KG-Grounded): **100% Correct (10/10)**, 100% evidence availability with complete provenance.
- **Explainability:** Explicit facts, inferred rules, and embedding predictions are clearly separated.

---

## 5. Demonstration Video
- **YouTube Link:** [https://youtu.be/G0_dDOEpP28](https://youtu.be/G0_dDOEpP28)
- **Duration:** 3–5 minutes covering GraphDB inspection, Option D execution, interactive Streamlit question answering, and hallucination prevention.
