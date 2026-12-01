import json
from pathlib import Path
import streamlit as st


@st.cache_data
def load_json_data(filepath: str) -> list[dict]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {filepath}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)
