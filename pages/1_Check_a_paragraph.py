"""
pages/1_Check_a_paragraph.py — Streamlit shows any file in pages/ as an extra
page in the sidebar. Paste a paragraph, get a verdict for every sentence.
"""
import streamlit as st

import config
from src.paragraph import (ICONS, MAX_SENTENCES, check_paragraph, split_sentences,
                           summarise, to_csv)
from src.vectorstore import get_collection

st.set_page_config(page_title="Check a paragraph", page_icon="📄", layout="wide")


def safe(text: str) -> str:
    """Streamlit treats $...$ as maths, so escape dollar signs."""
    return text.replace("$", r"\$")


st.title("📄 Check a paragraph")
st.write("Paste a paragraph or a few bullet points. Every sentence is checked against "
         "your documents and gets its own verdict.")

if get_collection().count() == 0:
    st.warning("The index is empty. Go to the main page and click 'Rebuild index' first.")
    st.stop()

text = st.text_area(
    "Text to check",
    height=200,
    placeholder="Expense reports must be submitted within 30 days. Employees get free lunch. "
                "Lost devices must be reported within 24 hours.",
)

n_sentences = min(len(split_sentences(text)), MAX_SENTENCES)
if n_sentences:
    st.caption(f"{n_sentences} sentence(s) found. Expect roughly {n_sentences * 15} seconds "
               f"(the checker reads {MAX_SENTENCES} sentences at most per run).")

if st.button("Check every sentence", type="primary", disabled=not text.strip()):
    bar = st.progress(0.0, text="Starting...")
    st.session_state["paragraph_results"] = check_paragraph(
        text, progress=lambda done, total: bar.progress(done / total, text=f"Checked {done} of {total}")
    )
    bar.empty()

results = st.session_state.get("paragraph_results")
if results:
    counts = summarise(results)
    cols = st.columns(4)
    cols[0].metric("✅ Supported", counts["SUPPORTED"])
    cols[1].metric("❌ Contradicted", counts["CONTRADICTED"])
    cols[2].metric("❓ Not mentioned", counts["NOT_MENTIONED"])
    cols[3].metric("➖ Skipped", counts["SKIPPED"] + counts["ERROR"])

    st.divider()
    for r in results:
        st.markdown(f"{ICONS[r['verdict']]} **{safe(r['sentence'])}**")
        if r["verdict"] != "SKIPPED":
            with st.expander(f"{r['verdict']}: details"):
                st.write(safe(r["reasoning"]))
                if r["evidence"]:
                    ev = r["evidence"]
                    st.caption(f"📎 {ev['source']}, page {ev['page']}")
                    st.info(safe(f"“{r['quote']}”"))
                    if not r["quote_verified"]:
                        st.caption("⚠️ Quote not found word-for-word. Check the page manually.")

    st.download_button("⬇️ Download report (CSV)", to_csv(results).encode("utf-8-sig"),
                       file_name="paragraph_report.csv", mime="text/csv")
    st.caption("A ❓ means 'the documents don't say', not 'false'. "
               "Always check important claims in the original document.")