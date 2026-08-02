import streamlit as st
from components import ui, backend_interface as backend

ui.page_setup("Home")

# ---------------- HERO ----------------
st.markdown('<div class="hero-wrap">', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-badge"><span class="hero-dot"></span>System Online · Backend Connected</div>',
    unsafe_allow_html=True,
)
st.markdown('<div class="hero-title">AI Insurance Policy<br/>Decision System</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Multi-Agent Retrieval-Augmented Generation with '
    '<span class="typed">hallucination detection</span> — every answer is retrieved, verified, '
    'fact-checked, and traced back to a source clause before it reaches you.</div>',
    unsafe_allow_html=True,
)

col1, col2, _ = st.columns([1, 1, 3])
with col1:
    if st.button("Ask a Question →", use_container_width=True):
        st.switch_page("pages/1_Ask_AI.py")
with col2:
    if st.button("View Analytics", use_container_width=True, type="secondary"):
        st.switch_page("pages/2_Analytics.py")
st.markdown("</div>", unsafe_allow_html=True)

# ---------------- STATS ----------------
summary = backend.get_analytics_summary()
status = backend.get_system_status()

c1, c2, c3, c4 = st.columns(4)
with c1: ui.stat_card("Policies Indexed", str(status["num_pdfs"]))
with c2: ui.stat_card("Avg. Grounding Score", f"{summary['avg_grounding_score']}%")
with c3: ui.stat_card("Avg. Response Time", f"{summary['avg_response_time']}s")
with c4: ui.stat_card("Queries Answered", str(summary["total_queries"]))

ui.divider()

# ---------------- ARCHITECTURE / WORKFLOW ----------------
st.markdown('<span class="eyebrow">System Workflow</span>', unsafe_allow_html=True)
st.markdown("### How a question becomes a verified answer")
ui.glass_card_open()
st.markdown(
    '<div class="subtle" style="margin-bottom:4px;">Every query passes through seven agents in sequence — '
    'each one narrows uncertainty before the next takes over.</div>',
    unsafe_allow_html=True,
)
ui.pipeline_diagram()
ui.glass_card_close()

ui.divider()

# ---------------- FEATURES ----------------
st.markdown('<span class="eyebrow">Project Features</span>', unsafe_allow_html=True)
st.markdown("### Built for trust, not just answers")

features = [
    ("Grounded Retrieval", "Every claim is matched against embedded policy chunks in ChromaDB before an answer is drafted."),
    ("Fact Verification", "A dedicated Fact Checker agent independently re-examines the answer against retrieved evidence."),
    ("Hallucination Detection", "A grounding score and confidence rating flag any statement that isn't traceable to a source."),
    ("Cause Analysis", "When hallucination is detected, the Cause Analyzer explains *why* — not just *that* — it happened."),
    ("Full Audit Trail", "Every interaction is logged with retrieval scores, timings, and verification outcomes for review."),
    ("Live Evaluation", "Aggregate analytics track grounding, confidence, and response time trends over time."),
]
cols = st.columns(3)
for i, (title, desc) in enumerate(features):
    with cols[i % 3]:
        ui.glass_card_open()
        st.markdown(f"**{title}**")
        st.markdown(f'<span class="subtle" style="font-size:13.5px;">{desc}</span>', unsafe_allow_html=True)
        ui.glass_card_close()

ui.divider()

# ---------------- TECH STACK ----------------
st.markdown('<span class="eyebrow">Technology Stack</span>', unsafe_allow_html=True)
st.markdown("### Under the hood")
ui.glass_card_open()
ui.chip_row([
    "Streamlit", "LangChain", "ChromaDB", "OpenAI Embeddings",
    "RAG Pipeline", "Multi-Agent Orchestration", "Pandas", "Matplotlib",
])
ui.glass_card_close()
