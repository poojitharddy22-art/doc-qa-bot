"""
app.py — Stage 7: a web interface for the document bot.

Run it with:   streamlit run app.py
"""
from pathlib import Path

import streamlit as st

import config
from src.chunker import chunk_pages
from src.checker import ICONS, check_statement
from src.loader import load_all_pdfs
from src.rag import answer_question
from src.vectorstore import build_index, get_collection


def safe(text: str) -> str:
    """Streamlit treats $...$ as maths, which garbles amounts like $25 and $40."""
    return text.replace("$", "\\$")


st.set_page_config(page_title="Policy Q&A and Statement Checker", page_icon="📄")
st.title("📄 Policy Q&A + Statement Checker")
st.caption("Answers come only from your documents, and always show where they came from.")

# ---------------- Sidebar: manage the documents ----------------
with st.sidebar:
    st.header("Documents")
    for pdf in sorted(config.DOCS_DIR.glob("*.pdf")):
        st.write(f"📄 {pdf.name}")

    uploaded = st.file_uploader("Add a PDF", type="pdf")
    if uploaded is not None:
        # Path(...).name keeps only the file name (no folder tricks).
        (config.DOCS_DIR / Path(uploaded.name).name).write_bytes(uploaded.getbuffer())
        st.success(f"Saved {uploaded.name}. Now click 'Rebuild index'.")

    if st.button("Rebuild index"):
        with st.spinner("Reading, chunking and embedding the documents..."):
            total = build_index(chunk_pages(load_all_pdfs()))
        st.success(f"Indexed {total} chunks.")

    st.caption(f"Indexed chunks: {get_collection().count()}")
    st.caption(f"LLM: {config.LLM_PROVIDER}")

# ---------------- Main area: two tools ----------------
tab_ask, tab_check = st.tabs(["💬 Ask a question", "✅ Check a statement"])

with tab_ask:
    question = st.text_input("Your question", placeholder="How many vacation days do I get?")
    if st.button("Ask", type="primary") and question.strip():
        with st.spinner("Searching the documents and writing an answer..."):
            result = answer_question(question.strip())
        st.subheader("Answer")
        st.write(safe(result["answer"]))
        for hit in result["sources"]:
            with st.expander(f"📎 {hit['source']}, page {hit['page']}  (match {hit['score']:.2f})"):
                st.write(safe(hit["text"]))

with tab_check:
    statement = st.text_area(
        "Statement to check",
        placeholder="Original receipts are required for all expenses over $100.",
        height=100,
    )
    if st.button("Check statement", type="primary") and statement.strip():
        with st.spinner("Comparing the statement with the documents..."):
            result = check_statement(statement.strip())

        verdict = result["verdict"]
        label = f"{ICONS[verdict]} {verdict.replace('_', ' ').title()}"
        if verdict == "SUPPORTED":
            st.success(label)
        elif verdict == "NOT_MENTIONED":
            st.warning(label)
        else:                                   # CONTRADICTED or ERROR
            st.error(label)

        st.write(safe(result["reasoning"]))

        if result["evidence"]:
            evidence = result["evidence"]
            st.markdown(f"**📎 {evidence['source']}, page {evidence['page']}**")
            st.info(f"“{safe(result['quote'])}”")
            if result["quote_verified"]:
                st.caption("✔ Quote found word-for-word in the document.")
            else:
                st.caption("⚠️ Quote not found word-for-word. Please read the passage below.")
            with st.expander("Show the full passage"):
                st.write(safe(evidence["text"]))