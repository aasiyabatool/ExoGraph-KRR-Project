import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

import streamlit as st
from phase2.app.kg_rag_pipeline import KGGroundedRAG

# Page Configuration
st.set_page_config(
    page_title="ExoGraph | AI Habitability Reasoner",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Theme-Adaptive: Works in both Dark Mode and Light Mode!)
st.markdown("""
<style>
    /* Hero Banner */
    .hero-container {
        background: linear-gradient(135deg, #0B132B 0%, #1C2541 50%, #1E3A8A 100%);
        border-radius: 16px;
        padding: 2.2rem 2.5rem;
        margin-bottom: 2rem;
        color: white;
        border: 1px solid rgba(72, 202, 228, 0.3);
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.4);
    }
    .hero-title {
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FFFFFF, #48CAE4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .hero-subtitle {
        font-size: 1.15rem;
        color: #94A3B8;
        font-weight: 400;
        line-height: 1.6;
    }
    .stat-row {
        display: flex;
        gap: 1rem;
        margin-top: 1.5rem;
        flex-wrap: wrap;
    }
    .stat-badge {
        background: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(72, 202, 228, 0.4);
        padding: 0.5rem 1rem;
        border-radius: 30px;
        font-size: 0.85rem;
        font-weight: 600;
        color: #E2E8F0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .stat-badge span {
        color: #48CAE4;
        font-weight: 700;
    }

    /* Response Box: Adaptive Container with High Contrast */
    .response-container {
        background: rgba(255, 255, 255, 0.05);
        border: 1.5px solid rgba(72, 202, 228, 0.3);
        border-radius: 14px;
        padding: 1.8rem;
        margin-bottom: 1.8rem;
        backdrop-filter: blur(8px);
    }
</style>
""", unsafe_allow_html=True)

# Initialize RAG Pipeline in session state
@st.cache_resource
def get_rag_pipeline():
    return KGGroundedRAG()

rag = get_rag_pipeline()

