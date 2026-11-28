"""
scripts/run_8_queries.py
Executes all 8 SPARQL queries against exoplanet_kg_inferred.ttl and prints formatted tables.
"""
from rdflib import Graph
from pathlib import Path

def run():
    base = Path(__file__).parent.parent
    graph_path = base / "data" / "exoplanet_kg_inferred.ttl"
    print(f"Loading graph {graph_path}...")
    g = Graph()
    g.parse(str(graph_path), format="turtle")
    print(f"Loaded {len(g):,} triples.\n")

    queries = [
        ("Query 1 (CQ-01): Multi-hop Sibling Planets and Discovery Context", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?siblingName ?discoveryYear ?methodName ?facilityName WHERE {
    ?target   exo:planetName       ?pname .
    FILTER(STR(?pname) IN ("Kepler-186 b", "Kepler-186 f"))
    ?target   exo:hasSiblingPlanet ?sibling .
    ?sibling  exo:planetName       ?siblingName .
    ?sibling  exo:discoveryYear    ?discoveryYear .
    ?sibling  exo:discoveredBy     ?event .
    ?event    exo:usedMethod       ?method .
    ?event    exo:conductedAt      ?facility .
    ?method   exo:methodName       ?methodName .
    ?facility exo:facilityName     ?facilityName .
} ORDER BY ?siblingName
"""),
        ("Query 2 (CQ-04): Habitable Zone Classification Inference", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?planetName ?radiusEarth ?orbitalDistAU ?starName ?hzInner ?hzOuter ?stellarTemp WHERE {
    ?p  a                        exo:PotentiallyHabitable ;
        exo:planetName           ?planetName ;
        exo:radiusEarth          ?radiusEarth ;
        exo:orbitalDistanceAU    ?orbitalDistAU ;
        exo:orbitsAround         ?s .
    ?s  exo:starName             ?starName ;
        exo:habitableZoneInnerAU ?hzInner ;
        exo:habitableZoneOuterAU ?hzOuter ;
        exo:stellarTempK         ?stellarTemp .
} ORDER BY ?planetName
"""),
        ("Query 3 (CQ-07): Discovery Method Aggregation", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?methodName (COUNT(DISTINCT ?p) AS ?planetCount) WHERE {
    ?p      a                exo:Planet ;
            exo:discoveredBy ?event .
    ?event  exo:usedMethod   ?m .
    ?m      exo:methodName   ?methodName .
} GROUP BY ?methodName ORDER BY DESC(?planetCount)
"""),
        ("Query 4 (CQ-08): Top Discovery Facilities", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?facilityName (COUNT(DISTINCT ?p) AS ?planetCount) WHERE {
    ?p      a                exo:Planet ;
            exo:discoveredBy ?event .
    ?event  exo:conductedAt  ?f .
    ?f      exo:facilityName ?facilityName .
} GROUP BY ?facilityName ORDER BY DESC(?planetCount) LIMIT 10
"""),
        ("Query 5 (CQ-09): Multi-Planet Planetary Systems", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?systemName (COUNT(DISTINCT ?p) AS ?planetCount) WHERE {
    ?p    a                   exo:Planet ;
          exo:orbitsAround    ?s .
    ?s    exo:belongsToSystem ?sys .
    ?sys  exo:systemName      ?systemName .
} GROUP BY ?systemName HAVING (COUNT(DISTINCT ?p) >= 3) ORDER BY DESC(?planetCount) LIMIT 10
"""),
        ("Query 6 (CQ-02): Star Systems Hosting Both Rocky and Giant Planets", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT DISTINCT ?starName ?rockyPlanetName ?giantPlanetName WHERE {
    ?p1  a                 exo:RockyPlanet ;
         exo:planetName    ?rockyPlanetName ;
         exo:orbitsAround  ?s .
    ?p2  a                 exo:Planet ;
         exo:planetName    ?giantPlanetName ;
         exo:orbitsAround  ?s .
    ?s   exo:starName      ?starName .
    { ?p2 a exo:MiniNeptune } UNION { ?p2 a exo:NeptuneLike } UNION { ?p2 a exo:GasGiant }
} ORDER BY ?starName LIMIT 10
"""),
        ("Query 7 (CQ-05): Rocky Planets in Host Star Habitable Zone Filter", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?planetName ?starName ?radius ?orbitalDist ?hzInner ?hzOuter WHERE {
    ?p  a                      exo:RockyPlanet ;
        exo:planetName         ?planetName ;
        exo:radiusEarth        ?radius ;
        exo:orbitalDistanceAU  ?orbitalDist ;
        exo:orbitsAround       ?s .
    ?s  exo:starName           ?starName ;
        exo:habitableZoneInnerAU ?hzInner ;
        exo:habitableZoneOuterAU ?hzOuter .
    FILTER (?orbitalDist >= ?hzInner && ?orbitalDist <= ?hzOuter)
} ORDER BY ?planetName
"""),
        ("Query 8 (CQ-10): Extreme Rocky Super-Earths (> 1000 K)", """
PREFIX exo: <http://exograph.org/ontology#>
SELECT ?planetName ?radius ?equilibriumTemp ?starName WHERE {
    ?p  a                    exo:SuperEarth ;
        exo:planetName       ?planetName ;
        exo:radiusEarth      ?radius ;
        exo:equilibriumTempK ?equilibriumTemp ;
        exo:orbitsAround     ?s .
    ?s  exo:starName         ?starName .
    FILTER (?equilibriumTemp > 1000.0)
} ORDER BY DESC(?equilibriumTemp) LIMIT 10
""")
    ]

    for title, q in queries:
        print("="*75)
        print(title)
        print("="*75)
        res = list(g.query(q))
        print(f"Results Count: {len(res)}")
        for r in res[:8]:
            print("  |  ".join(str(item) for item in r))
        if len(res) > 8:
            print(f"  ... ({len(res)-8} more rows)")
        print()

if __name__ == "__main__":
    run()
