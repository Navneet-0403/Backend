"""
components/ui.py
==================
Reusable, styled UI building blocks used across every page so the app
stays visually consistent without duplicating HTML in each file.
"""

import os
import streamlit as st
from components import backend_interface as backend

CSS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "styles", "custom.css")


def inject_css():
    with open(CSS_PATH, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def page_setup(page_title: str):
    st.set_page_config(
        page_title=f"{page_title} · AI Insurance Decision System",
        page_icon="◆",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()
    render_sidebar()


def confidence_bucket(score: float) -> str:
    """score expected 0-1 for retrieval confidence."""
    if score >= 0.75:
        return "high"
    if score >= 0.5:
        return "med"
    return "low"


def badge(text: str, kind: str = "blue") -> str:
    return f'<span class="badge badge-{kind}">{text}</span>'


def status_badge_for(status: str) -> str:
    """
    Maps the backend's exact status vocabulary to a badge color.
    Checked in this order (negatives first) so e.g. "NOT SUPPORTED" never
    matches the "SUPPORTED" keyword, and "PARTIALLY GROUNDED" never
    matches "GROUNDED".
    """
    s = status.upper()
    negative = ["NOT SUPPORTED", "NOT VERIFIED", "HALLUCINATED", "LOW"]
    warning = ["PARTIALLY", "MEDIUM"]
    positive = ["SUPPORTED", "GROUNDED", "VERIFIED", "STRONG", "HIGH"]
    if any(k in s for k in negative):
        return badge(status, "red")
    if any(k in s for k in warning):
        return badge(status, "amber")
    if any(k in s for k in positive):
        return badge(status, "green")
    return badge(status, "blue")


def glass_card_open(extra_class: str = ""):
    st.markdown(f'<div class="glass-card {extra_class}">', unsafe_allow_html=True)


def glass_card_close():
    st.markdown("</div>", unsafe_allow_html=True)


def stat_card(label: str, value: str):
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-value">{value}</div>
            <div class="stat-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def confidence_bar(score: float, label: str = "Retrieval Confidence"):
    """score is 0-1"""
    bucket = confidence_bucket(score)
    fill_class = {"high": "conf-fill-high", "med": "conf-fill-med", "low": "conf-fill-low"}[bucket]
    pct = round(score * 100)
    st.markdown(
        f"""
        <div style="display:flex; justify-content:space-between; font-size:13px; color:var(--text-secondary); font-weight:600;">
            <span>{label}</span><span>{pct}%</span>
        </div>
        <div class="conf-track"><div class="conf-fill {fill_class}" style="width:{pct}%;"></div></div>
        """,
        unsafe_allow_html=True,
    )


def radial_gauge(score: int, label: str = "Grounding Score", size: int = 150):
    """score is 0-100. Signature visual element for the hallucination report."""
    score = max(0, min(100, score))
    radius = 52
    circumference = 2 * 3.14159265 * radius
    offset = circumference * (1 - score / 100)
    color = "#34D399" if score >= 80 else "#FBBF24" if score >= 55 else "#F87171"
    st.markdown(
        f"""
        <div class="gauge-wrap">
            <svg width="{size}" height="{size}" viewBox="0 0 130 130">
                <circle cx="65" cy="65" r="{radius}" fill="none" stroke="rgba(255,255,255,0.07)" stroke-width="10"/>
                <circle cx="65" cy="65" r="{radius}" fill="none" stroke="{color}" stroke-width="10"
                    stroke-linecap="round" stroke-dasharray="{circumference:.1f}" stroke-dashoffset="{offset:.1f}"
                    transform="rotate(-90 65 65)" style="transition: stroke-dashoffset 0.8s ease;"/>
                <text x="65" y="72" text-anchor="middle" class="gauge-value" font-family="Inter, sans-serif">{score}</text>
            </svg>
            <div class="stat-label" style="margin-top:-6px;">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def pipeline_diagram():
    """The signature animated agent-pipeline visualization."""
    nodes = [
        ("US", "User Query"),
        ("RA", "Retriever Agent"),
        ("AA", "Answer Agent"),
        ("FC", "Fact Checker"),
        ("HA", "Hallucination Agent"),
        ("CA", "Cause Analyzer"),
        ("LG", "Logger"),
    ]
    html = '<div class="pipeline-rail">'
    for i, (icon, label) in enumerate(nodes):
        html += f'<div class="pipeline-node"><div class="pipeline-icon">{icon}</div><div class="pipeline-label">{label}</div></div>'
        if i < len(nodes) - 1:
            html += '<div class="pipeline-connector"></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def chip_row(items):
    html = "".join(f'<span class="chip">{item}</span>' for item in items)
    st.markdown(html, unsafe_allow_html=True)


def divider():
    st.markdown('<hr class="hr-fade"/>', unsafe_allow_html=True)


def render_sidebar():
    status = backend.get_system_status()
    with st.sidebar:
        st.markdown(
            """
            <div style="display:flex; align-items:center; gap:10px; padding:6px 0 18px 0;">
                <div style="width:38px;height:38px;border-radius:11px;
                    background:linear-gradient(135deg, var(--blue), var(--purple));
                    display:flex;align-items:center;justify-content:center;
                    font-weight:800; color:white; font-size:16px;">AI</div>
                <div>
                    <div style="font-weight:800; font-size:14.5px; line-height:1.2;">Insurance Decision</div>
                    <div style="font-size:11.5px; color:var(--text-secondary);">Multi-Agent RAG System</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.page_link("app.py", label="Home", icon=":material/home:")
        st.page_link("pages/1_Ask_AI.py", label="Ask AI", icon=":material/psychology:")
        st.page_link("pages/2_Analytics.py", label="Analytics", icon=":material/monitoring:")
        st.page_link("pages/3_Logs.py", label="Logs", icon=":material/list_alt:")
        st.page_link("pages/4_About.py", label="About", icon=":material/info:")

        divider()

        st.markdown('<span class="eyebrow">System Status</span>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="glass-card glass-card-flat" style="padding:14px 16px; margin-bottom:14px;">
                <div style="display:flex; justify-content:space-between; margin-bottom:9px; font-size:13px;">
                    <span class="subtle">Database</span>{badge(status['db_status'], 'green')}
                </div>
                <div style="display:flex; justify-content:space-between; margin-bottom:9px; font-size:13px;">
                    <span class="subtle">Model</span><span style="font-weight:600;">{status['model']}</span>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:13px;">
                    <span class="subtle">PDFs Indexed</span><span style="font-weight:600;">{status['num_pdfs']}</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        divider()

        st.markdown('<span class="eyebrow">Document Ingestion</span>', unsafe_allow_html=True)
        uploaded = st.file_uploader("Upload policy PDFs", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed")
        if st.button("Rebuild Database", use_container_width=True):
            if uploaded:
                progress = st.progress(0, text="Indexing documents...")
                import time as _t
                for pct in (25, 55, 80, 100):
                    _t.sleep(0.15)
                    progress.progress(pct, text="Indexing documents..." if pct < 100 else "Done")
                result = backend.upload_and_rebuild(uploaded)
                st.toast(result["message"], icon=":material/check_circle:")
            else:
                st.warning("Upload at least one PDF first.")

        divider()
        st.markdown(
            '<div style="font-size:11.5px; color:var(--text-muted); line-height:1.6;">'
            'AI Insurance Policy Decision System<br/>Multi-Agent RAG · v1.0'
            '</div>',
            unsafe_allow_html=True,
        )
