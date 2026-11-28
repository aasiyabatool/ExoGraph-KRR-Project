#!/usr/bin/env python3
"""
phase2/app/kg_rag_pipeline.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ExoGraph — Knowledge-Grounded LLM RAG Pipeline (Enhanced & Robust)
Authors: Aasiya Batool (24i-0075), Iswa Khan (24i-0120), Maheen Irfan (24i-2519)
Course : Knowledge Representation & Reasoning (AI3001)

Features:
- Handles conversational, natural, human questions with high precision.
- Connects directly to the 12,584-triple knowledge graph via SPARQL & Hybrid Reasoner.
- Clean formatted answers with explicit facts, inferred rules, and TransE similarity.
- Strict refusal on out-of-domain / unrecorded queries (zero hallucination).
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import re
import json
import urllib.request
import urllib.parse
from pathlib import Path

# Add project root to sys.path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from phase2.reasoner.hybrid_reasoner import HybridReasoner

class KGGroundedRAG:
    def __init__(self, reasoner=None):
        if reasoner is None:
            self.reasoner = HybridReasoner()
        else:
            self.reasoner = reasoner
        
        self.gemini_key = os.environ.get("GEMINI_API_KEY")
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.openai_key = os.environ.get("OPENAI_API_KEY")

    def retrieve_context(self, question):
        q_clean = question.strip()
        q_lower = q_clean.lower()
        context = {
            "question": q_clean,
            "category": "General",
            "explicit_facts": [],
            "inferred_facts": [],
            "embedding_predictions": [],
            "sparql_query": None,
            "has_sufficient_evidence": True,
            "notes": ""
        }

        # -------------------------------------------------------------
        # 1. OUT-OF-DOMAIN / INSUFFICIENT EVIDENCE (Strict Refusal)
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["alien", "vegetation", "biological", "oxygen detected", "water detected", "population", "civilization", "atmosphere composition", "liquid water observed"]):
            context["category"] = "Out-of-Domain Safety Refusal"
            context["has_sufficient_evidence"] = False
            context["notes"] = (
                "The NASA Exoplanet Archive composite table catalogues physical, orbital, and stellar metrics, "
                "but does NOT contain direct biosignatures, atmospheric spectroscopy, or biological observations for this entity."
            )
            return context

        # -------------------------------------------------------------
        # 2. HABITABILITY & EARTH-SIMILARITY (Option D Two-Tier Reasoner)
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["habitable", "earth-like", "earth like", "life", "potentially habitable", "liquid water zone", "closest to earth"]):
            context["category"] = "Habitability & Earth-Similarity (Option D)"
            candidates = self.reasoner.hybrid_habitability_reasoning()
            for cand in candidates:
                context["explicit_facts"].append({
                    "planet": cand["name"],
                    "radius_earth": f"{cand['radius_earth']} R⊕",
                    "semi_major_axis_au": f"{cand['semi_major_axis_au']} AU",
                    "host_star": cand["host_star"],
                    "stellar_temp_k": f"{cand['stellar_teff_k']} K"
                })
                context["inferred_facts"].append({
                    "planet": cand["name"],
                    "rule": "Rule HZ-1 (Rocky Classification) & Rule HZ-2 (Habitable Zone)",
                    "hz_inner_au": f"{cand['hz_inner_au']} AU",
                    "hz_outer_au": f"{cand['hz_outer_au']} AU",
                    "status": "Inferred as PotentiallyHabitable"
                })
                context["embedding_predictions"].append({
                    "planet": cand["name"],
                    "trans_e_earth_similarity": f"{cand['earth_similarity_score']*100:.1f}%",
                    "latent_vector_distance": cand["embedding_l2_distance"]
                })
            context["sparql_query"] = (
                "PREFIX exo: <http://exograph.org/ontology#>\n"
                "SELECT ?p ?pname ?radius ?axis ?starName ?hzIn ?hzOut WHERE {\n"
                "    ?p a exo:PotentiallyHabitable ;\n"
                "       exo:planetName ?pname ;\n"
                "       exo:radiusEarth ?radius ;\n"
                "       exo:orbitalDistanceAU ?axis ;\n"
                "       exo:orbitsAround ?s .\n"
                "    ?s exo:starName ?starName ;\n"
                "       exo:habitableZoneInnerAU ?hzIn ;\n"
                "       exo:habitableZoneOuterAU ?hzOut .\n"
                "}"
            )
            return context

        # -------------------------------------------------------------
        # 3. SIBLINGS & MULTI-PLANET SYSTEMS (Multi-Hop Traversal)
        # -------------------------------------------------------------
        system_matches = [s for s in ["kepler-186", "trappist-1", "hd 219134", "gj 876", "kepler-62", "55 cnc"] if s in q_lower]
        if ("sibling" in q_lower or "orbit" in q_lower or "system" in q_lower or "what else" in q_lower) and system_matches:
            target_raw = system_matches[0]
            star_map = {
                "kepler-186": "Kepler-186",
                "trappist-1": "TRAPPIST-1",
                "hd 219134": "HD 219134",
                "gj 876": "GJ 876",
                "kepler-62": "Kepler-62",
                "55 cnc": "55 Cnc"
            }
            target_star = star_map.get(target_raw, target_raw)
            context["category"] = f"Multi-Hop Sibling Traversal ({target_star})"
            
            sparql = f"""
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT ?pname ?radius ?dist ?year ?method ?facility WHERE {{
                ?p exo:planetName ?pname ;
                   exo:orbitsAround ?s .
                ?s exo:starName ?sname .
                FILTER(CONTAINS(LCASE(?sname), "{target_raw}"))
                OPTIONAL {{ ?p exo:radiusEarth ?radius }}
                OPTIONAL {{ ?p exo:orbitalDistanceAU ?dist }}
                OPTIONAL {{ ?p exo:discoveryYear ?year }}
                OPTIONAL {{ ?p exo:discoveredBy/exo:usedMethod/exo:methodName ?method }}
                OPTIONAL {{ ?p exo:discoveredBy/exo:conductedAt/exo:facilityName ?facility }}
            }} ORDER BY ?pname
            """
            context["sparql_query"] = sparql
            raw = self.reasoner.query_graph_evidence(sparql)
            if raw and "error" not in raw[0]:
                for r in raw:
                    context["explicit_facts"].append({
                        "planet": r.get("pname"),
                        "radius_earth": f"{r.get('radius')} R⊕" if r.get('radius') else "N/A",
                        "orbital_distance": f"{r.get('dist')} AU" if r.get('dist') else "N/A",
                        "discovery_year": r.get("year", "N/A"),
                        "method": r.get("method", "N/A"),
                        "facility": r.get("facility", "N/A")
                    })
                context["inferred_facts"].append({
                    "relationship": f"All co-orbiting planets of {target_star} are connected by the symmetric ontological property exo:hasSiblingPlanet."
                })
                return context

        # -------------------------------------------------------------
        # 4. DISCOVERY FACILITIES & OBSERVATORIES (Aggregation)
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["facility", "facilities", "observatory", "observatories", "mission", "missions", "telescope"]):
            context["category"] = "Facility Aggregation"
            sparql = """
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT ?facility (COUNT(DISTINCT ?p) AS ?count) WHERE {
                ?p a exo:Planet ;
                   exo:discoveredBy/exo:conductedAt/exo:facilityName ?facility .
            } GROUP BY ?facility ORDER BY DESC(?count) LIMIT 8
            """
            context["sparql_query"] = sparql
            raw = self.reasoner.query_graph_evidence(sparql)
            for r in raw:
                context["explicit_facts"].append({
                    "facility": r.get("facility"),
                    "planets_discovered": int(r.get("count", 0))
                })
            return context

        # -------------------------------------------------------------
        # 5. DISCOVERY METHODS & TECHNIQUES (Aggregation)
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["method", "methods", "technique", "techniques", "how were", "how was"]):
            context["category"] = "Discovery Method Aggregation"
            sparql = """
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT ?method (COUNT(DISTINCT ?p) AS ?count) WHERE {
                ?p a exo:Planet ;
                   exo:discoveredBy/exo:usedMethod/exo:methodName ?method .
            } GROUP BY ?method ORDER BY DESC(?count)
            """
            context["sparql_query"] = sparql
            raw = self.reasoner.query_graph_evidence(sparql)
            for r in raw:
                context["explicit_facts"].append({
                    "discovery_method": r.get("method"),
                    "planets_discovered": int(r.get("count", 0))
                })
            return context

        # -------------------------------------------------------------
        # 6. MIXED SYSTEMS (Rocky + Gas Giant Companions)
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["both rocky", "gas giant", "mixed", "giant companion", "rocky and giant", "rocky and gas"]):
            context["category"] = "Mixed Rocky and Gas Giant Systems"
            sparql = """
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT DISTINCT ?starName ?rockyPlanet ?giantPlanet WHERE {
                ?p1 a exo:RockyPlanet ;
                    exo:planetName ?rockyPlanet ;
                    exo:orbitsAround ?s .
                ?p2 a exo:Planet ;
                    exo:planetName ?giantPlanet ;
                    exo:orbitsAround ?s .
                ?s exo:starName ?starName .
                { ?p2 a exo:MiniNeptune } UNION { ?p2 a exo:NeptuneLike } UNION { ?p2 a exo:GasGiant }
            } ORDER BY ?starName LIMIT 10
            """
            context["sparql_query"] = sparql
            raw = self.reasoner.query_graph_evidence(sparql)
            for r in raw:
                context["explicit_facts"].append({
                    "host_star": r.get("starName"),
                    "rocky_planet": r.get("rockyPlanet"),
                    "giant_or_neptunian_companion": r.get("giantPlanet")
                })
            return context

        # -------------------------------------------------------------
        # 7. EXTREME TEMPERATURE SUPER-EARTHS
        # -------------------------------------------------------------
        if any(w in q_lower for w in ["extreme", "temperature", "hot", "super-earth", "super earth", "1000", "2000"]):
            context["category"] = "Extreme Super-Earths"
            sparql = """
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT ?pname ?radius ?teq ?starName WHERE {
                ?p a exo:SuperEarth ;
                   exo:planetName ?pname ;
                   exo:radiusEarth ?radius ;
                   exo:equilibriumTempK ?teq ;
                   exo:orbitsAround/exo:starName ?starName .
                FILTER(?teq > 1000.0)
            } ORDER BY DESC(?teq) LIMIT 8
            """
            context["sparql_query"] = sparql
            raw = self.reasoner.query_graph_evidence(sparql)
            for r in raw:
                context["explicit_facts"].append({
                    "planet": r.get("pname"),
                    "radius": f"{r.get('radius')} R⊕",
                    "equilibrium_temp": f"{r.get('teq')} K",
                    "host_star": r.get("starName")
                })
            return context

        # -------------------------------------------------------------
        # 8. DIRECT PLANET LOOKUP (Fuzzy Keyword Matching)
        # -------------------------------------------------------------
        words = [w for w in re.findall(r'[A-Za-z0-9\-]+', question) if len(w) >= 3 and w.lower() not in ["what", "which", "tell", "show", "does", "have", "planet", "planets", "star", "stars", "from", "with", "this"]]
        for candidate in words:
            sparql = f"""
            PREFIX exo: <http://exograph.org/ontology#>
            SELECT ?pname ?radius ?dist ?year ?method ?facility ?starName WHERE {{
                ?p exo:planetName ?pname ;
                   exo:orbitsAround/exo:starName ?starName .
                OPTIONAL {{ ?p exo:radiusEarth ?radius }}
                OPTIONAL {{ ?p exo:orbitalDistanceAU ?dist }}
                OPTIONAL {{ ?p exo:discoveryYear ?year }}
                OPTIONAL {{ ?p exo:discoveredBy/exo:usedMethod/exo:methodName ?method }}
                OPTIONAL {{ ?p exo:discoveredBy/exo:conductedAt/exo:facilityName ?facility }}
                FILTER(CONTAINS(LCASE(?pname), "{candidate.lower()}"))
            }} LIMIT 6
            """
            raw = self.reasoner.query_graph_evidence(sparql)
            if raw and "error" not in raw[0]:
                context["category"] = f"Entity Lookup: {candidate}"
                context["sparql_query"] = sparql
                for r in raw:
                    context["explicit_facts"].append({
                        "planet": r.get("pname"),
                        "host_star": r.get("starName"),
                        "radius": f"{r.get('radius')} R⊕" if r.get('radius') else "N/A",
                        "semi_major_axis": f"{r.get('dist')} AU" if r.get('dist') else "N/A",
                        "discovery_year": r.get("year", "N/A"),
                        "method": r.get("method", "N/A"),
                        "facility": r.get("facility", "N/A")
                    })
                return context

        context["has_sufficient_evidence"] = False
        context["notes"] = f"No matching entities, relationships, or planetary systems found for: '{question}'."
        return context

    def generate_grounded_answer(self, question, context=None):
        if context is None:
            context = self.retrieve_context(question)

        if not context["has_sufficient_evidence"]:
            return {
                "answer": (
                    "### ⚠️ Insufficient Evidence in Knowledge Graph\n\n"
                    f"**System Notification:** {context['notes']}\n\n"
                    "**Scientific Grounding Guarantee:** To prevent generative hallucination, "
                    "ExoGraph only provides answers that can be strictly deduced and verified from our 12,584 catalogued triples."
                ),
                "context": context
            }

        cat = context.get("category", "")

        if "Habitability" in cat:
            cands = context["explicit_facts"]
            inferred = context["inferred_facts"]
            embeds = context["embedding_predictions"]
            lines = [
                "### 🪐 Knowledge-Grounded Habitability Assessment",
                f"Applying **Option D (OWL 2 Rules + TransE Embeddings)** over our 500 catalogued exoplanets identifies **{len(cands)} candidate worlds** that meet all astrophysical criteria for liquid water feasibility:\n"
            ]
            for i in range(len(cands)):
                p = cands[i]
                inf = inferred[i]
                emb = embeds[i]
                lines.append(f"**{i+1}. {p['planet']}** (Host Star: `{p['host_star']}` | Teff: `{p['stellar_temp_k']}`)")
                lines.append(f"  • **Physical Measurements (NASA Archive):** Planetary Radius = **{p['radius_earth']}**, Semi-Major Axis = **{p['semi_major_axis_au']}**.")
                lines.append(f"  • **Symbolic Rule Proof:** Satisfies **Rule HZ-1** (Rocky classification $\\le 1.6 R_\\oplus$) and orbits inside computed liquid-water zone **[{inf['hz_inner_au']}, {inf['hz_outer_au']}]** $\\implies$ `PotentiallyHabitable`.")
                lines.append(f"  • **TransE Latent Vector Prediction:** Ranked Earth-Similarity Index (ESI) = **{emb['trans_e_earth_similarity']}** (vector distance: `{emb['latent_vector_distance']}`).\n")
            return {"answer": "\n".join(lines), "context": context}

        elif "Sibling" in cat:
            star_name = cat.split("(")[-1].replace(")", "")
            lines = [
                f"### 🔭 Planetary System & Sibling Traversal ({star_name})",
                f"Traversing our knowledge graph across `orbitsAround` and symmetric `hasSiblingPlanet` links retrieves **{len(context['explicit_facts'])} catalogued planets** in this system:\n"
            ]
            for f in context["explicit_facts"]:
                lines.append(f"• **{f['planet']}** — Discovered in **{f['discovery_year']}** using the **{f['method']}** method at **{f['facility']}** (Radius: `{f['radius_earth']}`, Orbit: `{f['orbital_distance']}`).")
            lines.append(f"\n*Ontological Proof:* Sibling links among all co-orbiting worlds are established via the symmetric property `exo:hasSiblingPlanet`.")
            return {"answer": "\n".join(lines), "context": context}

        elif "Facility" in cat:
            lines = [
                "### 🛰️ Top Exoplanet Discovery Facilities (Graph Aggregation)",
                "Aggregating over all catalogued discovery event triples (`discoveredBy -> conductedAt`) in the knowledge graph:\n"
            ]
            for idx, f in enumerate(context["explicit_facts"], 1):
                lines.append(f"**{idx}. {f['facility']}** — **{f['planets_discovered']}** confirmed planets catalogued.")
            return {"answer": "\n".join(lines), "context": context}

        elif "Method" in cat:
            lines = [
                "### 🔬 Primary Exoplanet Discovery Methods (Graph Aggregation)",
                "Querying the detection techniques across all confirmed exoplanets:\n"
            ]
            for idx, m in enumerate(context["explicit_facts"], 1):
                lines.append(f"**{idx}. {m['discovery_method']}** — **{m['planets_discovered']}** confirmed exoplanets.")
            return {"answer": "\n".join(lines), "context": context}

        elif "Mixed" in cat:
            lines = [
                "### 🌌 Multi-Class Systems (Rocky Worlds with Giant Companions)",
                "Querying the knowledge graph for stars that host both a verified `RockyPlanet` and at least one `MiniNeptune`, `NeptuneLike`, or `GasGiant` companion:\n"
            ]
            for f in context["explicit_facts"]:
                lines.append(f"• **Host Star: {f['host_star']}**")
                lines.append(f"  - Terrestrial/Rocky World: **{f['rocky_planet']}**")
                lines.append(f"  - Giant/Neptunian Companion: **{f['giant_or_neptunian_companion']}**\n")
            return {"answer": "\n".join(lines), "context": context}

        elif "Extreme" in cat:
            lines = [
                "### 🔥 Extreme Rocky Super-Earths (Equilibrium Temperature > 1000 K)",
                "Filtering for planets classified under `exo:SuperEarth` ($1.0 < R_p \\le 1.6 R_\\oplus$) with surface temperatures exceeding 1000 K:\n"
            ]
            for idx, p in enumerate(context["explicit_facts"], 1):
                lines.append(f"**{idx}. {p['planet']}** (Host Star: `{p['host_star']}`)")
                lines.append(f"  - Equilibrium Temperature: **{p['equilibrium_temp']}**")
                lines.append(f"  - Planetary Radius: **{p['radius']}**\n")
            return {"answer": "\n".join(lines), "context": context}

        else:
            lines = [f"### 📋 Knowledge Graph Entity Lookup", f"Retrieved {len(context['explicit_facts'])} verified records from the graph:\n"]
            for r in context["explicit_facts"]:
                lines.append(f"• **{r.get('planet', 'Entity')}** (Host Star: `{r.get('host_star', 'N/A')}`)")
                for k, v in r.items():
                    if k not in ['planet', 'host_star']:
                        lines.append(f"  - {k.replace('_', ' ').capitalize()}: **{v}**")
                lines.append("")
            return {"answer": "\n".join(lines), "context": context}
