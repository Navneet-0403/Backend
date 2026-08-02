import time
import re
import streamlit as st
from components import ui, backend_interface as backend

ui.page_setup("Ask AI")

st.markdown('<span class="eyebrow">Ask AI</span>', unsafe_allow_html=True)
st.markdown("### Ask a question about your policy")
st.markdown(
    '<span class="subtle">Your question is routed through the retriever, answer, fact-checker, and '
    'hallucination-detection agents before a response is returned.</span>',
    unsafe_allow_html=True,
)
st.write("")

question = st.text_area(
    "Question",
    placeholder="e.g. Does my policy cover water damage from a burst pipe?",
    label_visibility="collapsed",
    height=100,
)
ask_col, _ = st.columns([1, 4])
with ask_col:
    ask_clicked = st.button("Ask AI", use_container_width=True)

if ask_clicked and question.strip():
    stages = [
        "Retriever Agent — searching policy database...",
        "Answer Agent — drafting response...",
        "Fact Checker Agent — verifying claims...",
        "Hallucination Agent — scoring grounding...",
        "Cause Analyzer — finalizing report...",
    ]
    with st.status("Running multi-agent pipeline...", expanded=True) as status_box:
        for stage in stages:
            st.write(stage)
            time.sleep(0.25)
        t0 = time.time()
        result = backend.run_pipeline(question.strip())
        elapsed = round(result.get("_response_time", time.time() - t0), 2)
        status_box.update(label="Pipeline complete", state="complete", expanded=False)

    st.session_state["last_result"] = result
    st.session_state["last_elapsed"] = elapsed
    st.session_state["last_question"] = question.strip()

result = st.session_state.get("last_result")
if result:
    hr = result["hallucination_report"]
    elapsed = st.session_state.get("last_elapsed", 2.1)

    ui.divider()

    # ---------------- ANSWER ----------------
    st.markdown('<span class="eyebrow">Answer</span>', unsafe_allow_html=True)
    ui.glass_card_open()
    st.markdown(f"**Q: {result['question']}**")
    st.write("")
    st.markdown(result["answer"])
    ui.glass_card_close()

    # ---------------- RETRIEVAL + FACT CHECK ----------------
    col_left, col_right = st.columns(2)

    with col_left:
        ui.glass_card_open()
        st.markdown("**Retrieval Confidence**")
        ui.confidence_bar(result["retrieval_score"])
        st.markdown(
            f'<div style="margin-top:8px;">{ui.status_badge_for(result["retrieval_status"])}</div>',
            unsafe_allow_html=True,
        )
        ui.glass_card_close()

    with col_right:
        ui.glass_card_open()
        st.markdown("**Fact Check**")
        st.markdown(ui.status_badge_for(result["verification"]), unsafe_allow_html=True)
        st.markdown(
            f'<div class="subtle" style="font-size:13.5px; margin-top:10px;">{result["fact_explanation"]}</div>',
            unsafe_allow_html=True,
        )
        ui.glass_card_close()

    # ---------------- HALLUCINATION REPORT ----------------
    st.markdown('<span class="eyebrow">Hallucination Report</span>', unsafe_allow_html=True)
    ui.glass_card_open()
    g1, g2 = st.columns([1, 2])
    with g1:
        ui.radial_gauge(hr["grounding_score"], "Grounding Score")
    with g2:
        st.markdown(ui.status_badge_for(hr["status"]), unsafe_allow_html=True)
        st.write("")
        r1, r2, r3 = st.columns(3)
        with r1:
            st.markdown('<span class="subtle" style="font-size:12px;">CONFIDENCE</span>', unsafe_allow_html=True)
            st.markdown(f"**{hr['confidence']}**")
        with r2:
            st.markdown('<span class="subtle" style="font-size:12px;">EVIDENCE FOUND</span>', unsafe_allow_html=True)
            st.markdown(f"**{'Yes' if hr['evidence_found'] else 'No'}**")
        with r3:
            st.markdown('<span class="subtle" style="font-size:12px;">HALLUCINATION</span>', unsafe_allow_html=True)
            st.markdown(f"**{'Yes' if hr['hallucination'] else 'No'}**")
    st.write("")
    st.markdown(f'<div style="font-size:13.5px;"><b>Explanation:</b> <span class="subtle">{hr["explanation"]}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:13.5px; margin-top:6px;"><b>Cause:</b> <span class="subtle">{hr["cause"]}</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-size:13.5px; margin-top:6px;"><b>Reason:</b> <span class="subtle">{hr["reason"]}</span></div>', unsafe_allow_html=True)
    ui.glass_card_close()

    # ---------------- SUPPORTING EVIDENCE ----------------
    st.markdown('<span class="eyebrow">Supporting Evidence</span>', unsafe_allow_html=True)
    query_terms = [w for w in re.findall(r"\w+", result["question"].lower()) if len(w) > 3]

    for i, doc in enumerate(result["documents"]):
        content = doc["page_content"]
        highlighted = content
        for term in set(query_terms):
            highlighted = re.sub(
                f"(?i)({re.escape(term)})", r"<mark style='background:rgba(34,211,238,0.25); color:inherit; border-radius:3px; padding:0 2px;'>\1</mark>", highlighted
            )
        with st.expander(f"{doc['source_file']} — Page {doc['page']} · Similarity {doc['similarity']:.2f}"):
            st.markdown(
                f'<div style="font-size:13.5px; line-height:1.7;">{highlighted}</div>',
                unsafe_allow_html=True,
            )

    # ---------------- SYSTEM PERFORMANCE ----------------
    st.markdown('<span class="eyebrow">System Performance</span>', unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    with p1: ui.stat_card("Response Time", f"{elapsed}s")
    with p2: ui.stat_card("Documents Retrieved", str(len(result["documents"])))
    with p3: ui.stat_card("Policies Used", str(len(set(d["source_file"] for d in result["documents"]))))

    # ---------------- FINAL SUMMARY ----------------
    st.markdown('<span class="eyebrow">Final Summary</span>', unsafe_allow_html=True)
    ui.glass_card_open()
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown('<span class="subtle" style="font-size:12px;">GROUNDING SCORE</span>', unsafe_allow_html=True)
        st.markdown(f"### {hr['grounding_score']}")
    with s2:
        st.markdown('<span class="subtle" style="font-size:12px;">RETRIEVAL CONFIDENCE</span>', unsafe_allow_html=True)
        st.markdown(f"### {round(result['retrieval_score']*100)}%")
    with s3:
        st.markdown('<span class="subtle" style="font-size:12px;">FINAL DECISION</span>', unsafe_allow_html=True)
        st.markdown(ui.status_badge_for(hr["status"]), unsafe_allow_html=True)
    with s4:
        st.markdown('<span class="subtle" style="font-size:12px;">HALLUCINATION</span>', unsafe_allow_html=True)
        st.markdown(ui.status_badge_for("Detected" if hr["hallucination"] else "None"), unsafe_allow_html=True)
    ui.glass_card_close()

elif ask_clicked:
    st.warning("Enter a question first.")
