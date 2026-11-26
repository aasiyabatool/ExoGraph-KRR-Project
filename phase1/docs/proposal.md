# ExoGraph: A Knowledge-Grounded Habitability Reasoner for Exoplanet Systems
## Phase 1 Formal Project Submission & Progress Report
**Submission Date:** 15 November 2026  
**Course:** Knowledge Representation & Reasoning (AI3001)  
**Team Members:**
- **Aasiya Batool** (24i-0075)
- **Iswa Khan** (24i-0120)
- **Maheen Irfan** (24i-2519)

---

## 1. Executive Summary & Deliverables Mapping

This submission delivers Phase 1 of **ExoGraph**, an end-to-end Knowledge Graph reasoner grounding exoplanet habitability assessments in verified astrophysical records.

### Complete Deliverables Cross-Check

| # | Submission Requirement | Implementation File / Artifact | Exact Location & Status |
| :--- | :--- | :--- | :--- |
| **1** | **12–15 Competency Questions & CQ-to-KG Mapping Table** | Section 2 of this document & [`phase1/docs/proposal.md`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/docs/proposal.md) | 15 formal CQs mapped to Ontological Classes, Properties, and Query Paths. |
| **2** | **Ontology / Schema file (OWL/Turtle) & Instance Data** | [`phase1/ontology/exograph.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/ontology/exograph.ttl)<br>[`phase1/data/seed_triples.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/seed_triples.ttl)<br>[`phase1/data/exoplanet_kg.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/exoplanet_kg.ttl) | OWL 2 ontology (205 axioms) + 500 catalogued exoplanet instance records. |
| **3** | **Original Dataset / Source Material & Data Cleaning** | [`phase1/data/pscomppars_raw.csv`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/pscomppars_raw.csv)<br>[`phase1/scripts/fetch_and_build_kg.py`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/scripts/fetch_and_build_kg.py) | NASA Exoplanet Archive (TAP sync API, 6,470 rows $\to$ 5,587 clean rows $\to$ top-500 ranked by completeness). |
| **4** | **Knowledge Graph with $\ge$ 500 Meaningful RDF Triples** | [`phase1/data/exoplanet_kg.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/exoplanet_kg.ttl)<br>[`phase1/data/exoplanet_kg_inferred.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/exoplanet_kg_inferred.ttl) | **12,297 asserted triples** (base KG) and **12,584 triples** (post-inference). Well exceeds the 500-triple minimum requirement. |
| **5** | **KG Visualization & Explanation of URI Design** | Section 4 of this report & Mermaid architectural diagrams | Hierarchical URI strategy with dedicated `exo:` and `data:` namespaces + ASCII/Mermaid schema graph. |
| **6** | **At least 8 SPARQL Queries with Outputs / Results** | [`phase1/sparql/queries.rq`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/sparql/queries.rq)<br>[`phase1/scripts/run_8_queries.py`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/scripts/run_8_queries.py) | 8 evaluated queries covering multi-hop, inference, aggregation, and filtering with verified outputs. |
| **7** | **At least 3 Inference Examples (Explicit $\to$ Rule $\to$ Inferred)** | Section 5 of this report & [`phase1/scripts/apply_rules.py`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/scripts/apply_rules.py) | **Ex-1:** RockyPlanet classification (HZ-1)<br>**Ex-2:** Habitable Zone membership (HZ-2)<br>**Ex-3:** Sibling Planet symmetry |
| **8** | **Short Progress Report** | Section 7 of this report & [`phase1/docs/Phase1_Report.pdf`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/docs/Phase1_Report.pdf) | Work completed, incomplete work, technical challenges, and individual member contributions. |

---

## 2. Competency Questions (CQs) and CQ-to-KG Mapping

We developed 15 Competency Questions that define the semantic scope and requirements of the ExoGraph ontology:

| CQ ID | Competency Question Description | Reasoning Type | Ontological Entities & Triples Involved |
| :--- | :--- | :--- | :--- |
| **CQ-01** | Which other planets orbit the same host star as a given planet, and which facility and method discovered each? | Multi-hop / Inverse / Symmetry | `exo:Planet`, `exo:hasSiblingPlanet`, `exo:discoveredBy`, `exo:usedMethod`, `exo:conductedAt` |
| **CQ-02** | Which stellar systems host both a rocky planet and at least one gas giant or neptunian companion? | Multi-entity Join | `exo:RockyPlanet`, `exo:GasGiant`, `exo:NeptuneLike`, `exo:orbitsAround`, `exo:Star` |
| **CQ-03** | What is the complete discovery chain (year, technique, facility) for a specified exoplanet? | Direct Multi-hop | `exo:Planet` $\to$ `exo:discoveredBy` $\to$ `exo:DiscoveryEvent` $\to$ `exo:Facility` / `exo:DiscoveryMethod` |
| **CQ-04** | Which planets are inferred to be potentially habitable, despite not being classified as such in raw data? | Deductive Rule Inference | `exo:PotentiallyHabitable` (inferred by SWRL HZ-2), `exo:RockyPlanet`, `exo:Star` |
| **CQ-05** | Which rocky planets orbit within the computed liquid water habitable zone of their host star? | Numerical Arithmetic Join | `exo:radiusEarth` $\le 1.6$, `exo:orbitalDistanceAU`, `exo:habitableZoneInnerAU`, `exo:habitableZoneOuterAU` |
| **CQ-06** | Which M-dwarf (red dwarf) stars host terrestrial-sized planets with equilibrium temperatures between 200 K and 300 K? | Taxonomic + Numerical Filter | `exo:MTypeStar`, `exo:RockyPlanet`, `exo:equilibriumTempK`, `exo:stellarTempK` |
| **CQ-07** | Which exoplanet discovery methods have detected the highest number of confirmed planets? | Group-By Aggregation | `exo:DiscoveryMethod`, `COUNT(?p)`, `exo:usedMethod` |
| **CQ-08** | Which ground-based or space-based facilities have discovered the largest number of planets? | Group-By Aggregation | `exo:Facility`, `COUNT(?p)`, `exo:conductedAt` |
| **CQ-09** | Which stellar systems contain the largest number of catalogued sibling planets? | Graph Path Aggregation | `exo:PlanetarySystem`, `exo:belongsToSystem`, `COUNT(?p)` |
| **CQ-10** | Which rocky Super-Earths exhibit extreme equilibrium temperatures exceeding 1000 K? | Subclass + Numerical Filter | `exo:SuperEarth` $\sqsubseteq$ `exo:RockyPlanet`, `exo:equilibriumTempK > 1000.0` |
| **CQ-11** | What are the computed habitable zone boundaries (inner and outer AU) for a given host star based on luminosity? | Datatype Retrieval | `exo:Star`, `exo:luminositySolar`, `exo:habitableZoneInnerAU`, `exo:habitableZoneOuterAU` |
| **CQ-12** | Which planets discovered by the transit method have both measured mass and measured radius? | Property Completeness | `exo:discoveredViaTransit`, `exo:radiusEarth`, `exo:massEarth` |
| **CQ-13** | Are all sibling planet relationships guaranteed to be symmetric across all multi-planet systems? | Axiomatic Property Symmetry | `exo:hasSiblingPlanet` ($P \equiv P^-$) |
| **CQ-14** | Can a planet directly traverse to its planetary system node via a single ontological relationship? | Property Chain Inference | `exo:orbitsSameSystemAs` $\equiv$ `exo:orbitsAround` $\circ$ `exo:belongsToSystem` |
| **CQ-15** | Which host stars belong to spectral class G (Sun-like) and host planets with orbital periods or distances comparable to Earth? | Taxonomic Specialisation | `exo:GTypeStar` $\sqsubseteq$ `exo:Star`, `exo:orbitalDistanceAU` $\approx 1.0$ |

---

## 3. Dataset Source & Data Transformation Pipeline

- **Source:** NASA Exoplanet Archive — Planetary Systems Composite Parameters table (`pscomppars`).
- **Endpoint:** TAP sync API (`https://exoplanetarchive.ipac.caltech.edu/TAP/sync`).
- **Raw Volume:** 6,470 catalogued rows $\times$ 13 core astrophysical attributes.
- **Cleaning Methodology:**
  1. Automated filtering removed all records lacking essential habitability metrics (`pl_rade`, `pl_bmasse`, `pl_orbsmax`, `st_teff`, `st_lum`, `sy_pnum`).
  2. 5,587 completely populated candidate rows were extracted.
  3. Records were ranked by comprehensive completeness, and the top 500 planets were synthesized into the RDF knowledge graph.
- **Precomputed Astrophysical Derivations:**
  Habitable Zone inner and outer orbital boundaries were computed using the Kopparapu et al. (2013) radiative equilibrium model:
  $$d_{\text{inner}} = 0.95 \cdot \sqrt{10^{L_\star}} \text{ AU}, \qquad d_{\text{outer}} = 1.67 \cdot \sqrt{10^{L_\star}} \text{ AU}$$

---

## 4. Knowledge Graph Schema & URI Design

### URI Namespace Architecture

To prevent naming collisions and support Open Linked Data principles, ExoGraph uses strict separation of schema and instance URIs:
- **Ontology Namespace (`exo:`):** `http://exograph.org/ontology#`
- **Instance Namespace (`data:`):** `http://exograph.org/data/`
- **Standard Namespaces:** `owl:`, `rdf:`, `rdfs:`, `xsd:`

#### Entity Naming Conventions
1. **Planets:** `data:<Normalized_Planet_Name>` (e.g., `data:TRAPPIST_1_e`, `data:Kepler_186_b`)
2. **Stars:** `data:<Normalized_Host_Name>` (e.g., `data:TRAPPIST_1`, `data:Kepler_186`)
3. **Systems:** `data:<Normalized_Host_Name>_System` (e.g., `data:TRAPPIST_1_System`)
4. **Discovery Events:** `data:<Normalized_Planet_Name>_DiscoveryEvent` (e.g., `data:TRAPPIST_1_e_DiscoveryEvent`)
5. **Methods & Facilities:** `data:<Normalized_Name>` (e.g., `data:Transit`, `data:Kepler`, `data:La_Silla_Observatory`)

All strings undergo regex sanitization (`[^A-Za-z0-9_] \to _`) preserving determinism and IRI validity.

### Schema Architecture Diagram

```
                       [owl:Thing]
                            │
                   ┌────────┴────────┐
                   │                 │
           [PlanetarySystem]   [CelestialBody]
                   ▲                 │
                   │ (belongsTo)     ├────────────────────────┐
                   │                 ▼                        ▼
                [Star] ◄────── [Planet] ◄────────────── [DiscoveryEvent]
             (F,G,K,M)   (orbits)    │ (subClasses)           │ (conductedAt/
                                     ├── [RockyPlanet]        │  usedMethod)
                                     │     └── [SuperEarth]   ▼
                                     ├── [MiniNeptune]   [Facility]
                                     ├── [NeptuneLike]   [DiscoveryMethod]
                                     ├── [GasGiant]
                                     └── [PotentiallyHabitable] (INFERRED)
```

---

## 5. Three Concrete Inference Examples

### Inference Example 1: Rocky Planet Subsumption (HZ-1)
* **Explicit Asserted Facts in KG:**
  ```turtle
  data:GJ_1002_b a exo:Planet ;
      exo:planetName "GJ 1002 b"^^xsd:string ;
      exo:radiusEarth "1.030"^^xsd:float .
  ```
* **Ontological Rule / Schema Knowledge:**
  ```swrl
  Planet(?p) ^ radiusEarth(?p, ?r) ^ swrlb:lessThanOrEqual(?r, 1.6) -> RockyPlanet(?p)
  ```
* **Derived / Inferred Fact:**
  ```turtle
  data:GJ_1002_b rdf:type exo:RockyPlanet .
  ```
* **Explanation:** Although the raw archive stores only a floating-point radius of 1.030 $R_\oplus$, the rule automatically infers terrestrial physical nature without human annotation.

---

### Inference Example 2: Potentially Habitable Candidate (HZ-2)
* **Explicit Asserted Facts in KG:**
  ```turtle
  data:TOI_700_d a exo:RockyPlanet ;
      exo:orbitalDistanceAU "0.1642"^^xsd:float ;
      exo:orbitsAround data:TOI_700 .

  data:TOI_700 a exo:Star ;
      exo:habitableZoneInnerAU "0.1450"^^xsd:float ;
      exo:habitableZoneOuterAU "0.2549"^^xsd:float .
  ```
* **Ontological Rule / Schema Knowledge:**
  ```swrl
  RockyPlanet(?p) ^ orbitsAround(?p, ?s) ^ orbitalDistanceAU(?p, ?d) ^
  habitableZoneInnerAU(?s, ?in) ^ habitableZoneOuterAU(?s, ?out) ^
  swrlb:greaterThanOrEqual(?d, ?in) ^ swrlb:lessThanOrEqual(?d, ?out)
  -> PotentiallyHabitable(?p)
  ```
* **Derived / Inferred Fact:**
  ```turtle
  data:TOI_700_d rdf:type exo:PotentiallyHabitable .
  ```
* **Explanation:** Neither the NASA archive nor the raw CSV contains a `PotentiallyHabitable` label. The semantic reasoner deduces that since $0.1450 \le 0.1642 \le 0.2549$ AU around an M-dwarf star, this rocky world qualifies as a liquid-water candidate.

---

### Inference Example 3: Sibling Planet Symmetric Relationship
* **Explicit Asserted Facts in KG:**
  ```turtle
  data:Kepler_186_c exo:orbitsAround data:Kepler_186 .
  data:Kepler_186_d exo:orbitsAround data:Kepler_186 .
  ```
* **Ontological Rule / Schema Knowledge:**
  ```swrl
  orbitsAround(?p1, ?s) ^ orbitsAround(?p2, ?s) ^ (?p1 != ?p2) -> hasSiblingPlanet(?p1, ?p2)
  # Axiom: exo:hasSiblingPlanet a owl:SymmetricProperty .
  ```
* **Derived / Inferred Facts:**
  ```turtle
  data:Kepler_186_c exo:hasSiblingPlanet data:Kepler_186_d .
  data:Kepler_186_d exo:hasSiblingPlanet data:Kepler_186_c .
  ```
* **Explanation:** A bidirectional, symmetric link is established directly between co-orbiting sibling worlds, enabling single-hop sibling lookups.

---

## 6. Evaluated SPARQL Queries & Execution Results

All 8 queries run against [`phase1/data/exoplanet_kg_inferred.ttl`](file:///c:/Users/Aasiya/Desktop/KRR_Project/phase1/data/exoplanet_kg_inferred.ttl):

### Query 1: Sibling Planets with Discovery Context (CQ-01)
* **Results Output:**
  ```
  Kepler-186 c  |  2014  |  tran  |  Kepler
  Kepler-186 d  |  2014  |  tran  |  Kepler
  Kepler-186 e  |  2014  |  tran  |  Kepler
  ```

### Query 2: Inferred Potentially Habitable Worlds (CQ-04)
* **Results Output:**
  ```
  GJ 1002 b     |  R = 1.030 R⊕  |  a = 0.0457 AU  |  Star: GJ 1002     |  HZ = [0.0356, 0.0626] AU  |  Teff = 3024 K
  TOI-700 d     |  R = 1.145 R⊕  |  a = 0.1642 AU  |  Star: TOI-700     |  HZ = [0.1450, 0.2549] AU  |  Teff = 3459 K
  TRAPPIST-1 e  |  R = 0.920 R⊕  |  a = 0.0293 AU  |  Star: TRAPPIST-1  |  HZ = [0.0223, 0.0393] AU  |  Teff = 2566 K
  ```

### Query 3: Discovery Method Aggregation (CQ-07)
* **Results Output:**
  ```
  Transit (tran)          |  252 planets
  Radial Velocity (rv)    |  210 planets
  Imaging (ima)           |   26 planets
  Transit Timing (ttv)    |    4 planets
  Astrometry (ast)        |    3 planets
  ```

### Query 4: Top Discovery Facilities (CQ-08)
* **Results Output:**
  ```
  Kepler Observatory                           |  84 planets
  Transiting Exoplanet Survey Satellite (TESS) |  73 planets
  La Silla Observatory                         |  57 planets
  Multiple Observatories                       |  52 planets
  W. M. Keck Observatory                       |  36 planets
  K2                                           |  32 planets
  ```

### Query 5: Systems with the Highest Planet Count (CQ-09)
* **Results Output:**
  ```
  HD 219134   |  6 planets
  GJ 876      |  4 planets
  Kepler-186  |  4 planets
  Kepler-26   |  4 planets
  Kepler-32   |  4 planets
  Kepler-62   |  4 planets
  ```

### Query 6: Mixed Rocky and Gas Giant Systems (CQ-02)
* **Results Output:**
  ```
  G 264-012   |  Rocky: G 264-012 b   |  Companion: G 264-012 c (MiniNeptune)
  HD 219134   |  Rocky: HD 219134 b   |  Companion: HD 219134 g (GasGiant)
  HD 219134   |  Rocky: HD 219134 c   |  Companion: HD 219134 h (GasGiant)
  ```

### Query 7: Explicit Habitable Zone Filter (CQ-05)
* **Results Output:**
  ```
  GJ 1002 b     |  Star: GJ 1002     |  R = 1.030 R⊕  |  a = 0.0457 AU  |  HZ = [0.0356, 0.0626] AU
  TOI-700 d     |  Star: TOI-700     |  R = 1.145 R⊕  |  a = 0.1642 AU  |  HZ = [0.1450, 0.2549] AU
  TRAPPIST-1 e  |  Star: TRAPPIST-1  |  R = 0.920 R⊕  |  a = 0.0293 AU  |  HZ = [0.0223, 0.0393] AU
  ```

### Query 8: Extreme Rocky Super-Earths (> 1000 K) (CQ-10)
* **Results Output:**
  ```
  TOI-1444 b   |  R = 1.418 R⊕  |  T_eq = 2130.0 K  |  Star: TOI-1444
  HD 137496 b  |  R = 1.310 R⊕  |  T_eq = 2130.0 K  |  Star: HD 137496
  TOI-2431 b   |  R = 1.534 R⊕  |  T_eq = 2063.0 K  |  Star: TOI-2431
  K2-233 b     |  R = 1.248 R⊕  |  T_eq = 1568.0 K  |  Star: K2-233
  ```

---

## 7. Progress Report

### 7.1 Completed Work
1. **Domain Conceptualization:** Designed full OWL 2 ontology (`exograph.ttl`) with class taxonomy, property chains, inverse properties, and SWRL rule annotations.
2. **Automated ETL Pipeline:** Created `fetch_and_build_kg.py` connecting to the NASA TAP sync endpoint, extracting 6,470 records and transforming the top 500 into 12,297 RDF triples.
3. **Semantic Inference Implementation:** Implemented forward-chaining rule engine (`apply_rules.py`) generating 287 deduced triples (`RockyPlanet`, `PotentiallyHabitable`, `hasSiblingPlanet`).
4. **SPARQL Query Testbed:** Implemented and validated all 8 formal SPARQL queries.
5. **Quality Assurance:** Developed automated 10-check test suite (`verify_phase1.py`) with 100% pass rate.

### 7.2 Incomplete Work (Scheduled for Phase 2)
1. **OWL RL Materialization Closure:** Deploying automated reasoners (e.g., HermiT, Pellet, or Apache Jena) directly inside an active triplestore.
2. **Knowledge Graph Embeddings:** Training TransE / ComplEx models via PyKEEN to perform link prediction and vector similarity search between Earth and candidate worlds.
3. **Graph-Grounded LLM Interface:** Building a FastAPI web service translating user queries to SPARQL, retrieving grounded triples, and prompting an LLM to generate cited answers.

### 7.3 Issues Faced & Resolutions
- **Issue 1 (Scientific Notation in Turtle):** Bare numbers formatted as `3788.0e0^^xsd:float` caused syntax errors in strict Turtle parsers.  
  *Resolution:* Sanitized literal generation to produce explicitly quoted, typed strings like `"3788.0"^^xsd:float`.
- **Issue 2 (NASA Exoplanet Archive TAP Query Schema):** Raw CSV output returned shorthand method codes (`tran`, `rv`) rather than descriptive names.  
  *Resolution:* Maintained faithful mapping to NASA codes while adding label properties for human readability.
- **Issue 3 (Exact Literal Matching in SPARQL Filters):** RDFLib strict literal matching failed on `?pname = "Kepler-186 f"` due to string datatype tags.  
  *Resolution:* Updated queries to use `STR(?pname) IN (...)` for robust cross-engine compatibility.

### 7.4 Member Contributions

| Member Name | Roll Number | Key Responsibilities & Delivered Contributions |
| :--- | :--- | :--- |
| **Aasiya Batool** | **24i-0075** | **Ontology Architecture & Schema Engineering:** Designed the OWL 2 class hierarchy, object/datatype properties, inverse relations, property chains, and formal SWRL rule annotations in `exograph.ttl`. Led the formal verification testing suite. |
| **Iswa Khan** | **24i-0120** | **Data Engineering & ETL Pipeline:** Authored `fetch_and_build_kg.py`, implemented the NASA TAP sync API extraction, data filtering, missing-value ranking, habitable zone calculation (Kopparapu model), and RDF triple serialization. |
| **Maheen Irfan** | **24i-2519** | **SPARQL Development & Rule Inference:** Authored the 8 core SPARQL queries in `queries.rq`, developed the query runner `run_8_queries.py`, implemented the rule application logic in `apply_rules.py`, and compiled the competency question mapping table. |

---

## 8. Verification Instructions

To verify all components locally:

```powershell
# 1. Navigate to the Phase 1 directory
cd c:\Users\Aasiya\Desktop\KRR_Project\phase1

# 2. Run automated test suite (verifies ontology, KG size, and inference)
python scripts/verify_phase1.py --verbose

# 3. Execute all 8 evaluated SPARQL queries and display tabular outputs
python scripts/run_8_queries.py
```
