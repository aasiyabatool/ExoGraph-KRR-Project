#!/usr/bin/env python3
"""
scripts/fetch_and_build_kg.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ExoGraph — Phase 1 Data Pipeline
Author : [Your Name] | Student ID: [Your ID]
Course : Knowledge Representation & Reasoning

Purpose
-------
1. Download the NASA Exoplanet Archive "Planetary Systems Composite Parameters"
   table (pscomppars) as a CSV directly via the Archive's TAP/API endpoint.
2. Filter rows that have all required fields (no missing values in the columns
   we need for the ontology).
3. Keep the top-N most complete records (default N=500).
4. Convert each row into RDF triples that conform to exograph.ttl.
5. Compute habitable-zone bounds for each star (Kopparapu et al. 2013).
6. Serialize the resulting graph to data/exoplanet_kg.ttl (Turtle) and
   data/exoplanet_kg.nt  (N-Triples, for Fuseki/SPARQL loading).

Dependencies
------------
    pip install rdflib requests pandas

Usage
-----
    python scripts/fetch_and_build_kg.py
    python scripts/fetch_and_build_kg.py --top 200 --out data/mini_kg.ttl
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import argparse
import io
import math
import re
import sys
import urllib.request
from pathlib import Path

import pandas as pd
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, URIRef, XSD

# ── Namespaces ────────────────────────────────────────────────────────────────
EXO  = Namespace("http://exograph.org/ontology#")
DATA = Namespace("http://exograph.org/data/")

# ── NASA TAP endpoint ─────────────────────────────────────────────────────────
# Returns all columns from the composite parameters table as CSV.
NASA_TAP_URL = (
    "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
    "?query=select+pl_name,hostname,disc_method,disc_year,disc_facility,"
    "pl_rade,pl_bmasse,pl_orbsmax,pl_eqt,st_teff,st_spectype,st_lum,sy_pnum"
    "+from+pscomppars"
    "&format=csv"
)

# ── Required columns (must all be non-null to include the row) ───────────────
REQUIRED_COLS = [
    "pl_name",    # planet name
    "hostname",   # host star
    "disc_method",
    "disc_year",
    "disc_facility",
    "pl_rade",    # planet radius (Earth radii)
    "pl_bmasse",  # planet mass (Earth masses)
    "pl_orbsmax", # semi-major axis (AU)
    "st_teff",    # stellar effective temperature (K)
    "st_lum",     # stellar luminosity (log10 solar)
    "sy_pnum",    # number of planets in system
]

# ── Planet type classification thresholds (Earth radii) ──────────────────────
ROCKY_MAX      = 1.6
SUPER_EARTH_MIN = 1.0
MINI_NEPTUNE_MAX = 3.5
NEPTUNE_MAX    = 6.0

# ── Habitable Zone approximation (Kopparapu et al. 2013) ─────────────────────
HZ_INNER_COEFF = 0.95   # AU / sqrt(L★)
HZ_OUTER_COEFF = 1.67   # AU / sqrt(L★)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Helpers
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def safe_uri(label: str) -> str:
    """Convert a human-readable label to a URI-safe fragment."""
    return re.sub(r"[^A-Za-z0-9_]", "_", label.strip())


def planet_type_uri(radius_earth: float) -> URIRef:
    """Return the most specific planet-type class URI given radius in R⊕."""
    if radius_earth <= ROCKY_MAX:
        if radius_earth >= SUPER_EARTH_MIN:
            return EXO.SuperEarth
        return EXO.RockyPlanet
    elif radius_earth <= MINI_NEPTUNE_MAX:
        return EXO.MiniNeptune
    elif radius_earth <= NEPTUNE_MAX:
        return EXO.NeptuneLike
    else:
        return EXO.GasGiant


def hz_bounds(luminosity_log10_solar: float):
    """
    Compute habitable zone inner/outer edges (AU) from log10 solar luminosity.
    Returns (inner_AU, outer_AU).
    """
    lum_solar = 10 ** luminosity_log10_solar          # convert from log10
    sqrt_lum  = math.sqrt(lum_solar)
    return HZ_INNER_COEFF * sqrt_lum, HZ_OUTER_COEFF * sqrt_lum


def spectral_class_uri(spec_type: str):
    """Map a spectral type string to a star sub-class URI, or None."""
    if not isinstance(spec_type, str):
        return None
    s = spec_type.strip().upper()
    for letter, uri in [("F", EXO.FTypeStar), ("G", EXO.GTypeStar),
                        ("K", EXO.KTypeStar), ("M", EXO.MTypeStar)]:
        if s.startswith(letter):
            return uri
    return None


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Step 1 — Download
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def download_csv(url: str, cache_path: Path) -> pd.DataFrame:
    """
    Download the NASA TAP CSV. If a local cached copy already exists it is
    reused (delete the file to force a fresh fetch).
    """
    if cache_path.exists():
        print(f"[fetch] Using cached CSV at {cache_path}")
    else:
        print(f"[fetch] Downloading from NASA Exoplanet Archive …")
        try:
            with urllib.request.urlopen(url, timeout=120) as resp:
                raw = resp.read()
            cache_path.write_bytes(raw)
            print(f"[fetch] Saved {len(raw):,} bytes → {cache_path}")
        except Exception as exc:
            sys.exit(f"[ERROR] Download failed: {exc}\n"
                     "        Run with --local <path/to/pscomppars.csv> to use "
                     "a file you have already downloaded.")

    df = pd.read_csv(cache_path, comment="#", low_memory=False)
    print(f"[fetch] Loaded {len(df):,} rows × {len(df.columns)} columns")
    return df


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Step 2 — Filter & rank
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def filter_and_rank(df: pd.DataFrame, top_n: int) -> pd.DataFrame:
    """
    Keep only rows where ALL required columns are populated, then rank by
    total number of non-null values (most complete records first).
    """
    # Intersect with actually present columns
    present = [c for c in REQUIRED_COLS if c in df.columns]
    missing = set(REQUIRED_COLS) - set(present)
    if missing:
        print(f"[warn]  Missing columns (skipped): {missing}")

    df_clean = df.dropna(subset=present).copy()
    print(f"[filter] {len(df_clean):,} rows after dropping missing-value rows")

    # Score by completeness across ALL columns
    df_clean["_completeness"] = df_clean.notna().sum(axis=1)
    df_ranked = df_clean.sort_values("_completeness", ascending=False)

    df_top = df_ranked.head(top_n).copy()
    print(f"[filter] Keeping top {len(df_top):,} most-complete records")
    return df_top


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Step 3 — Build RDF graph
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def build_rdf(df: pd.DataFrame) -> Graph:
    """
    Convert each DataFrame row into RDF triples conforming to exograph.ttl.
    Returns a populated rdflib Graph.
    """
    g = Graph()
    g.bind("exo",  EXO)
    g.bind("data", DATA)
    g.bind("owl",  OWL)
    g.bind("xsd",  XSD)

    # Cache nodes to avoid duplicate IRI creation
    stars_seen    = {}   # hostname → URIRef
    systems_seen  = {}   # system_name → URIRef
    methods_seen  = {}   # method → URIRef
    facilities_seen = {} # facility → URIRef

    for _, row in df.iterrows():
        # ── Identifiers ──────────────────────────────────────────────────────
        planet_id   = safe_uri(str(row["pl_name"]))
        star_id     = safe_uri(str(row["hostname"]))
        system_id   = star_id + "_System"
        method_id   = safe_uri(str(row["disc_method"]))
        facility_id = safe_uri(str(row["disc_facility"]))
        event_id    = planet_id + "_DiscoveryEvent"

        planet_uri   = DATA[planet_id]
        star_uri     = DATA[star_id]
        system_uri   = DATA[system_id]
        method_uri   = DATA[method_id]
        facility_uri = DATA[facility_id]
        event_uri    = DATA[event_id]

        # ── Values ───────────────────────────────────────────────────────────
        radius   = float(row["pl_rade"])
        mass     = float(row["pl_bmasse"])
        axis_au  = float(row["pl_orbsmax"])
        st_teff  = float(row["st_teff"])
        st_lum   = float(row["st_lum"])        # log10 solar
        sy_pnum  = int(row["sy_pnum"])
        disc_yr  = int(row["disc_year"])

        hz_inner, hz_outer = hz_bounds(st_lum)

        # ── Star ─────────────────────────────────────────────────────────────
        if star_id not in stars_seen:
            stars_seen[star_id] = star_uri
            g.add((star_uri, RDF.type,         EXO.Star))
            g.add((star_uri, EXO.starName,     Literal(str(row["hostname"]), datatype=XSD.string)))
            g.add((star_uri, EXO.stellarTempK, Literal(st_teff, datatype=XSD.float)))
            g.add((star_uri, EXO.luminositySolar, Literal(st_lum, datatype=XSD.float)))
            g.add((star_uri, EXO.habitableZoneInnerAU, Literal(round(hz_inner, 4), datatype=XSD.float)))
            g.add((star_uri, EXO.habitableZoneOuterAU, Literal(round(hz_outer, 4), datatype=XSD.float)))

            # Spectral type (optional)
            if pd.notna(row.get("st_spectype")):
                spec = str(row["st_spectype"])
                g.add((star_uri, EXO.spectralType, Literal(spec, datatype=XSD.string)))
                sc_uri = spectral_class_uri(spec)
                if sc_uri:
                    g.add((star_uri, RDF.type, sc_uri))

            # Star ↔ System
            if system_id not in systems_seen:
                systems_seen[system_id] = system_uri
                g.add((system_uri, RDF.type,       EXO.PlanetarySystem))
                g.add((system_uri, EXO.systemName, Literal(str(row["hostname"]), datatype=XSD.string)))
                g.add((system_uri, EXO.planetCount, Literal(sy_pnum, datatype=XSD.integer)))
            g.add((star_uri, EXO.belongsToSystem, system_uri))

        # ── Planet ───────────────────────────────────────────────────────────
        planet_type = planet_type_uri(radius)
        g.add((planet_uri, RDF.type,              planet_type))
        g.add((planet_uri, RDF.type,              EXO.Planet))
        g.add((planet_uri, EXO.planetName,        Literal(str(row["pl_name"]), datatype=XSD.string)))
        g.add((planet_uri, EXO.radiusEarth,       Literal(round(radius, 4), datatype=XSD.float)))
        g.add((planet_uri, EXO.massEarth,         Literal(round(mass,   4), datatype=XSD.float)))
        g.add((planet_uri, EXO.orbitalDistanceAU, Literal(round(axis_au, 6), datatype=XSD.float)))
        g.add((planet_uri, EXO.discoveryYear,     Literal(disc_yr, datatype=XSD.integer)))

        if pd.notna(row.get("pl_eqt")):
            g.add((planet_uri, EXO.equilibriumTempK, Literal(float(row["pl_eqt"]), datatype=XSD.float)))

        # Planet → Star
        g.add((planet_uri, EXO.orbitsAround, star_uri))

        # ── Discovery Event ──────────────────────────────────────────────────
        g.add((event_uri, RDF.type,                EXO.DiscoveryEvent))
        g.add((event_uri, EXO.discoveryYearEvent,  Literal(disc_yr, datatype=XSD.integer)))
        g.add((planet_uri, EXO.discoveredBy,       event_uri))

        # Method
        if method_id not in methods_seen:
            methods_seen[method_id] = method_uri
            g.add((method_uri, RDF.type,       EXO.DiscoveryMethod))
            g.add((method_uri, EXO.methodName, Literal(str(row["disc_method"]), datatype=XSD.string)))
        g.add((event_uri, EXO.usedMethod, method_uri))

        # Facility
        if facility_id not in facilities_seen:
            facilities_seen[facility_id] = facility_uri
            g.add((facility_uri, RDF.type,         EXO.Facility))
            g.add((facility_uri, EXO.facilityName, Literal(str(row["disc_facility"]), datatype=XSD.string)))
        g.add((event_uri, EXO.conductedAt, facility_uri))

    print(f"[rdf]   Graph has {len(g):,} triples "
          f"({len(stars_seen)} stars, {len(df)} planets, "
          f"{len(methods_seen)} methods, {len(facilities_seen)} facilities)")
    return g


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# Main
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def main():
    parser = argparse.ArgumentParser(description="ExoGraph KG builder (Phase 1)")
    parser.add_argument("--top",   type=int, default=500,
                        help="Number of planets to include (default: 500)")
    parser.add_argument("--out",   type=str, default="data/exoplanet_kg.ttl",
                        help="Output Turtle file path")
    parser.add_argument("--local", type=str, default=None,
                        help="Path to a locally saved pscomppars CSV (skips download)")
    args = parser.parse_args()

    base_dir  = Path(__file__).parent.parent  # phase1/
    cache_csv = base_dir / "data" / "pscomppars_raw.csv"
    out_ttl   = base_dir / args.out
    out_nt    = out_ttl.with_suffix(".nt")

    # 1. Fetch ─────────────────────────────────────────────────────────────
    if args.local:
        local_path = Path(args.local)
        if not local_path.exists():
            sys.exit(f"[ERROR] --local file not found: {local_path}")
        df_raw = pd.read_csv(local_path, comment="#", low_memory=False)
        print(f"[fetch] Loaded local CSV: {len(df_raw):,} rows")
    else:
        df_raw = download_csv(NASA_TAP_URL, cache_csv)

    # 2. Filter ────────────────────────────────────────────────────────────
    df_top = filter_and_rank(df_raw, args.top)

    # 3. Build RDF ─────────────────────────────────────────────────────────
    g = build_rdf(df_top)

    # 4. Merge ontology schema ─────────────────────────────────────────────
    onto_path = base_dir / "ontology" / "exograph.ttl"
    if onto_path.exists():
        g.parse(str(onto_path), format="turtle")
        print(f"[rdf]   Merged ontology; total triples now: {len(g):,}")
    else:
        print("[warn]  Ontology file not found — skipping merge")

    # 5. Serialize ─────────────────────────────────────────────────────────
    out_ttl.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out_ttl), format="turtle")
    g.serialize(destination=str(out_nt),  format="nt")
    print(f"[out]   Written → {out_ttl}")
    print(f"[out]   Written → {out_nt}")
    print("[done]  Phase 1 KG build complete.")


if __name__ == "__main__":
    main()
