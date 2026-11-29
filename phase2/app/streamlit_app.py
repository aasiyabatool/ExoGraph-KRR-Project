import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st
import pandas as pd
from phase2.app.kg_rag_pipeline import KGGroundedRAG

# Page Configuration
st.set_page_config(
    page_title="ExoGraph: KG-Grounded Habitability Reasoner",
    page_icon="🪐",
    layout="wide"
)

# Custom Styling
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin-bottom: 0.2rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #475569;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize RAG Pipeline in session state to cache KG loading
@st.cache_resource
def get_rag_pipeline():
    return KGGroundedRAG()

rag = get_rag_pipeline()

# Header
st.markdown('<div class="main-title">🪐 ExoGraph: Intelligent Habitability Reasoner</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Knowledge Graph Grounded Exoplanet Exploration & Two-Tier Hybrid Reasoning (OWL 2 + TransE)</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration & Metadata")
    st.info("**Knowledge Graph Stats:**\n- Triples: 12,584\n- Planets: 500 catalogued\n- Host Stars: 417\n- Reasoning: Option D (Hybrid)")
    
    st.subheader("Team Members")
    st.markdown("- **Aasiya Batool** (24i-0075)\n- **Iswa Khan** (24i-0120)\n- **Maheen Irfan** (24i-2519)")
    
    st.subheader("Optional API Key")
    api_key_input = st.text_input("Gemini API Key (optional)", type="password", placeholder="Leave empty for deterministic grounding")
    if api_key_input:
        rag.gemini_key = api_key_input
        st.success("API Key updated!")

    st.subheader("Quick Presets")
    preset = st.selectbox(
        "Choose a sample question:",
        [
            "-- Select a question --",
            "Which exoplanets are most Earth-like and potentially habitable?",
            "What other planets orbit the star Kepler-186 and how were they discovered?",
            "Which discovery facilities have catalogued the most exoplanets?",
            "Has alien vegetation or bacterial life been observed on TOI-700 d?"
        ]
    )

# Main Query Area
user_query = st.text_input(
    "Ask a natural-language question about exoplanet systems and habitability:",
    value="" if preset == "-- Select a question --" else preset,
    placeholder="e.g. Which exoplanets are potentially habitable?"
)

col1, col2 = st.columns([1, 5])
with col1:
    ask_button = st.button("🔍 Reason & Answer", type="primary")

if ask_button and user_query.strip():
    with st.spinner("Traversing Knowledge Graph & Executing Hybrid Reasoner..."):
        response = rag.generate_grounded_answer(user_query)
        ans_text = response["answer"]
        ctx = response["context"]

    st.markdown("---")
    st.subheader("💬 System Response")
    st.markdown(ans_text)

    # Provenance Panel (Rubric Section 5 requirement)
    st.markdown("---")
    st.subheader("🔬 Knowledge Provenance & Evidence Explorer")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Explicit Stored Facts",
        "⚙️ Inferred Facts (Rules)",
        "🧠 TransE Embeddings (Option D)",
        "📜 Generated SPARQL Query"
    ])

    with tab1:
        st.markdown("**Directly Retrieved from NASA Archive Triples:**")
        if ctx["explicit_facts"]:
            st.json(ctx["explicit_facts"])
        else:
            st.info("No explicit facts retrieved.")

    with tab2:
        st.markdown("**Derived via OWL 2 / SWRL Semantic Inference:**")
        if ctx["inferred_facts"]:
            st.json(ctx["inferred_facts"])
        else:
            st.info("No rule inferences applied to this query.")

    with tab3:
        st.markdown("**TransE Vector Space Latent Predictions (Cosine Closeness to Earth):**")
        if ctx["embedding_predictions"]:
            st.json(ctx["embedding_predictions"])
        else:
            st.info("TransE ranking was not invoked for non-habitability query.")

    with tab4:
        st.markdown("**Underlying SPARQL Execution:**")
        if ctx["sparql_query"]:
            st.code(ctx["sparql_query"], language="sparql")
        else:
            st.info("Query was handled via dedicated path traversal.")
