"""Ingest page – add PDFs, URLs, or plain text."""
import streamlit as st

st.set_page_config(page_title="Ingest", page_icon="📥", layout="wide")
st.title("📥 Add Knowledge")

tab_file, tab_url, tab_text = st.tabs(["📄 File", "🌐 URL", "✏️ Text"])

# ── File upload ────────────────────────────────────────────────────────────
with tab_file:
    uploaded = st.file_uploader(
        "Upload PDF, TXT, or Markdown",
        type=["pdf", "txt", "md", "markdown"],
        accept_multiple_files=True,
    )
    title_file = st.text_input("Title (optional – defaults to filename)", key="title_file")
    tags_file = st.text_input("Tags (comma-separated)", key="tags_file")

    if st.button("Ingest files", disabled=not uploaded):
        import tempfile, os
        from pathlib import Path
        from ingest.ingester import ingest_file

        tags = [t.strip() for t in tags_file.split(",") if t.strip()]
        progress = st.progress(0)
        for i, uf in enumerate(uploaded):
            with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uf.name).suffix) as tmp:
                tmp.write(uf.read())
                tmp_path = tmp.name
            try:
                doc_id = ingest_file(
                    tmp_path,
                    title=title_file or uf.name,
                    tags=tags,
                )
                st.success(f"✅ {uf.name} → `{doc_id[:8]}…`")
            except Exception as e:
                st.error(f"❌ {uf.name}: {e}")
            finally:
                os.unlink(tmp_path)
            progress.progress((i + 1) / len(uploaded))

# ── URL ────────────────────────────────────────────────────────────────────
with tab_url:
    url_input = st.text_input("URL", placeholder="https://arxiv.org/abs/xxxx.xxxxx")
    title_url = st.text_input("Title (optional)", key="title_url")
    tags_url = st.text_input("Tags (comma-separated)", key="tags_url")

    if st.button("Ingest URL", disabled=not url_input):
        from ingest.ingester import ingest_url
        tags = [t.strip() for t in tags_url.split(",") if t.strip()]
        with st.spinner("Fetching and indexing…"):
            try:
                doc_id = ingest_url(url_input, title=title_url or None, tags=tags)
                st.success(f"✅ Stored as `{doc_id[:8]}…`")
            except Exception as e:
                st.error(f"❌ {e}")

# ── Plain text ─────────────────────────────────────────────────────────────
with tab_text:
    text_input = st.text_area("Paste text content", height=250)
    title_text = st.text_input("Title", key="title_text")
    tags_text = st.text_input("Tags (comma-separated)", key="tags_text")

    if st.button("Ingest text", disabled=not (text_input and title_text)):
        from ingest.ingester import ingest_text
        tags = [t.strip() for t in tags_text.split(",") if t.strip()]
        try:
            doc_id = ingest_text(text_input, title_text, tags=tags)
            st.success(f"✅ Stored as `{doc_id[:8]}…`")
        except Exception as e:
            st.error(f"❌ {e}")
