import streamlit as st

from components.sidebar import sidebar

sidebar()

# Load CSS
with open("styles/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.markdown(
    """
<div class='hero-title'>
AI Insurance Policy Decision System
</div>
""",
    unsafe_allow_html=True
)

st.markdown(
    """
<div class='hero-subtitle'>
Multi-Agent Retrieval-Augmented Generation (RAG)
with Hallucination Detection
</div>
""",
    unsafe_allow_html=True
)

st.write("")

c1,c2,c3,c4=st.columns(4)

with c1:
    st.metric("Agents","5")

with c2:
    st.metric("Policies","5")

with c3:
    st.metric("Vector DB","Ready")

with c4:
    st.metric("Status","Online")

st.write("")

st.markdown("## Features")

col1,col2,col3=st.columns(3)

with col1:

    st.info("""

### Multi-Agent

Retriever

Answer

Fact Checker

Hallucination

Logger

""")

with col2:

    st.info("""

### AI

Gemini

RAG

Embeddings

ChromaDB

""")

with col3:

    st.info("""

### Evaluation

Analytics

Logs

Grounding

Evidence

""")

st.divider()

st.markdown("## System Workflow")

st.code("""

User

↓

Retriever Agent

↓

Answer Agent

↓

Fact Checker

↓

Hallucination Agent

↓

Cause Analyzer

↓

Logger

↓

Evaluation

""")