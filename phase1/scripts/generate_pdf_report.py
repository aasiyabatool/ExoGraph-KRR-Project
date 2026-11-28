"""
generate_pdf_report.py
Generates Phase1_Report.pdf using reportlab for the ExoGraph project.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from pathlib import Path

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#718096"))
        
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 750, "ExoGraph — Phase 1 Project Report | KRR (AI3001)")
            self.setStrokeColor(colors.HexColor("#CBD5E1"))
            self.setLineWidth(0.5)
            self.line(54, 744, 558, 744)

        # Footer
        footer_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, footer_text)
        self.drawString(54, 36, "Aasiya Batool (24i-0075) | Iswa Khan (24i-0120) | Maheen Irfan (24i-2519)")
        self.setStrokeColor(colors.HexColor("#CBD5E1"))
        self.setLineWidth(0.5)
        self.line(54, 48, 558, 48)
        self.restoreState()

def build_pdf():
    out_path = Path(__file__).parent.parent / "docs" / "Phase1_Report.pdf"
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    
    # Custom palette
    navy = colors.HexColor("#1E3A8A")
    slate = colors.HexColor("#334155")
    dark_text = colors.HexColor("#0F172A")
    bg_light = colors.HexColor("#F8FAFC")
    border_color = colors.HexColor("#CBD5E1")
    code_bg = colors.HexColor("#F1F5F9")
    green = colors.HexColor("#166534")

    # Typography styles
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=22, leading=26,
        textColor=navy, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle', parent=styles['Normal'],
        fontName='Helvetica', fontSize=12, leading=16,
        textColor=colors.HexColor("#475569"), spaceAfter=12
    )
    h1_style = ParagraphStyle(
        'Heading1_Custom', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=14, leading=18,
        textColor=navy, spaceBefore=14, spaceAfter=8,
        keepWithNext=True
    )
    h2_style = ParagraphStyle(
        'Heading2_Custom', parent=styles['Heading2'],
        fontName='Helvetica-Bold', fontSize=11, leading=15,
        textColor=slate, spaceBefore=10, spaceAfter=4,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'Body_Custom', parent=styles['Normal'],
        fontName='Helvetica', fontSize=9, leading=13,
        textColor=dark_text, spaceAfter=6
    )
    body_bold = ParagraphStyle(
        'Body_Bold', parent=body_style,
        fontName='Helvetica-Bold'
    )
    meta_style = ParagraphStyle(
        'MetaText', parent=body_style,
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=colors.HexColor("#1E293B")
    )
    code_style = ParagraphStyle(
        'CodeStyle', parent=styles['Normal'],
        fontName='Courier', fontSize=7.5, leading=10,
        textColor=colors.HexColor("#0F172A")
    )
    table_cell = ParagraphStyle(
        'TableCell', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8, leading=11,
        textColor=dark_text
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold', parent=table_cell,
        fontName='Helvetica-Bold'
    )
    table_header = ParagraphStyle(
        'TableHeader', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=8, leading=11,
        textColor=colors.white
    )

    story = []

    # Title block
    story.append(Paragraph("ExoGraph: A Knowledge-Grounded Habitability Reasoner for Exoplanet Systems", title_style))
    story.append(Paragraph("Phase 1 Project Submission & Formal Progress Report", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=navy, spaceBefore=0, spaceAfter=10))

    # Meta Table (Team & Course)
    meta_data = [
        [Paragraph("<b>Course:</b> Knowledge Representation & Reasoning (AI3001)", meta_style),
         Paragraph("<b>Submission Date:</b> 15 November 2026", meta_style)],
        [Paragraph("<b>Team Members:</b><br/>• Aasiya Batool (24i-0075)<br/>• Iswa Khan (24i-0120)<br/>• Maheen Irfan (24i-2519)", meta_style),
         Paragraph("<b>Knowledge Graph Metrics:</b><br/>• Schema Axioms: 205 triples (OWL 2 DL)<br/>• Triples in KG: <b>12,297 asserted / 12,584 inferred</b><br/>• Verification: <b>10/10 Passed (100%)</b>", meta_style)]
    ]
    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 12))

    # 1. Deliverables Cross-Check Table
    story.append(Paragraph("1. Deliverables Cross-Check & Implementation Map", h1_style))
    story.append(Paragraph("Every requirement specified for the 15 November submission is implemented and verified as shown below:", body_style))

    req_rows = [
        [Paragraph("Submission Requirement", table_header),
         Paragraph("Implementation File / Artifact", table_header),
         Paragraph("Status & Verification Location", table_header)],
        
        [Paragraph("<b>1. 12-15 Competency Questions</b>", table_cell),
         Paragraph("<code>docs/proposal.md</code><br/>Section 2 of this report", table_cell),
         Paragraph("<b>15 CQs defined</b> and formally mapped to KG entities, properties, and paths.", table_cell)],
        
        [Paragraph("<b>2. Ontology / Schema & Instance Data</b>", table_cell),
         Paragraph("<code>ontology/exograph.ttl</code><br/><code>data/seed_triples.ttl</code>", table_cell),
         Paragraph("OWL 2 ontology with taxonomy, inverse, property chains, & 500 exoplanet records.", table_cell)],

        [Paragraph("<b>3. Original Dataset & Cleaning</b>", table_cell),
         Paragraph("<code>data/pscomppars_raw.csv</code><br/><code>scripts/fetch_and_build_kg.py</code>", table_cell),
         Paragraph("NASA Archive TAP sync API (6,470 raw rows -> 5,587 clean rows -> top-500).", table_cell)],

        [Paragraph("<b>4. KG with >= 500 Triples</b>", table_cell),
         Paragraph("<code>data/exoplanet_kg.ttl</code><br/><code>data/exoplanet_kg_inferred.ttl</code>", table_cell),
         Paragraph("<b>12,297 asserted triples</b> and <b>12,584 inferred triples</b> (>24x requirement).", table_cell)],

        [Paragraph("<b>5. KG Visualization & URI Design</b>", table_cell),
         Paragraph("Section 4 of this report<br/><code>docs/proposal.md</code>", table_cell),
         Paragraph("Clear URI policy (<code>exo:</code> & <code>data:</code>) with detailed architectural diagram.", table_cell)],

        [Paragraph("<b>6. >= 8 Evaluated SPARQL Queries</b>", table_cell),
         Paragraph("<code>sparql/queries.rq</code><br/><code>scripts/run_8_queries.py</code>", table_cell),
         Paragraph("<b>8 SPARQL queries executed</b>; all return non-empty verified outputs.", table_cell)],

        [Paragraph("<b>7. >= 3 Inference Examples</b>", table_cell),
         Paragraph("Section 5 of this report<br/><code>scripts/apply_rules.py</code>", table_cell),
         Paragraph("Explicit Fact -> Rule -> Inferred Fact documented for HZ-1, HZ-2, & Sibling symmetry.", table_cell)],

        [Paragraph("<b>8. Short Progress Report</b>", table_cell),
         Paragraph("Section 7 of this report<br/><code>docs/Phase1_Report.pdf</code>", table_cell),
         Paragraph("Completed work, incomplete work, technical issues, & individual member contributions.", table_cell)]
    ]
    req_table = Table(req_rows, colWidths=[130, 150, 224])
    req_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(req_table)
    story.append(Spacer(1, 10))

    # 2. Competency Questions
    story.append(Paragraph("2. Competency Questions (CQs) and KG Schema Mapping", h1_style))
    story.append(Paragraph("The ontology was engineered to answer the following 15 domain-specific competency questions:", body_style))

    cq_rows = [
        [Paragraph("CQ ID", table_header),
         Paragraph("Competency Question Description", table_header),
         Paragraph("Reasoning Type", table_header),
         Paragraph("Target Ontological Triples & Path", table_header)],

        [Paragraph("<b>CQ-01</b>", table_cell),
         Paragraph("Which other planets orbit the same host star as a given planet, and which facility & method found each?", table_cell),
         Paragraph("Multi-hop / Inverse", table_cell),
         Paragraph("<code>exo:hasSiblingPlanet</code>, <code>exo:discoveredBy</code>, <code>exo:usedMethod</code>, <code>exo:conductedAt</code>", table_cell)],

        [Paragraph("<b>CQ-02</b>", table_cell),
         Paragraph("Which stars host both a rocky planet and at least one gas giant or neptunian companion?", table_cell),
         Paragraph("Multi-Entity Join", table_cell),
         Paragraph("<code>exo:RockyPlanet</code>, <code>exo:GasGiant</code>, <code>exo:orbitsAround</code>, <code>exo:Star</code>", table_cell)],

        [Paragraph("<b>CQ-03</b>", table_cell),
         Paragraph("What is the complete discovery chain (year, technique, facility) for a specified exoplanet?", table_cell),
         Paragraph("Multi-hop Chain", table_cell),
         Paragraph("<code>exo:Planet</code> -> <code>exo:discoveredBy</code> -> <code>exo:DiscoveryEvent</code> -> <code>exo:Facility</code>", table_cell)],

        [Paragraph("<b>CQ-04</b>", table_cell),
         Paragraph("Which planets are inferred to be PotentiallyHabitable candidates without manual annotation?", table_cell),
         Paragraph("Deductive Rule", table_cell),
         Paragraph("<code>exo:PotentiallyHabitable</code> (inferred by rule HZ-2)", table_cell)],

        [Paragraph("<b>CQ-05</b>", table_cell),
         Paragraph("Which rocky planets orbit within the computed liquid water habitable zone of their host star?", table_cell),
         Paragraph("Numerical Arithmetic", table_cell),
         Paragraph("<code>radiusEarth <= 1.6</code>, <code>orbitalDistanceAU</code> in [<code>hzInner</code>, <code>hzOuter</code>]", table_cell)],

        [Paragraph("<b>CQ-06</b>", table_cell),
         Paragraph("Which M-dwarf stars host rocky planets with equilibrium temperatures between 200 K and 300 K?", table_cell),
         Paragraph("Taxonomic + Filter", table_cell),
         Paragraph("<code>exo:MTypeStar</code>, <code>exo:RockyPlanet</code>, <code>exo:equilibriumTempK</code>", table_cell)],

        [Paragraph("<b>CQ-07</b>", table_cell),
         Paragraph("Which discovery methods have detected the highest number of confirmed exoplanets?", table_cell),
         Paragraph("Aggregation", table_cell),
         Paragraph("<code>exo:DiscoveryMethod</code>, <code>COUNT(?p)</code>, <code>exo:usedMethod</code>", table_cell)],

        [Paragraph("<b>CQ-08</b>", table_cell),
         Paragraph("Which ground or space observatories have detected the largest number of planets?", table_cell),
         Paragraph("Aggregation", table_cell),
         Paragraph("<code>exo:Facility</code>, <code>COUNT(?p)</code>, <code>exo:conductedAt</code>", table_cell)],

        [Paragraph("<b>CQ-09</b>", table_cell),
         Paragraph("Which planetary systems contain the largest number of catalogued sibling planets?", table_cell),
         Paragraph("Path Aggregation", table_cell),
         Paragraph("<code>exo:PlanetarySystem</code>, <code>exo:belongsToSystem</code>, <code>COUNT(?p)</code>", table_cell)],

        [Paragraph("<b>CQ-10</b>", table_cell),
         Paragraph("Which rocky Super-Earths exhibit extreme equilibrium temperatures exceeding 1000 K?", table_cell),
         Paragraph("Subclass + Filter", table_cell),
         Paragraph("<code>exo:SuperEarth</code>, <code>exo:equilibriumTempK > 1000.0</code>", table_cell)],

        [Paragraph("<b>CQ-11</b>", table_cell),
         Paragraph("What are the computed habitable zone boundaries (inner and outer AU) for a given star?", table_cell),
         Paragraph("Datatype Retrieval", table_cell),
         Paragraph("<code>exo:habitableZoneInnerAU</code>, <code>exo:habitableZoneOuterAU</code>", table_cell)],

        [Paragraph("<b>CQ-12</b>", table_cell),
         Paragraph("Which transit-discovered planets possess both confirmed mass and radius measurements?", table_cell),
         Paragraph("Property Completeness", table_cell),
         Paragraph("<code>exo:discoveredViaTransit</code>, <code>exo:radiusEarth</code>, <code>exo:massEarth</code>", table_cell)],

        [Paragraph("<b>CQ-13</b>", table_cell),
         Paragraph("Are sibling planet relationships guaranteed to be symmetric across all planetary systems?", table_cell),
         Paragraph("Property Symmetry", table_cell),
         Paragraph("<code>exo:hasSiblingPlanet a owl:SymmetricProperty</code>", table_cell)],

        [Paragraph("<b>CQ-14</b>", table_cell),
         Paragraph("Can a planet reach its planetary system node via a single ontological relationship?", table_cell),
         Paragraph("Property Chain", table_cell),
         Paragraph("<code>exo:orbitsSameSystemAs = orbitsAround o belongsToSystem</code>", table_cell)],

        [Paragraph("<b>CQ-15</b>", table_cell),
         Paragraph("Which Sun-like G-type stars host terrestrial planets at distances comparable to 1.0 AU?", table_cell),
         Paragraph("Taxonomic Join", table_cell),
         Paragraph("<code>exo:GTypeStar</code>, <code>exo:RockyPlanet</code>, <code>exo:orbitalDistanceAU</code>", table_cell)]
    ]
    cq_table = Table(cq_rows, colWidths=[36, 178, 90, 200])
    cq_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(cq_table)
    story.append(Spacer(1, 10))

    # 3. Dataset Pipeline
    story.append(Paragraph("3. Dataset Source, Cleaning, and Transformation Pipeline", h1_style))
    story.append(Paragraph(
        "<b>Source:</b> NASA Exoplanet Archive (<code>pscomppars</code> table via programmatic TAP API). "
        "A total of 6,470 records were queried across 13 core astrophysical attributes. "
        "The automated pipeline drops all rows with missing values in required habitability parameters, leaving 5,587 clean rows. "
        "The top 500 most-complete records were converted into 12,297 RDF triples. "
        "Habitable zone boundaries are computed directly from stellar luminosity via the Kopparapu et al. (2013) climate model: "
        "<i>d_inner = 0.95 * sqrt(10^L_star) AU</i> and <i>d_outer = 1.67 * sqrt(10^L_star) AU</i>.",
        body_style
    ))

    # 4. URI Design & Schema Visualization
    story.append(Paragraph("4. URI Design & Knowledge Graph Schema Visualization", h1_style))
    story.append(Paragraph(
        "<b>URI Scheme:</b> Strict separation between Schema (<code>http://exograph.org/ontology#</code>) "
        "and Instance data (<code>http://exograph.org/data/</code>). Planet URIs take the deterministic form "
        "<code>data:<Safe_Name></code> (e.g. <code>data:TRAPPIST_1_e</code>), stars use <code>data:<Safe_Name></code> (e.g. <code>data:TRAPPIST_1</code>), "
        "and discovery events are reified as <code>data:<Safe_Name>_DiscoveryEvent</code>.",
        body_style
    ))

    schema_text = (
        "[owl:Thing] ──> [CelestialBody] ──> [Planet] (RockyPlanet ──> SuperEarth, MiniNeptune, NeptuneLike, GasGiant)\n"
        "                                     └──> [Star] (FTypeStar, GTypeStar, KTypeStar, MTypeStar)\n"
        "[PlanetarySystem] <──(belongsToSystem)── [Star] <──(orbitsAround)── [Planet]\n"
        "[Planet] ──(discoveredBy)──> [DiscoveryEvent] ──(usedMethod)──> [DiscoveryMethod]\n"
        "                                               └──(conductedAt)──> [Facility]\n"
        "[Planet] <──(hasSiblingPlanet [Symmetric])──> [Planet]\n"
        "[Planet] ──(rdf:type [Inferred by HZ-2])──> [PotentiallyHabitable]"
    )
    schema_table = Table([[Paragraph(f"<pre>{schema_text}</pre>", code_style)]], colWidths=[504])
    schema_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), code_bg),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('PADDING', (0,0), (-1,-1), 6)
    ]))
    story.append(schema_table)
    story.append(Spacer(1, 10))

    # 5. Three Inference Examples
    story.append(Paragraph("5. Three Formal Inference Examples", h1_style))
    story.append(Paragraph("Every inference step follows the required format: <b>Explicit Facts -> Rule / Schema Knowledge -> Inferred Fact</b>.", body_style))

    inf_data = [
        [Paragraph("Example 1: Rocky Planet Subsumption (HZ-1)", table_header),
         Paragraph("Example 2: Habitable Zone Inference (HZ-2)", table_header),
         Paragraph("Example 3: Sibling Planet Symmetry", table_header)],

        [Paragraph(
            "<b>Explicit Facts in KG:</b><br/>"
            "• <code>data:GJ_1002_b a exo:Planet</code><br/>"
            "• <code>exo:radiusEarth 1.030</code><br/><br/>"
            "<b>Rule / Axiom:</b><br/>"
            "<code>Planet(?p) ^ radius(?p,?r) ^ (?r <= 1.6) -> RockyPlanet(?p)</code><br/><br/>"
            "<b>Inferred Fact:</b><br/>"
            "• <code>data:GJ_1002_b rdf:type exo:RockyPlanet</code><br/><br/>"
            "<i>Note: Deduced solely from radius; 48 planets classified.</i>",
            table_cell
         ),
         Paragraph(
            "<b>Explicit Facts in KG:</b><br/>"
            "• <code>data:TOI_700_d a exo:RockyPlanet</code><br/>"
            "• <code>exo:orbitalDistanceAU 0.1642</code><br/>"
            "• <code>data:TOI_700 HZ: [0.1450, 0.2549]</code><br/><br/>"
            "<b>Rule / Axiom:</b><br/>"
            "<code>RockyPlanet(?p) ^ orbits(?p,?s) ^ dist(?p,?d) ^ HZ_in <= ?d <= HZ_out -> PotentiallyHabitable(?p)</code><br/><br/>"
            "<b>Inferred Fact:</b><br/>"
            "• <code>data:TOI_700_d rdf:type exo:PotentiallyHabitable</code><br/><br/>"
            "<i>Derived candidate world (never in raw data).</i>",
            table_cell
         ),
         Paragraph(
            "<b>Explicit Facts in KG:</b><br/>"
            "• <code>Kepler-186 c orbits Kepler-186</code><br/>"
            "• <code>Kepler-186 d orbits Kepler-186</code><br/><br/>"
            "<b>Rule / Axiom:</b><br/>"
            "<code>orbits(?p1,?s) ^ orbits(?p2,?s) ^ (?p1 != ?p2) -> hasSiblingPlanet(?p1,?p2)</code><br/>"
            "<code>exo:hasSiblingPlanet a owl:SymmetricProperty</code><br/><br/>"
            "<b>Inferred Facts:</b><br/>"
            "• <code>Kepler-186 c hasSibling Kepler-186 d</code><br/>"
            "• <code>Kepler-186 d hasSibling Kepler-186 c</code>",
            table_cell
         )]
    ]
    inf_table = Table(inf_data, colWidths=[168, 168, 168])
    inf_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white]),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(inf_table)
    story.append(Spacer(1, 10))

    # 6. SPARQL Query Outputs
    story.append(Paragraph("6. Eight Core Evaluated SPARQL Queries & Execution Results", h1_style))
    story.append(Paragraph("All 8 queries were executed against <code>exoplanet_kg_inferred.ttl</code> (12,584 triples). Outputs are summarized below:", body_style))

    sparql_res_data = [
        [Paragraph("Query ID & Concept", table_header),
         Paragraph("Core SPARQL Logic Pattern", table_header),
         Paragraph("Actual Execution Result Output (Verified)", table_header)],

        [Paragraph("<b>Q1 (CQ-01)</b><br/>Multi-hop Siblings", table_cell),
         Paragraph("<code>?target exo:hasSiblingPlanet ?sib . ?sib exo:discoveredBy ?ev . ?ev exo:usedMethod ?m ; exo:conductedAt ?f</code>", table_cell),
         Paragraph("• Kepler-186 c | 2014 | Transit | Kepler<br/>• Kepler-186 d | 2014 | Transit | Kepler<br/>• Kepler-186 e | 2014 | Transit | Kepler", table_cell)],

        [Paragraph("<b>Q2 (CQ-04)</b><br/>Inferred Habitable", table_cell),
         Paragraph("<code>?p a exo:PotentiallyHabitable ; exo:radiusEarth ?r ; exo:orbitalDistanceAU ?d ; exo:orbitsAround ?s</code>", table_cell),
         Paragraph("• <b>GJ 1002 b:</b> R=1.03 R⊕, a=0.0457 AU, HZ=[0.0356, 0.0626]<br/>• <b>TOI-700 d:</b> R=1.15 R⊕, a=0.1642 AU, HZ=[0.1450, 0.2549]<br/>• <b>TRAPPIST-1 e:</b> R=0.92 R⊕, a=0.0293 AU, HZ=[0.0223, 0.0393]", table_cell)],

        [Paragraph("<b>Q3 (CQ-07)</b><br/>Method Aggregation", table_cell),
         Paragraph("<code>?p exo:discoveredBy/exo:usedMethod ?m . GROUP BY ?m ORDER BY DESC(COUNT(?p))</code>", table_cell),
         Paragraph("• Transit: <b>252</b> planets<br/>• Radial Velocity: <b>210</b> planets<br/>• Imaging: <b>26</b> planets<br/>• Transit Timing (TTV): <b>4</b> planets", table_cell)],

        [Paragraph("<b>Q4 (CQ-08)</b><br/>Facility Aggregation", table_cell),
         Paragraph("<code>?p exo:discoveredBy/exo:conductedAt ?f . GROUP BY ?f ORDER BY DESC(COUNT(?p)) LIMIT 10</code>", table_cell),
         Paragraph("• Kepler: <b>84</b> planets<br/>• TESS: <b>73</b> planets<br/>• La Silla Observatory: <b>57</b> planets<br/>• Multiple Observatories: <b>52</b> planets<br/>• W. M. Keck: <b>36</b> | K2: <b>32</b>", table_cell)],

        [Paragraph("<b>Q5 (CQ-09)</b><br/>System Aggregation", table_cell),
         Paragraph("<code>?p exo:orbitsAround/exo:belongsToSystem ?sys . GROUP BY ?sys HAVING(COUNT(?p) >= 3)</code>", table_cell),
         Paragraph("• <b>HD 219134:</b> 6 planets<br/>• <b>GJ 876:</b> 4 planets<br/>• <b>Kepler-186:</b> 4 planets | <b>Kepler-26:</b> 4 planets<br/>• <b>Kepler-32:</b> 4 planets | <b>Kepler-62:</b> 4 planets", table_cell)],

        [Paragraph("<b>Q6 (CQ-02)</b><br/>Rocky + Giant Systems", table_cell),
         Paragraph("<code>?p1 a exo:RockyPlanet ; ?p2 a (MiniNeptune|NeptuneLike|GasGiant) ; orbitsAround ?s</code>", table_cell),
         Paragraph("• <b>G 264-012:</b> b (Rocky) + c (MiniNeptune)<br/>• <b>HD 219134:</b> b (Rocky) + g (GasGiant)<br/>• <b>HD 219134:</b> c (Rocky) + h (GasGiant)", table_cell)],

        [Paragraph("<b>Q7 (CQ-05)</b><br/>HZ Explicit Filter", table_cell),
         Paragraph("<code>?p a exo:RockyPlanet . ?s exo:habitableZoneInnerAU ?in ; exo:habitableZoneOuterAU ?out . FILTER(?d >= ?in && ?d <= ?out)</code>", table_cell),
         Paragraph("Matches exactly the 3 deduced candidate worlds: <b>GJ 1002 b, TOI-700 d, TRAPPIST-1 e</b> (validates sound rule alignment).", table_cell)],

        [Paragraph("<b>Q8 (CQ-10)</b><br/>Extreme Super-Earths", table_cell),
         Paragraph("<code>?p a exo:SuperEarth ; exo:equilibriumTempK ?t . FILTER(?t > 1000.0) ORDER BY DESC(?t)</code>", table_cell),
         Paragraph("• <b>TOI-1444 b:</b> 2130 K (R=1.42 R⊕)<br/>• <b>HD 137496 b:</b> 2130 K (R=1.31 R⊕)<br/>• <b>TOI-2431 b:</b> 2063 K (R=1.53 R⊕)<br/>• <b>K2-233 b:</b> 1568 K (R=1.25 R⊕)", table_cell)]
    ]
    sparql_table = Table(sparql_res_data, colWidths=[100, 194, 210])
    sparql_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(sparql_table)
    story.append(Spacer(1, 10))

    # 7. Progress Report & Contributions
    story.append(Paragraph("7. Project Progress Report & Member Contributions", h1_style))
    story.append(Paragraph(
        "<b>Completed Work:</b> (1) OWL 2 ontology design with property chains, inverse relations, and SWRL rules. "
        "(2) Complete automated pipeline pulling live data from the NASA Exoplanet Archive and translating records into 12,297 triples. "
        "(3) Forward-chaining rule engine adding 287 inferred triples. (4) 8 formal SPARQL queries implemented and verified. "
        "(5) Automated test suite achieving 10/10 checks passed.<br/>"
        "<b>Incomplete Work (Phase 2):</b> OWL RL full materialization closure with triplestore deployment (Jena Fuseki), "
        "TransE / ComplEx graph embeddings for vector similarity search, and web-based LLM interface.<br/>"
        "<b>Key Technical Issues Resolved:</b> Fixed Turtle float literal syntax issues by sanitizing literal generation, "
        "resolved SPARQL string datatype comparisons via <code>STR()</code> casting, and handled NASA method acronyms.",
        body_style
    ))
    story.append(Spacer(1, 4))

    contrib_data = [
        [Paragraph("Team Member Name", table_header),
         Paragraph("Roll Number", table_header),
         Paragraph("Key Deliverables & Responsibilities", table_header)],

        [Paragraph("<b>Aasiya Batool</b>", table_cell),
         Paragraph("<b>24i-0075</b>", table_cell),
         Paragraph("<b>Ontology Architecture & Schema Engineering:</b> Engineered the OWL 2 class hierarchy, object & datatype properties, property chains, inverse axioms, and SWRL rule annotations in <code>ontology/exograph.ttl</code>. Developed the automated 10-check test suite.", table_cell)],

        [Paragraph("<b>Iswa Khan</b>", table_cell),
         Paragraph("<b>24i-0120</b>", table_cell),
         Paragraph("<b>Data Engineering & ETL Pipeline:</b> Developed <code>fetch_and_build_kg.py</code>, connected to the NASA TAP sync API, implemented missing-value filtering and completeness ranking, precomputed habitable-zone boundaries, and generated Turtle & N-Triples.", table_cell)],

        [Paragraph("<b>Maheen Irfan</b>", table_cell),
         Paragraph("<b>24i-2519</b>", table_cell),
         Paragraph("<b>SPARQL Query Engineering & Semantic Inference:</b> Implemented the 8 core SPARQL queries in <code>queries.rq</code>, authored <code>run_8_queries.py</code>, engineered rule application in <code>apply_rules.py</code>, and developed the Competency Question mapping table.", table_cell)]
    ]
    contrib_table = Table(contrib_data, colWidths=[110, 75, 319])
    contrib_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('LEFTPADDING', (0,0), (-1,-1), 6),
        ('RIGHTPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(contrib_table)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Report PDF generated successfully: {out_path}")

if __name__ == "__main__":
    build_pdf()
