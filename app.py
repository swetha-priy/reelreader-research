"""Streamlit entry point for the Reelreader research demo."""
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Reelreader Research", layout="wide")
st.title("Reelreader Research")
analyzer, audit, experiment = st.tabs(["Review analyzer", "Multilingual audit", "IMDb experiment"])

with analyzer:
    # Serve the same bundled JS and CSS as the original multilingual demo.
    show_analyzer = components.declare_component("review_analyzer", path=str(ROOT / "web"))
    show_analyzer(key="reelreader")

with audit:
    st.markdown((ROOT / "Preview_Audit.md").read_text(encoding="utf-8"))

with experiment:
    st.header("TF-IDF versus a 64-unit LSTM")
    st.write("Both classifiers use the same 8,000 English IMDb training reviews. The LSTM uses 2,000 validation reviews for early stopping. The experiment evaluates both systems on the held-out IMDb test partition.")
    results = ROOT / "outputs" / "research_results.json"
    if results.exists():
        st.json(json.loads(results.read_text(encoding="utf-8")))
    else:
        st.info("Held-out results are pending. Run the experiment locally and add outputs/research_results.json to show measured scores here.")
    st.code("python -m pip install -r requirements-research.txt\npython research.py", language="bash")
