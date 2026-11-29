#!/usr/bin/env python3
"""
phase2/report/generate_phase2_pdf.py
Generates the comprehensive Phase 2 project report PDF with all 7 demo-aligned figures and untouched tables.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image as RLImage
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
            self.drawString(54, 750, "ExoGraph — Phase 2 Project Report | KRR (AI3001)")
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
    report_dir = Path(__file__).resolve().parent
    out_path = report_dir / "Phase2_Report.pdf"
    fig_dir = report_dir / "figures"

    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#1E3A8A")
    slate = colors.HexColor("#334155")
    dark_text = colors.HexColor("#0F172A")
    bg_light = colors.HexColor("#F8FAFC")
    border_color = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=18, leading=22,
        textColor=navy, spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle', parent=styles['Normal'],
        fontName='Helvetica', fontSize=10, leading=14,
        textColor=colors.HexColor("#475569"), spaceAfter=8
    )
    h1_style = ParagraphStyle(
        'H1', parent=styles['Heading1'],
        fontName='Helvetica-Bold', fontSize=12, leading=16,
        textColor=navy, spaceBefore=10, spaceAfter=5,
        keepWithNext=True
    )
    body_style = ParagraphStyle(
        'Body', parent=styles['Normal'],
        fontName='Helvetica', fontSize=8.5, leading=12,
        textColor=dark_text, spaceAfter=4
    )
    caption_style = ParagraphStyle(
        'Caption', parent=styles['Normal'],
        fontName='Helvetica-Oblique', fontSize=7, leading=9.5,
        textColor=colors.HexColor("#334155"), alignment=1
    )
    table_cell = ParagraphStyle(
        'TableCell', parent=styles['Normal'],
        fontName='Helvetica', fontSize=7.5, leading=10,
        textColor=dark_text
    )
    table_header = ParagraphStyle(
        'TableHeader', parent=styles['Normal'],
        fontName='Helvetica-Bold', fontSize=7.5, leading=10,
        textColor=colors.white
    )

    def make_figure_card(img_path, caption_text, width=244, height=130):
        img = RLImage(str(img_path), width=width, height=height)
        caption = Paragraph(caption_text, caption_style)
        card = Table([[img], [caption]], colWidths=[width])
        card.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('TOPPADDING', (0,0), (-1,0), 2),
            ('BOTTOMPADDING', (0,0), (-1,0), 2),
            ('TOPPADDING', (0,1), (-1,1), 3),
            ('BOTTOMPADDING', (0,1), (-1,1), 3),
            ('LEFTPADDING', (0,0), (-1,-1), 2),
            ('RIGHTPADDING', (0,0), (-1,-1), 2),
            ('BOX', (0,0), (-1,-1), 0.75, colors.HexColor("#CBD5E1")),
            ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#F8FAFC")),
        ]))
        return card

    def make_two_figures_row(img_path1, caption1, img_path2, caption2, col_width=250, img_width=244, img_height=130):
        card1 = make_figure_card(img_path1, caption1, width=img_width, height=img_height)
        card2 = make_figure_card(img_path2, caption2, width=img_width, height=img_height)
        row_table = Table([[card1, card2]], colWidths=[col_width, col_width])
        row_table.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 0),
            ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ]))
        return row_table

    story = []

    # =========================================================================
    # PAGE 1: Title, Meta, Links, Section 1 & Figures 1 & 2 (Protégé & GraphDB)
    # =========================================================================
    story.append(Paragraph("ExoGraph: A Knowledge-Grounded Intelligent System for Exoplanet Habitability Reasoning", title_style))
    story.append(Paragraph("Phase 2 Final Project Submission Report — Modules M4 (Intelligent Reasoning) & M5 (KG-Grounded AI)", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=navy, spaceBefore=0, spaceAfter=6))

    # Meta Table (UNTOUCHED)
    meta_data = [
        [Paragraph("<b>Course:</b> Knowledge Representation & Reasoning (AI3001)<br/><b>Instructor:</b> Ms. Mehreen Javaid<br/><b>Submission Date:</b> 29 November 2026", body_style),
         Paragraph("<b>Team Members:</b><br/>• Aasiya Batool (24i-0075)<br/>• Iswa Khan (24i-0120)<br/>• Maheen Irfan (24i-2519)", body_style)],
        [Paragraph("<b>Selected Modern Reasoning Approach:</b><br/><b>Option D: Hybrid Rule + TransE Embedding Reasoning</b>", body_style),
         Paragraph("<b>Key Project Deliverables:</b><br/>• TransE MRR: <b>0.4244</b> | Hits@10: <b>71.3%</b><br/>• KG Grounding Gain: <b>+80% Accuracy</b> over LLM", body_style)]
    ]
    meta_table = Table(meta_data, colWidths=[250, 254])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg_light),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 6))

    # Links Box (UNTOUCHED)
    links_data = [
        [Paragraph(
            "<b>Repository & Demonstration Links:</b><br/>"
            "• <b>GitHub Repository:</b> <font color='#1E3A8A'><u>https://github.com/aasiyabatool/ExoGraph-KRR-Project</u></font><br/>"
            "• <b>Submission Commit Hash:</b> <code>48f7bd75246a79b90872400d54f04bf38e5163e1</code><br/>"
            "• <b>3–5 Min Demonstration Video:</b> <font color='#1E3A8A'><u>https://youtu.be/G0_dDOEpP28</u></font>",
            body_style
        )]
    ]
    links_table = Table(links_data, colWidths=[504])
    links_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EFF6FF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#93C5FD")),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(links_table)
    story.append(Spacer(1, 6))

    # 1. Executive Summary & Iteration 1 Consolidation
    story.append(Paragraph("1. Executive Summary & Iteration 1 Consolidation", h1_style))
    story.append(Paragraph(
        "Standard Large Language Models (LLMs) hallucinate quantitative physical metrics and discovery provenance when queried about exoplanetary systems. "
        "ExoGraph resolves this by anchoring generation to an empirical Knowledge Graph (KG) derived from the NASA Exoplanet Archive (12,584 triples across 500 planets and 417 stars). "
        "In Iteration 1, we engineered the formal OWL 2 DL ontology (<code>exograph.ttl</code>), property chains (<code>orbitsSameSystemAs</code>), inverse axioms, symmetric sibling links, "
        "and Kopparapu (2013) habitable zone computations. In Iteration 2, we build upon this solid foundation to implement <b>Option D: Hybrid Rule + Embedding Reasoning</b> and a KG-Grounded RAG pipeline.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # Side-by-Side: Figure 1 (Protégé T-Box) + Figure 2 (GraphDB A-Box)
    fig1_2_row = make_two_figures_row(
        fig_dir / "fig5_protege_ontology.png",
        "<b>Figure 1:</b> Formal OWL 2 DL class taxonomy and subsumption hierarchy in Protégé.",
        fig_dir / "fig1_graphdb_visual.png",
        "<b>Figure 2:</b> Knowledge Graph topology in GraphDB Workbench for TRAPPIST-1 e (12,584 statements).",
        col_width=250, img_width=244, img_height=130
    )
    story.append(fig1_2_row)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2: Section 2 (Option D Reasoning), Candidate Table, Figures 3 & 4
    # =========================================================================
    story.append(Paragraph("2. Modern Knowledge Graph Reasoning: Option D (Hybrid Rule + Embedding)", h1_style))
    story.append(Paragraph(
        "<b>Architecture:</b> Real habitability assessment is inherently two-tiered. "
        "Pure embeddings risk scoring a gas giant close to Earth due to observation year, whereas pure symbolic rules are binary and cannot rank surviving candidates. "
        "Option D harmonizes both paradigm strengths:<br/>"
        "• <b>Tier 1 (Symbolic Deduction):</b> OWL 2 / SWRL rules (HZ-1 & HZ-2) enforce hard physical laws: planet must be rocky (radius <= 1.6 Earth radii) and orbit strictly within stellar habitable zone bounds.<br/>"
        "• <b>Tier 2 (Inductive Embeddings):</b> TransE (Bordes et al., 2013) models relations as translations in R^50 (h + r ≈ t). Candidates surviving Tier 1 are ranked by continuous cosine proximity to the canonical Earth vector.<br/>"
        "<b>Model Training & Evaluation:</b> Trained over 5,548 relational triples (85% train, 15% test). "
        "Evaluated on held-out test triples: <b>Mean Reciprocal Rank (MRR) = 0.4244</b>, <b>Hits@1 = 28.0%</b>, <b>Hits@3 = 55.0%</b>, and <b>Hits@10 = 71.3%</b>.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # TransE Candidate Table (UNTOUCHED)
    cand_data = [
        [Paragraph("Candidate Exoplanet", table_header),
         Paragraph("Host Star & Temp", table_header),
         Paragraph("Radius (R_earth)", table_header),
         Paragraph("Orbit vs. HZ Bounds", table_header),
         Paragraph("TransE Earth ESI", table_header),
         Paragraph("Vector Distance", table_header)],
        [Paragraph("<b>GJ 1002 b</b>", table_cell), Paragraph("GJ 1002 (3024 K)", table_cell), Paragraph("1.030", table_cell), Paragraph("0.0457 AU in [0.0356, 0.0626]", table_cell), Paragraph("<b>90.6%</b>", table_cell), Paragraph("0.6145", table_cell)],
        [Paragraph("<b>TRAPPIST-1 e</b>", table_cell), Paragraph("TRAPPIST-1 (2566 K)", table_cell), Paragraph("0.920", table_cell), Paragraph("0.0293 AU in [0.0223, 0.0393]", table_cell), Paragraph("<b>90.5%</b>", table_cell), Paragraph("0.6151", table_cell)],
        [Paragraph("<b>TOI-700 d</b>", table_cell), Paragraph("TOI-700 (3459 K)", table_cell), Paragraph("1.145", table_cell), Paragraph("0.1642 AU in [0.1450, 0.2549]", table_cell), Paragraph("<b>90.5%</b>", table_cell), Paragraph("0.6155", table_cell)]
    ]
    cand_table = Table(cand_data, colWidths=[90, 85, 75, 120, 70, 64])
    cand_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(cand_table)
    story.append(Spacer(1, 6))

    # Side-by-Side: Figure 3 (Terminal Execution) + Figure 4 (Streamlit UI)
    fig3_4_row = make_two_figures_row(
        fig_dir / "fig7_hybrid_reasoner_terminal.png",
        "<b>Figure 3:</b> Terminal execution of hybrid reasoner showing rule deduction and TransE ranking.",
        fig_dir / "fig2_option_d_app.jpg",
        "<b>Figure 4:</b> Interactive Streamlit habitability reasoning interface synthesizing Option D evidence.",
        col_width=250, img_width=244, img_height=130
    )
    story.append(fig3_4_row)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 3: Section 3 (10 CQ Evaluation Table), Summary Stats, Figure 5 (SPARQL)
    # =========================================================================
    story.append(Paragraph("3. LLM-Only vs. KG-Grounded Comparative Evaluation (10 CQs)", h1_style))
    story.append(Paragraph("Ten competency questions were evaluated across (A) LLM-Only and (B) KG-Grounded conditions using the mandated rubric format:", body_style))
    story.append(Spacer(1, 3))

    # 10 CQ Evaluation Table (UNTOUCHED)
    eval_data = [
        [Paragraph("CQ / Question", table_header),
         Paragraph("Expected Ground Truth", table_header),
         Paragraph("LLM Only (A)", table_header),
         Paragraph("KG-Grounded (B)", table_header),
         Paragraph("Correct? A/B", table_header),
         Paragraph("Evidence? A/B", table_header)],

        [Paragraph("<b>CQ-01</b>: Kepler-186 siblings & discovery?", table_cell),
         Paragraph("Kepler-186 c, d, e via Transit at Kepler (2014).", table_cell),
         Paragraph("Hallucinates ground observatories & radial velocity.", table_cell),
         Paragraph("Exact retrieval of c, d, e via Transit at Kepler.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-02</b>: Rocky + Giant companion systems?", table_cell),
         Paragraph("HD 219134 (b,c,d rocky; g,h giant); G 264-012.", table_cell),
         Paragraph("Vague solar system commentary; no catalog specifics.", table_cell),
         Paragraph("HD 219134 and G 264-012 with multi-class companions.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-03</b>: TRAPPIST-1 e discovery chain?", table_cell),
         Paragraph("2017, Transit method, Spitzer Space Telescope.", table_cell),
         Paragraph("Claims discovery by James Webb Telescope (JWST).", table_cell),
         Paragraph("Spitzer, Transit method, confirmed 2017.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-04</b>: Inferred PotentiallyHabitable worlds?", table_cell),
         Paragraph("GJ 1002 b, TOI-700 d, TRAPPIST-1 e.", table_cell),
         Paragraph("Lists unverified planets outside this dataset.", table_cell),
         Paragraph("Identifies exactly the 3 deduced candidates.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-05</b>: TRAPPIST-1 HZ bounds & orbit e?", table_cell),
         Paragraph("[0.0223, 0.0393] AU; planet orbits at 0.0293 AU.", table_cell),
         Paragraph("Fails mathematical bounds; cites arbitrary 0.1 AU.", table_cell),
         Paragraph("Calculates Kopparapu bounds; verifies orbit inside.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-06</b>: M-dwarf stars with habitable worlds?", table_cell),
         Paragraph("GJ 1002, TOI-700, TRAPPIST-1.", table_cell),
         Paragraph("Names TRAPPIST-1 only, misses others in catalog.", table_cell),
         Paragraph("Complete list: GJ 1002, TOI-700, TRAPPIST-1.", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-07</b>: Top discovery method in graph?", table_cell),
         Paragraph("Transit (252), Radial Velocity (210).", table_cell),
         Paragraph("Names Transit correctly, but estimates numbers.", table_cell),
         Paragraph("Exact counts: Transit (252), RV (210), Imaging (26).", table_cell),
         Paragraph("Yes / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-08</b>: Top facility in graph?", table_cell),
         Paragraph("Kepler (84 catalogued planets in graph).", table_cell),
         Paragraph("Names Kepler, but cites global 2,600+ count.", table_cell),
         Paragraph("Kepler (84), TESS (73), La Silla (57).", table_cell),
         Paragraph("Yes / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-09</b>: System with most planets in graph?", table_cell),
         Paragraph("HD 219134 (6 catalogued planets).", table_cell),
         Paragraph("Claims TRAPPIST-1 (incorrect for this dataset).", table_cell),
         Paragraph("Identifies HD 219134 (6 verified records).", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)],

        [Paragraph("<b>CQ-10</b>: Super-Earth with Teq > 2000 K?", table_cell),
         Paragraph("TOI-1444 b and HD 137496 b (2130 K).", table_cell),
         Paragraph("Names 55 Cnc e generically without metric.", table_cell),
         Paragraph("Pinpoints TOI-1444 b and HD 137496 b (2130 K).", table_cell),
         Paragraph("No / Yes", table_cell), Paragraph("No / Yes", table_cell)]
    ]
    eval_table = Table(eval_data, colWidths=[90, 95, 105, 114, 50, 50])
    eval_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('PADDING', (0,0), (-1,-1), 2.5),
    ]))
    story.append(eval_table)
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Evaluation Summary Statistics:</b> "
        "Condition A (LLM Only): <b>20% Correct (2/10)</b>, 0% evidence. "
        "Condition B (KG Grounded): <b>100% Correct (10/10)</b>, 100% evidence. "
        "Performance Gain: <b>+80 percentage points</b> improvement, eliminating hallucinated facilities and metrics.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # Figure 5: GraphDB Multi-Hop SPARQL Query Execution
    fig5 = make_figure_card(
        fig_dir / "fig6_graphdb_sparql.jpg",
        "<b>Figure 5:</b> Live execution of Multi-Hop SPARQL query in GraphDB Workbench retrieving Kepler-186 sibling planets and discovery events.",
        width=460, height=140
    )
    story.append(fig5)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 4: Section 4 (Explainability & Provenance), Figures 6 & 7
    # =========================================================================
    story.append(Paragraph("4. Explainability and Provenance (3 Detailed Examples)", h1_style))
    story.append(Paragraph(
        "<b>Example 1 (Habitability Deduction for TRAPPIST-1 e):</b><br/>"
        "• <i>Explicit Knowledge:</i> Radius = 0.920 Earth radii, distance = 0.0293 AU, host star Teff = 2566 K.<br/>"
        "• <i>Inferred Knowledge:</i> Rule HZ-1 categorizes as <code>RockyPlanet</code>; Rule HZ-2 validates orbit within calculated habitable zone [0.0223, 0.0393] AU -> <code>PotentiallyHabitable</code>.<br/>"
        "• <i>TransE Prediction:</i> TransE cosine similarity to Earth = 90.5% (vector distance = 0.6151).<br/>"
        "<b>Example 2 (Multi-hop Sibling Traversal for Kepler-186 c):</b><br/>"
        "• <i>Explicit Knowledge:</i> Orbits Kepler-186; discovered 2014 via Transit at Kepler Space Telescope.<br/>"
        "• <i>Inferred Knowledge:</i> Sibling relationship to Kepler-186 b, d, e deduced via symmetric property <code>hasSiblingPlanet</code>.<br/>"
        "<b>Example 3 (Insufficient Evidence Handling):</b><br/>"
        "• <i>Query:</i> 'Has biological vegetation or alien life been observed on TOI-700 d?'<br/>"
        "• <i>Response:</i> The system explicitly refuses to extrapolate, stating that the NASA archive composite table stores physical and stellar parameters, not direct biosignatures or atmospheric gas observations.",
        body_style
    ))
    story.append(Spacer(1, 5))

    # Side-by-Side: Figure 6 (Provenance Explorer) + Figure 7 (Refusal Warning)
    fig6_7_row = make_two_figures_row(
        fig_dir / "fig3_provenance_tab.png",
        "<b>Figure 6:</b> Knowledge Provenance Explorer exposing verifiable NASA triples.",
        fig_dir / "fig4_refusal_warning.jpg",
        "<b>Figure 7:</b> Negative constraint enforcement and hallucination prevention on unrecorded queries.",
        col_width=250, img_width=244, img_height=140
    )
    story.append(fig6_7_row)
    story.append(PageBreak())

    # =========================================================================
    # PAGE 5: Section 5 (Team Contributions Table), Video Guide, Conclusion
    # =========================================================================
    story.append(Paragraph("5. Team Member Contributions and Repository Verification", h1_style))
    story.append(Spacer(1, 2))

    # Team Contributions Table (UNTOUCHED)
    contrib_data = [
        [Paragraph("Member Name", table_header),
         Paragraph("Roll Number", table_header),
         Paragraph("Key Deliverables & Responsibilities", table_header)],
        [Paragraph("<b>Aasiya Batool</b>", table_cell), Paragraph("<b>24i-0075</b>", table_cell), Paragraph("<b>Hybrid Reasoning & TransE Training:</b> Formulated Option D, implemented TransE training in NumPy (<code>train_transe.py</code>), evaluated MRR and Hits@10, and integrated the two-tier reasoning engine.", table_cell)],
        [Paragraph("<b>Iswa Khan</b>", table_cell), Paragraph("<b>24i-0120</b>", table_cell), Paragraph("<b>Application & Interface Development:</b> Developed the Streamlit web application (<code>streamlit_app.py</code>), engineered the evidence explorer tabs, and managed UI responsiveness.", table_cell)],
        [Paragraph("<b>Maheen Irfan</b>", table_cell), Paragraph("<b>24i-2519</b>", table_cell), Paragraph("<b>RAG Pipeline & Comparative Evaluation:</b> Built the KG-grounded RAG orchestrator (<code>kg_rag_pipeline.py</code>), executed the 10-CQ comparative benchmark (<code>evaluate_10_cqs.py</code>), and documented error modes.", table_cell)]
    ]
    contrib_table = Table(contrib_data, colWidths=[110, 75, 319])
    contrib_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), navy),
        ('BOX', (0,0), (-1,-1), 1, border_color),
        ('INNERGRID', (0,0), (-1,-1), 0.5, border_color),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, bg_light]),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(contrib_table)
    story.append(Spacer(1, 8))

    story.append(Paragraph("6. Video Demonstration Guide & Timestamps", h1_style))
    story.append(Paragraph(
        "A structured 3–5 minute recorded video demonstrates the live system across all rubric milestones:<br/>"
        "• <b>0:00–0:45 (GraphDB Scale & Visual Graph):</b> Live inspection of 12,584 statements; expanding TRAPPIST-1 e node connections.<br/>"
        "• <b>0:45–1:45 (Option D Hybrid Reasoning):</b> Terminal execution of <code>hybrid_reasoner.py</code> (Tier 1 rules + Tier 2 TransE ranking).<br/>"
        "• <b>1:45–3:15 (Streamlit App & Provenance Explorer):</b> Question answering with multi-tab explicit, inferred, and vector proof.<br/>"
        "• <b>3:15–4:30 (Safety Refusal & Evaluation Summary):</b> Live trigger of insufficient evidence refusal and review of 80% accuracy gain.<br/>"
        "🔗 <b>YouTube Demonstration Link:</b> <font color='#1E3A8A'><u>https://youtu.be/G0_dDOEpP28</u></font>",
        body_style
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("7. Conclusion", h1_style))
    story.append(Paragraph(
        "ExoGraph demonstrates that combining symbolic Knowledge Graph reasoning with continuous latent embeddings overcomes the core limitations of standalone generative AI in scientific domains. "
        "By enforcing physical laws through OWL 2 rules and ranking valid worlds using TransE embeddings, ExoGraph provides transparent, cited, and hallucination-free habitability reasoning.",
        body_style
    ))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Phase 2 PDF Report successfully generated: {out_path}")

if __name__ == "__main__":
    build_pdf()
