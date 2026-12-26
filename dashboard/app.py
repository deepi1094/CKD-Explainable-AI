"""Streamlit host for the dashboard.

The interface is a self-contained page built from `web/` into `dashboard/static/index.html`.
It scores people in the browser, so this app only has to show it.
"""

from pathlib import Path

import streamlit as st

PAGE = Path(__file__).parent / "static" / "index.html"

FULL_WINDOW = """
<style>
  [data-testid="stHeader"], [data-testid="stToolbar"], footer { display: none; }
  [data-testid="stMainBlockContainer"] { padding: 0; max-width: none; }
  [data-testid="stVerticalBlock"] { gap: 0; }
  [data-testid="stAppViewContainer"], [data-testid="stMain"] { overflow: hidden; }
  iframe { display: block; width: 100vw; height: 100dvh !important; border: 0; }
</style>
"""

st.set_page_config(page_title="CKD Explainable AI", layout="wide")

if PAGE.exists():
    st.markdown(FULL_WINDOW, unsafe_allow_html=True)
    st.iframe(PAGE, height=900)
else:
    st.error("The dashboard has not been built. Run `npm ci && npm run build` inside `web/`.")
