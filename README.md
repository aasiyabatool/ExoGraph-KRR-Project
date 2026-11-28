# ExoGraph: A Knowledge-Grounded Intelligent System for Exoplanet Habitability Reasoning
[![Course](https://img.shields.io/badge/Course-KRR%20(AI3001)-blue)](https://www.nu.edu.pk/)
[![Python](https://img.shields.io/badge/Python-3.9%2B-green)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-lightgrey)](LICENSE)

ExoGraph is a knowledge-grounded intelligent system that couples an astrophysical Knowledge Graph derived from the **NASA Exoplanet Archive** with a two-tier hybrid reasoning engine (**OWL 2 / SWRL Symbolic Rules + TransE Embeddings in $\mathbb{R}^{50}$**) and an interactive Question-Answering application.

---

## Team Members & Contributions

| Member Name | Roll Number | GitHub Username | Core Responsibilities |
| :--- | :--- | :--- | :--- |
| **Aasiya Batool** (Lead) | **24i-0075** | `AasiyaBatool` | Ontology Engineering (`exograph.ttl`), OWL 2 DL Modeling, TransE Vector Space Training (`train_transe.py`), Option D Hybrid Architecture |
| **Iswa Khan** | **24i-0120** | `IswaKhan` | Data Engineering, NASA TAP Sync Pipeline (`fetch_and_build_kg.py`), Streamlit Web Interface (`streamlit_app.py`), Multi-Tab Provenance Explorer |
| **Maheen Irfan** | **24i-2519** | `MaheenIrfan` | SPARQL Query Engineering (`queries.rq`), Semantic Inference Engine (`apply_rules.py`), KG-Grounded RAG Pipeline (`kg_rag_pipeline.py`), 10-CQ Benchmark (`evaluate_10_cqs.py`) |

---

## Repository Structure

```
ExoGraph-KRR-Project/
├── phase1/                                  <-- Iteration 1 Artifacts
│   ├── ontology/
│   │   ├── exograph.ttl                     <-- Formal OWL 2 DL Ontology in Turtle
│   │   └── exograph.owl                     <-- Ontology in RDF/XML format
│   ├── data/
│   │   ├── pscomppars_raw.csv               <-- Raw NASA Exoplanet Archive composite table
│   │   ├── exoplanet_kg.ttl                 <-- Asserted Knowledge Graph (12,297 triples)
│   │   ├── exoplanet_kg_inferred.ttl        <-- Inferred Knowledge Graph (12,584 triples)
│   │   └── seed_triples.ttl                 <-- 10-planet offline test seed graph
│   ├── sparql/
│   │   └── queries.rq                       <-- 8 Evaluated SPARQL queries (GraphDB clean)
│   ├── scripts/
│   │   ├── fetch_and_build_kg.py            <-- Automated NASA TAP sync & ETL pipeline
│   │   ├── apply_rules.py                   <-- Forward-chaining rule engine
│   │   ├── run_8_queries.py                 <-- SPARQL execution runner
│   │   └── verify_phase1.py                 <-- Automated 10-check test suite (100% pass)
│   └── docs/
│       ├── Phase1_Report.pdf                <-- Submitted Iteration 1 formal report
│       └── proposal.md                      <-- Project proposal with CQ-to-KG mapping
│
├── phase2/                                  <-- Iteration 2 Artifacts (M4 & M5)
│   ├── embeddings/
│   │   ├── train_transe.py                  <-- Pure-NumPy TransE embedding training script
│   │   ├── transe_model.pkl                 <-- Trained TransE model weights & entity mappings
│   │   └── similarity_benchmark.json        <-- TransE evaluation metrics & ESI scores
│   ├── reasoner/
│   │   └── hybrid_reasoner.py               <-- Option D Two-Tier Hybrid Reasoning Engine
│   ├── app/
│   │   ├── kg_rag_pipeline.py               <-- Knowledge-Grounded RAG orchestrator
│   │   └── streamlit_app.py                 <-- Interactive Streamlit Web Application
│   ├── evaluation/
│   │   ├── evaluate_10_cqs.py               <-- 10-CQ benchmark script (LLM vs. KG)
│   │   └── evaluation_results.json          <-- Comparative benchmark results (+80% gain)
│   └── report/
│       ├── Phase2_Report.tex                <-- Clean LaTeX source of the final report
│       ├── Phase2_Report.pdf                <-- Compiled formal submission PDF report
│       └── generate_phase2_pdf.py           <-- PDF generation script
│
├── .env.example                             <-- Template configuration for optional API keys
├── .gitignore                               <-- Standard Python & environment exclusions
├── requirements.txt                         <-- Clean Python dependency manifest
└── README.md                                <-- This primary documentation file
```

---

## Quickstart & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/AasiyaBatool/ExoGraph-KRR-Project.git
cd ExoGraph-KRR-Project
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch the Interactive Web Application
```bash
streamlit run phase2/app/streamlit_app.py
```
Open your browser at `http://localhost:8501` to test the application, view the hybrid reasoning proofs, and test queries with insufficient graph evidence.

---

## Verification & Execution Commands

### Run the Phase 1 Automated Test Suite (10 Checks)
```bash
python phase1/scripts/verify_phase1.py --verbose
```

### Execute the Option D Hybrid Reasoner
```bash
python phase2/reasoner/hybrid_reasoner.py
```
*Output:* Runs OWL 2 rules (HZ-1 & HZ-2) to filter candidate worlds, then invokes TransE embeddings to calculate Earth similarity (e.g., GJ 1002 b at **90.6% ESI**).

### Run the 10-CQ Comparative Evaluation Benchmark
```bash
python phase2/evaluation/evaluate_10_cqs.py
```
*Output:* Evaluates 10 Competency Questions, demonstrating an **80 percentage point accuracy improvement** of KG grounding over standalone LLMs.

---

## Demonstration Video

A 3–5 minute video demonstration walks through the ontology in Protégé, graph inspection in GraphDB, the TransE hybrid reasoner, and the live Streamlit application:  
🔗 **[Demonstration Video (YouTube)](https://youtu.be/G0_dDOEpP28)**

---

## License
Developed as part of the Knowledge Representation & Reasoning (AI3001) course at FAST-NUCES. Licensed under the MIT License.
