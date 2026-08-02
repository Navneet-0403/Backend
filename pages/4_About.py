import streamlit as st
from components import ui

ui.page_setup("About")

st.markdown('<span class="eyebrow">About</span>', unsafe_allow_html=True)
st.markdown("### AI Insurance Policy Decision System")
st.markdown(
    '<span class="subtle">A Multi-Agent Retrieval-Augmented Generation system for answering insurance '
    'policy questions with built-in hallucination detection and fact verification.</span>',
    unsafe_allow_html=True,
)
st.write("")

# ---------------- PROJECT OVERVIEW ----------------
ui.glass_card_open()
st.markdown("**Project Overview**")
st.markdown(
    '<div class="subtle" style="font-size:13.5px; line-height:1.7;">'
    "This system retrieves relevant clauses from insurance policy documents, generates a grounded answer, "
    "and independently verifies that answer against the retrieved evidence before presenting it. A dedicated "
    "hallucination-detection stage assigns a grounding score and, when evidence is weak, a cause analysis "
    "explains why the answer may not be fully supported."
    "</div>",
    unsafe_allow_html=True,
)
ui.glass_card_close()

# ---------------- ARCHITECTURE ----------------
st.markdown('<span class="eyebrow">Architecture</span>', unsafe_allow_html=True)
ui.glass_card_open()
ui.pipeline_diagram()
ui.glass_card_close()

# ---------------- AGENTS ----------------
st.markdown('<span class="eyebrow">Agents</span>', unsafe_allow_html=True)
agents = [
    ("Retriever Agent", "Embeds the question and retrieves the most similar policy chunks from ChromaDB."),
    ("Answer Agent", "Generates a grounded answer using only the retrieved context."),
    ("Fact Checker Agent", "Independently verifies each claim in the answer against the retrieved documents."),
    ("Hallucination Agent", "Scores the answer's grounding and flags unsupported statements."),
    ("Cause Analyzer", "Diagnoses why a hallucination occurred when one is detected."),
    ("Logger", "Records every interaction, score, and outcome for auditing and analytics."),
]
cols = st.columns(2)
for i, (name, desc) in enumerate(agents):
    with cols[i % 2]:
        ui.glass_card_open()
        st.markdown(f"**{name}**")
        st.markdown(f'<span class="subtle" style="font-size:13.5px;">{desc}</span>', unsafe_allow_html=True)
        ui.glass_card_close()

# ---------------- TECH + VERSION ----------------
col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<span class="eyebrow">Technologies</span>', unsafe_allow_html=True)
    ui.glass_card_open()
    ui.chip_row([
        "Python", "Streamlit", "LangChain", "ChromaDB",
        "OpenAI Embeddings", "Pandas", "Matplotlib",
    ])
    ui.glass_card_close()
with col_b:
    st.markdown('<span class="eyebrow">Project Info</span>', unsafe_allow_html=True)
    ui.glass_card_open()
    st.markdown(
        '<div style="font-size:13.5px; line-height:2;">'
        '<b>Version:</b> 1.0.0<br/>'
        '<b>Type:</b> Final Year Project<br/>'
        '<b>Category:</b> Multi-Agent RAG Systems'
        '</div>',
        unsafe_allow_html=True,
    )
    ui.glass_card_close()
