"""Manage page – browse, filter, and delete documents."""
import json
import streamlit as st

st.set_page_config(page_title="Manage", page_icon="🗂", layout="wide")
st.title("🗂 Knowledge Management")

from core.metadata_store import get_meta

meta = get_meta()

# Filters
col1, col2 = st.columns([2, 1])
tag_filter = col1.text_input("Filter by tag", placeholder="e.g. RAG")
limit = col2.number_input("Max results", min_value=5, max_value=200, value=50)

docs = meta.list_documents(tag=tag_filter or None, limit=limit)
st.caption(f"Showing {len(docs)} document(s)")

if not docs:
    st.info("No documents found.")
else:
    for doc in docs:
        tags = json.loads(doc.get("tags", "[]"))
        with st.expander(f"**{doc['title']}** — {doc['chunk_count']} chunks | {doc['created_at'][:10]}"):
            st.write(f"**ID:** `{doc['id']}`")
            st.write(f"**Source:** {doc['source_type']} — `{doc.get('source_path', '')}`")
            st.write(f"**Tags:** {', '.join(tags) if tags else '—'}")
            st.write(f"**Characters:** {doc.get('char_count', 0):,}")

            if st.button(f"🗑 Delete", key=f"del_{doc['id']}"):
                try:
                    from core.vector_store import get_store
                    get_store().delete_by_document(doc["id"])
                    meta.delete_document(doc["id"])
                    st.success("Deleted.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")
