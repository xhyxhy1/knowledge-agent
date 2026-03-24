"""Streamlit multi-page app entry point."""
import streamlit as st

st.set_page_config(
    page_title="Knowledge Base Agent",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.title("📚 Personal Knowledge Base")
st.markdown(
    """
    Welcome! Use the sidebar to navigate:

    - **💬 Chat** – Ask questions answered from your knowledge base
    - **📥 Ingest** – Add PDFs, URLs, or text snippets
    - **🗂 Manage** – Browse, tag, and delete documents
    - **🔍 Search** – Direct semantic + keyword search
    """
)

# Quick stats
try:
    from core.metadata_store import get_meta
    from core.vector_store import get_store
    meta = get_meta()
    store = get_store()
    col1, col2 = st.columns(2)
    col1.metric("Documents", meta.count_documents())
    col2.metric("Chunks (vectors)", store.count())
except Exception as e:
    st.info(f"Stats unavailable: {e}")
