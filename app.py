import json
from pathlib import Path
import streamlit as st
from src.cleaner import CleanOptions, clean, read_csv, as_csv

st.set_page_config(page_title="AutoData Cleaner", layout="wide")
st.title("AutoData Cleaner")
st.caption("Review and transform tabular data with an explicit, reproducible cleaning plan.")
upload = st.file_uploader("Upload a CSV dataset", type=["csv"])
try:
    if upload and upload.size > 20*1024*1024: raise ValueError("Maximum upload size: 20 MB.")
    data = read_csv(upload or Path(__file__).parent / "examples" / "sample.csv")
except Exception as exc:
    st.error(f"Unable to load CSV: {exc}")
    st.stop()
with st.sidebar:
    st.header("Cleaning plan")
    strip = st.checkbox("Trim text and convert blank strings to missing", True)
    strategy = st.selectbox("Missing values", ["keep", "drop", "impute"], format_func=lambda x: {"keep":"Keep", "drop":"Drop incomplete rows", "impute":"Median / mode"}[x])
    dedup = st.checkbox("Remove duplicate rows", True)
    normalize = st.checkbox("Min-max scale all numeric columns", False)
    if normalize: st.warning("Numeric IDs are also scaled. Turn off if not desired.")
try:
    cleaned, report = clean(data, CleanOptions(strip, strategy, dedup, normalize))
except Exception as exc:
    st.error(f"Cleaning failed: {exc}")
    st.stop()
a,b,c=st.columns(3)
a.metric("Output rows", report["after"]["rows"], -report["rows_removed"])
b.metric("Missing cells", report["after"]["missing_cells"], report["after"]["missing_cells"]-report["before"]["missing_cells"])
c.metric("Duplicate rows", report["after"]["duplicate_rows"])
left,right=st.columns(2)
with left:
    st.subheader("Original data")
    st.dataframe(data.head(100), use_container_width=True)
with right:
    st.subheader("Cleaned data")
    st.dataframe(cleaned.head(100), use_container_width=True)
st.download_button("Export cleaned CSV", as_csv(cleaned), "cleaned.csv", "text/csv")
st.download_button("Export audit JSON", json.dumps(report, indent=2), "cleaning_report.json", "application/json")
