import streamlit as st
from components import ui, backend_interface as backend

ui.page_setup("Logs")

st.markdown('<span class="eyebrow">Logs</span>', unsafe_allow_html=True)
st.markdown("### Interaction History")
st.markdown('<span class="subtle">Every query logged by the system, with retrieval and hallucination metrics.</span>', unsafe_allow_html=True)
st.write("")

df = backend.load_logs()

f1, f2, f3 = st.columns([2, 1, 1])
with f1:
    search = st.text_input("Search questions", placeholder="Search by keyword...")
with f2:
    conf_options = ["All"] + sorted(df["Confidence"].dropna().unique().tolist()) if "Confidence" in df.columns else ["All"]
    conf_filter = st.selectbox("Confidence", conf_options)
with f3:
    status_options = ["All"] + sorted(df["Hallucination Status"].dropna().unique().tolist()) if "Hallucination Status" in df.columns else ["All"]
    status_filter = st.selectbox("Hallucination Status", status_options)

filtered = df.copy()
if search and "Question" in filtered.columns:
    filtered = filtered[filtered["Question"].str.contains(search, case=False, na=False)]
if conf_filter != "All" and "Confidence" in filtered.columns:
    filtered = filtered[filtered["Confidence"] == conf_filter]
if status_filter != "All" and "Hallucination Status" in filtered.columns:
    filtered = filtered[filtered["Hallucination Status"] == status_filter]

st.write("")
m1, m2, m3 = st.columns(3)
with m1: ui.stat_card("Total Rows", str(len(df)))
with m2: ui.stat_card("Filtered Rows", str(len(filtered)))
with m3:
    if "Hallucination Status" in filtered.columns and len(filtered):
        rate = round((filtered["Hallucination Status"] == "HALLUCINATED").mean() * 100)
    else:
        rate = 0
    ui.stat_card("Hallucination Rate", f"{rate}%")

st.write("")
st.dataframe(filtered, use_container_width=True, height=440)

st.download_button(
    "Download CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="interactions_filtered.csv",
    mime="text/csv",
)