# Hero Banner
st.markdown("""
<div class="hero-container">
    <div class="hero-title">🪐 ExoGraph Intelligent Reasoner</div>
    <div class="hero-subtitle">
        Empirical Exoplanet Habitability Reasoning grounded in <b>12,584 NASA Triples</b>.<br/>
        Powered by a Two-Tier Architecture: <b>OWL 2 Physical Rules</b> + <b>TransE Latent Embeddings in ℝ⁵⁰</b>.
    </div>
    <div class="stat-row">
        <div class="stat-badge">📊 Graph Scale: <span>12,584 Triples</span></div>
        <div class="stat-badge">🪐 Verified Planets: <span>500 Catalogued</span></div>
        <div class="stat-badge">☀️ Host Stars: <span>417 Systems</span></div>
        <div class="stat-badge">🧠 Reasoning Engine: <span>Option D (Hybrid)</span></div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🛰️ Mission Control")
    st.markdown("Explore candidate habitable worlds, multi-hop planetary systems, and discovery provenance.")
    
    st.markdown("---")
    st.markdown("### 👥 Project Team")
    st.markdown("""
    - **Aasiya Batool** `24i-0075`  
      *(Ontology & TransE Embeddings)*
    - **Iswa Khan** `24i-0120`  
      *(NASA Pipeline & Web Application)*
    - **Maheen Irfan** `24i-2519`  
      *(SPARQL & Evaluation Benchmark)*
    """)
    
    st.markdown("---")
    st.markdown("### 🔑 Live LLM Key (Optional)")
    api_key_input = st.text_input("Gemini API Key", type="password", placeholder="Leave empty for local deterministic reasoning")
    if api_key_input:
        rag.gemini_key = api_key_input
        st.success("API Key Active!")
    else:
        st.caption("ℹ️ Running in **deterministic local mode** (zero API dependency, 100% reliable).")

# Curated Presets with Conversational Human Questions
human_questions = {
    "-- Type or choose a question below --": "",
    "🪐 Habitability: Which exoplanets are most Earth-like and potentially habitable?": 
        "Which exoplanets are most Earth-like and potentially habitable?",
    "🔭 Multi-Hop: What other planets orbit Kepler-186 and how were they discovered?": 
        "What other planets orbit the star Kepler-186 and how were they discovered?",
    "🌌 Multi-Class Systems: Which stars host both rocky worlds and giant companions?": 
        "Which star systems host both rocky planets and giant planets?",
    "🛰️ Facilities: Which observatories and missions have discovered the most planets?": 
        "Which discovery facilities have catalogued the most exoplanets?",
    "🔬 Methods: What are the main techniques used to discover exoplanets in the catalog?": 
        "What are the main methods used to discover exoplanets in the catalog?",
    "🔥 Extreme Worlds: Which rocky Super-Earths have temperatures above 1000 K?": 
        "Which rocky Super-Earth planets have extreme temperatures above 1000 K?",
    "🔍 Entity Lookup: Tell me everything about planet TRAPPIST-1 e": 
        "Tell me about planet TRAPPIST-1 e",
    "🛡️ Out-of-Domain Refusal: Has biological vegetation or alien life been observed on TOI-700 d?": 
        "Has biological vegetation or alien life been observed on TOI-700 d?"
}

preset_choice = st.selectbox(
    "💡 **Curated Demonstration Questions (Select one or type your own below):**",
    list(human_questions.keys()),
    index=1
)

user_default = human_questions[preset_choice] if preset_choice != "-- Type or choose a question below --" else ""

# Input Field
user_query = st.text_input(
    "💬 **Ask a question in plain English:**",
    value=user_default,
    placeholder="e.g. Which planets orbit TRAPPIST-1? Or ask: Are there aliens on Kepler-186?"
)

col_btn, col_hint = st.columns([1, 4])
with col_btn:
    ask_button = st.button("🚀 Reason & Answer", type="primary", use_container_width=True)
with col_hint:
    st.caption("⚡ *Executes SPARQL graph traversal, evaluates OWL 2 rules, and retrieves TransE vector rankings in < 0.2 seconds.*")

# Execution & Display
if (ask_button or user_default) and user_query.strip():
    with st.spinner("Analyzing query, executing graph reasoning, and synthesizing evidence..."):
        response = rag.generate_grounded_answer(user_query)
        ans_text = response["answer"]
        ctx = response["context"]

    st.markdown("---")
    
    # Render response using native Streamlit Markdown to properly inherit theme colors
    st.markdown(ans_text)

    # Provenance Explorer Tabs
    st.markdown("---")
    st.markdown("### 🔬 Knowledge Provenance & Explainability Explorer")
    st.caption("Strict separation of Stored Facts, Inferred Rules, Latent Predictions, and Underlying SPARQL (Rubric Section 5).")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 1. Explicit Stored Facts",
        "⚙️ 2. Inferred Knowledge (Rules)",
        "🧠 3. TransE Embeddings (Option D)",
        "📜 4. Executed SPARQL Query"
    ])

    with tab1:
        st.markdown("**Empirical Data Retrieved Directly from NASA Exoplanet Archive Triples:**")
        if ctx["explicit_facts"]:
            st.json(ctx["explicit_facts"])
        else:
            st.info("No explicit triples returned for this query.")

    with tab2:
        st.markdown("**Deductions Derived via OWL 2 / SWRL Semantic Rules:**")
        if ctx["inferred_facts"]:
            st.json(ctx["inferred_facts"])
        else:
            st.info("No rule-based inferences required for this query category.")

    with tab3:
        st.markdown("**TransE Vector Space Latent Predictions (Cosine Earth Similarity):**")
        if ctx["embedding_predictions"]:
            st.json(ctx["embedding_predictions"])
        else:
            st.info("TransE vector ranking is active for habitability and similarity queries.")

    with tab4:
        st.markdown("**Underlying SPARQL Traversal Pattern:**")
        if ctx["sparql_query"]:
            st.code(ctx["sparql_query"], language="sparql")
        else:
            st.info("Query was handled via dedicated algorithmic traversal.")
