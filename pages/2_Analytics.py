import streamlit as st
from components import ui, backend_interface as backend

ui.page_setup("Analytics")

st.markdown('<span class="eyebrow">Analytics</span>', unsafe_allow_html=True)
st.markdown("### Evaluation Dashboard")
st.markdown('<span class="subtle">Aggregate performance of the RAG pipeline across all logged interactions.</span>', unsafe_allow_html=True)
st.write("")

summary = backend.get_analytics_summary()

# ---------------- KPI ROW ----------------
k1, k2, k3, k4 = st.columns(4)
with k1: ui.stat_card("Documents", str(summary["documents"]))
with k2: ui.stat_card("Policies", str(summary["policies"]))
with k3: ui.stat_card("Grounding Score", f"{summary['avg_grounding_score']}%")
with k4: ui.stat_card("Retrieval Confidence", f"{round(summary['avg_retrieval_confidence']*100)}%")

k5, k6, k7, k8 = st.columns(4)
with k5: ui.stat_card("Avg. Response Time", f"{summary['avg_response_time']}s")
with k6: ui.stat_card("Hallucination Rate", f"{round(summary['hallucination_rate']*100)}%")
with k7: ui.stat_card("Grounded Answers", f"{round(summary['grounded_answers_pct']*100)}%")
with k8: ui.stat_card("Total Queries", str(summary["total_queries"]))

ui.divider()

# ---------------- REPORT CHARTS ----------------
st.markdown('<span class="eyebrow">Evaluation Reports</span>', unsafe_allow_html=True)
st.markdown("### Generated Charts")

images = backend.get_report_images()
tabs = st.tabs(list(images.keys()))
for tab, (label, path) in zip(tabs, images.items()):
    with tab:
        ui.glass_card_open()
        if path:
            st.image(path, use_container_width=True)
        else:
            st.markdown(
                f'<div style="padding:40px 0; text-align:center;" class="subtle">'
                f'<b>{label}</b> chart not found in <code>reports/</code>.<br/>'
                f'It will appear here automatically once the backend generates it.</div>',
                unsafe_allow_html=True,
            )
        ui.glass_card_close()
