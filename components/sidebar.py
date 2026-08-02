import streamlit as st


def sidebar():

    with st.sidebar:

        st.image("assets/logo.png", width=80)

        st.title("AI Insurance")

        st.caption("Multi-Agent RAG")

        st.divider()

        st.success("Backend Status")

        st.info("Online")

        st.metric("Policies", "5")

        st.metric("Agents", "5")

        st.metric("Vector DB", "Ready")

        st.divider()

        st.caption("Final Year Project")