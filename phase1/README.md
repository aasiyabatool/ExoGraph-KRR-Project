# ExoGraph — Phase 1 Standalone Package
## Knowledge Representation & Reasoning Project
**Course:** Knowledge Representation & Reasoning (AI3001)  
**Authors:** Aasiya Batool (24i-0075), Iswa Khan (24i-0120), Maheen Irfan (24i-2519)  
**Submission Date:** 15 November 2026

---

## 1. Overview: Can this folder run completely independently?
**YES.** The `phase1` folder is 100% self-contained. All Python scripts use dynamic relative paths anchored to `Path(__file__).parent.parent`. You can move, copy, or extract `phase1` onto any USB drive or computer, and it will execute without depending on any outside files.

---

## 2. Directory Layout

```
phase1/
├── ontology/
│   ├── exograph.ttl                  <-- OWL 2 DL Ontology in Turtle
│   └── exograph.owl                  <-- OWL 2 Ontology in RDF/XML
│
├── data/
│   ├── pscomppars_raw.csv            <-- Original NASA Archive composite parameters
│   ├── seed_triples.ttl              <-- 10-planet offline test seed graph
│   ├── exoplanet_kg.ttl              <-- Asserted Knowledge Graph (12,297 triples)
│   ├── exoplanet_kg_inferred.ttl     <-- Inferred Knowledge Graph (12,584 triples)
│   └── exoplanet_kg.nt               <-- N-Triples export
│
├── sparql/
│   └── queries.rq                    <-- 8 Evaluated SPARQL queries (GraphDB clean)
│
├── scripts/
│   ├── fetch_and_build_kg.py         <-- Pipeline: NASA TAP sync -> Clean -> RDF Triples
│   ├── apply_rules.py                <-- Forward-chaining rule inference engine
│   ├── run_8_queries.py              <-- SPARQL query execution runner
│   ├── verify_phase1.py              <-- Automated 10-point test suite
│   └── generate_pdf_report.py        <-- Generates Phase1_Report.pdf
│
├── docs/
│   ├── Phase1_Report.pdf             <-- Official compiled submission report
│   ├── proposal.md                   <-- Full proposal with CQs & mapping table
│   └── DEMO_CHEATSHEET.txt           <-- Review demonstration cheat sheet
│
└── README.md                         <-- This instructions file
```

---

## 3. Step-by-Step Instructions to Run Independently

### Step 0: Prerequisites (Only Python Needed)
On any computer with Python 3.9+:
```bash
pip install rdflib pandas requests reportlab
```

### Step 1: Open Terminal in the `phase1` Folder
Open PowerShell, CMD, or Terminal and navigate directly into `phase1`:
```bash
cd path/to/phase1
```

### Step 2: Run the Automated Verification Suite (10 Checks)
```bash
python scripts/verify_phase1.py --verbose
```
*Expected Output:*
```text
[verify] Loading graphs …
  Ontology   :    205 triples
  KG         : 12,297 triples
  Inferred KG: 12,584 triples

[verify] Running checks …
  ✅ PASS  Ontology parses (Turtle valid)
  ✅ PASS  KG has ≥ 1 000 triples (12,297 triples)
  ✅ PASS  Planet instances present (500 planets)
  ✅ PASS  Star instances present (417 stars)
  ✅ PASS  HZ bounds stored on stars (417 stars)
  ✅ PASS  SuperEarth ⊑ RockyPlanet (ontology axiom)
  ✅ PASS  Q1 Multi-hop: sibling planets with method/facility
  ✅ PASS  Q2 Inference: PotentiallyHabitable inferred
  ✅ PASS  Q3 Aggregation: methods by planet count
  ✅ PASS  hasSiblingPlanet is symmetric (0 asymmetric pairs)

Result: 10/10 checks passed — 🎉 Phase 1 verification PASSED
```

### Step 3: Run All 8 SPARQL Queries
```bash
python scripts/run_8_queries.py
```
This executes all 8 evaluated queries directly against `data/exoplanet_kg_inferred.ttl` and prints tabular results for:
1. Multi-hop sibling planets and discovery context
2. Inferred habitable zone candidate worlds (`GJ 1002 b`, `TOI-700 d`, `TRAPPIST-1 e`)
3. Discovery method distributions
4. Top 10 discovery facilities
5. Multi-planet planetary systems
6. Mixed systems with rocky and gas giant companions
7. Explicit habitable zone numeric boundaries
8. Extreme Super-Earths (> 1000 K)

### Step 4 (Optional): Rebuild the KG from Scratch
If you ever want to re-download live data from the NASA Exoplanet Archive and re-infer the rules:
```bash
# 1. Fetch live NASA data & build asserted graph
python scripts/fetch_and_build_kg.py --top 500

# 2. Run inference engine to deduce new facts
python scripts/apply_rules.py --verbose

# 3. Re-verify
python scripts/verify_phase1.py
```

### Step 5 (Optional): Re-generate the PDF Report
```bash
python scripts/generate_pdf_report.py
```
Outputs: `docs/Phase1_Report.pdf`.

---

## 4. Loading into Protégé and GraphDB Standalone

* **Protégé:** Open `ontology/exograph.ttl` or `ontology/exograph.owl`.
* **GraphDB:** Create a repository named `ExoGraph` and import `data/exoplanet_kg_inferred.ttl`. Paste queries from `sparql/queries.rq` directly into the SPARQL tab.
