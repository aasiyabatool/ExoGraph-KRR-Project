#!/usr/bin/env python3
"""
scripts/apply_rules.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ExoGraph — Phase 1  |  Rule Application & Inference Engine
Author : [Your Name] | Student ID: [Your ID]
Course : Knowledge Representation & Reasoning

Purpose
-------
Apply the two habitable-zone rules (defined in the ontology's SWRL annotations)
programmatically against the populated knowledge graph, producing an *inferred*
graph that includes:
  - RockyPlanet assertions for every planet with radius ≤ 1.6 R⊕
  - PotentiallyHabitable assertions for rocky planets inside the computed HZ
  - hasSiblingPlanet symmetric links between planets sharing a host star

The inferred graph is written to data/exoplanet_kg_inferred.ttl.
Running this script corresponds to the "forward-chaining" step that an OWL
reasoner (e.g. owlrl / HermiT) would perform in Phase 2.

Usage
-----
    python scripts/apply_rules.py
    python scripts/apply_rules.py --input data/exoplanet_kg.ttl --verbose
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import argparse
from pathlib import Path

from rdflib import Graph, Namespace, RDF, URIRef
from rdflib.namespace import OWL

EXO  = Namespace("http://exograph.org/ontology#")
DATA = Namespace("http://exograph.org/data/")

ROCKY_RADIUS_MAX = 1.6   # R⊕ — upper bound for a rocky planet


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Rule implementations
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def rule_hz1_rocky_classification(g: Graph, verbose: bool) -> int:
    """
    HZ-1 (Planet Type Classification)
    ----------------------------------
    For every planet whose radiusEarth ≤ 1.6, assert it is a RockyPlanet
    (if not already).  This mirrors the SWRL rule:
        Planet(?p) ∧ radiusEarth(?p, ?r) ∧ swrlb:lessThanOrEqual(?r, 1.6)
            → RockyPlanet(?p)
    Returns the count of new triples added.
    """
    new_triples = 0
    query = """
        PREFIX exo:  <http://exograph.org/ontology#>
        SELECT ?p ?r WHERE {
            ?p  a            exo:Planet .
            ?p  exo:radiusEarth  ?r .
            FILTER (?r <= 1.6)
            FILTER NOT EXISTS { ?p a exo:RockyPlanet }
        }
    """
    for row in g.query(query):
        g.add((row.p, RDF.type, EXO.RockyPlanet))
        new_triples += 1
        if verbose:
            name_q = list(g.objects(row.p, EXO.planetName))
            name = str(name_q[0]) if name_q else str(row.p)
            print(f"  [HZ-1] RockyPlanet ← {name}  (R={float(row.r):.3f} R⊕)")
    return new_triples


def rule_hz2_habitable_zone(g: Graph, verbose: bool) -> int:
    """
    HZ-2 (Habitable Zone Membership)
    ----------------------------------
    For every RockyPlanet whose orbital distance falls within [HZ_inner, HZ_outer]
    of its host star, assert PotentiallyHabitable.
    SWRL rule:
        RockyPlanet(?p) ∧ orbitsAround(?p,?s)
        ∧ orbitalDistanceAU(?p,?d)
        ∧ habitableZoneInnerAU(?s,?inner) ∧ habitableZoneOuterAU(?s,?outer)
        ∧ ?d >= ?inner ∧ ?d <= ?outer
            → PotentiallyHabitable(?p)
    Returns the count of new triples added.
    """
    new_triples = 0
    query = """
        PREFIX exo:  <http://exograph.org/ontology#>
        SELECT ?p ?pname ?d ?inner ?outer ?sname WHERE {
            ?p  a                      exo:RockyPlanet .
            ?p  exo:orbitsAround       ?s .
            ?p  exo:orbitalDistanceAU  ?d .
            ?s  exo:habitableZoneInnerAU  ?inner .
            ?s  exo:habitableZoneOuterAU  ?outer .
            OPTIONAL { ?p exo:planetName ?pname }
            OPTIONAL { ?s exo:starName   ?sname }
            FILTER (?d >= ?inner && ?d <= ?outer)
            FILTER NOT EXISTS { ?p a exo:PotentiallyHabitable }
        }
    """
    for row in g.query(query):
        g.add((row.p, RDF.type, EXO.PotentiallyHabitable))
        new_triples += 1
        if verbose:
            pname = str(row.pname) if row.pname else str(row.p)
            sname = str(row.sname) if row.sname else "?"
            print(f"  [HZ-2] PotentiallyHabitable ← {pname}  "
                  f"(a={float(row.d):.4f} AU, HZ=[{float(row.inner):.4f},{float(row.outer):.4f}], "
                  f"star={sname})")
    return new_triples


def rule_sibling_planets(g: Graph, verbose: bool) -> int:
    """
    Sibling Rule
    ------------
    Two distinct planets that orbit the same star are siblings.
    Uses the symmetric property :hasSiblingPlanet.
    Returns the count of new triple-pairs added.
    """
    new_triples = 0
    query = """
        PREFIX exo: <http://exograph.org/ontology#>
        SELECT DISTINCT ?p1 ?p2 WHERE {
            ?p1 exo:orbitsAround ?s .
            ?p2 exo:orbitsAround ?s .
            FILTER (?p1 != ?p2)
            FILTER NOT EXISTS { ?p1 exo:hasSiblingPlanet ?p2 }
        }
    """
    for row in g.query(query):
        g.add((row.p1, EXO.hasSiblingPlanet, row.p2))
        g.add((row.p2, EXO.hasSiblingPlanet, row.p1))
        new_triples += 2
    if verbose:
        print(f"  [SIB] Added {new_triples} sibling-planet triples")
    return new_triples


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main():
    parser = argparse.ArgumentParser(description="ExoGraph rule application (Phase 1)")
    parser.add_argument("--input",   default="data/exoplanet_kg.ttl",
                        help="Input KG Turtle file")
    parser.add_argument("--output",  default="data/exoplanet_kg_inferred.ttl",
                        help="Output (inferred) Turtle file")
    parser.add_argument("--verbose", action="store_true",
                        help="Print each inferred fact as it is added")
    args = parser.parse_args()

    base = Path(__file__).parent.parent
    in_path  = base / args.input
    out_path = base / args.output

    print(f"[rules] Loading graph from {in_path} …")
    g = Graph()
    g.parse(str(in_path), format="turtle")
    print(f"[rules] Loaded {len(g):,} triples")

    print("[rules] Applying HZ-1: Rocky planet classification …")
    n1 = rule_hz1_rocky_classification(g, args.verbose)
    print(f"[rules]   → {n1} new RockyPlanet assertions")

    print("[rules] Applying HZ-2: Habitable zone membership …")
    n2 = rule_hz2_habitable_zone(g, args.verbose)
    print(f"[rules]   → {n2} new PotentiallyHabitable assertions")

    print("[rules] Applying Sibling rule …")
    n3 = rule_sibling_planets(g, args.verbose)
    print(f"[rules]   → {n3} new hasSiblingPlanet triples")

    print(f"[rules] Total new inferred triples: {n1 + n2 + n3}")
    print(f"[rules] Final graph size: {len(g):,} triples")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out_path), format="turtle")
    print(f"[out]   Written → {out_path}")
    print("[done]  Rule application complete.")


if __name__ == "__main__":
    main()
