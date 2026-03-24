"""Search page – direct hybrid semantic + keyword search."""
import streamlit as st

st.set_page_config(page_title="Search", page_icon="🔍", layout="wide")
st.title("🔍 Search Knowledge Base")

query = st.text_input("Search query", placeholder="e.g. attention mechanism transformer")
col1, col2 = st.columns([2, 1])
tag_filter = col1.text_input("Tag filter (optional)")
top_k = col2.slider("Results", min_value=1, max_value=20, value=5)

if st.button("Search", disabled=not query):
    from core.hybrid_search import hybrid_search
    with st.spinner("Searching…"):
        try:
            results = hybrid_search(query, top_k=top_k, tag_filter=tag_filter or None)
            if not results:
                st.info("No results found.")
            for i, chunk in enumerate(results, 1):
                meta = chunk.get("metadata", {})
                title = meta.get("title", "Unknown")
                score = chunk.get("score", 0)
                with st.expander(f"[{i}] **{title}** — score: {score:.3f}"):
                    st.markdown(chunk["content"])
                    st.caption(f"Source: {meta.get('source_path', '')} | Tags: {meta.get('tags', '')}")
        except Exception as e:
            st.error(f"Search error: {e}")
