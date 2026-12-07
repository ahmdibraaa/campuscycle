import streamlit as st

CSS = """
<style>
:root { --cc:#0f766e; --cc-soft:#ecfdf5; }
.block-container { padding-top: 2rem; max-width: 1200px; }
.hero { background: linear-gradient(135deg,#0f766e,#14b8a6); color:#fff; padding:2rem 2.2rem; border-radius:18px; margin-bottom:1.2rem; }
.hero h1 { color:#fff; margin:0 0 .3rem 0; } .hero p { margin:0; opacity:.92; font-size:1.05rem; }
.ph { aspect-ratio:4/3; width 100%; margin-bottom:1rem; display:flex; align-items:center; justify-content:center; font-size:3rem; background:var(--cc-soft); border-radius:10px; }
[data-testid="stImage"] img { aspect-ratio:4/3; object-fit:cover; border-radius:10px; }
.badge { display:inline-block; padding:2px 10px; border-radius:999px; background:var(--cc-soft); color:var(--cc); font-size:.78rem; font-weight:600; }
[data-testid="stVerticalBlockBorderWrapper"] { border-radius:14px; }
.stButton>button { border-radius:10px; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)
