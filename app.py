"""
AI Resume Analyzer — app.py
Entry point for Streamlit Cloud deployment.

Run locally:  streamlit run app.py
Deploy:       Push to GitHub → connect on share.streamlit.io
              Add ANTHROPIC_API_KEY in App Settings → Secrets
"""

import streamlit as st

# ── Must be the very first Streamlit call ─────────────────────────────────────
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Inject custom CSS ─────────────────────────────────────────────────────────
import pathlib
css_path = pathlib.Path(__file__).parent / "ui" / "style.css"
st.markdown(f"<style>{css_path.read_text(encoding="utf-8")}</style>", unsafe_allow_html=True)

# ── Session state — initialise once per session ───────────────────────────────
_DEFAULTS = {
    "active_page":    "🏠 Dashboard",
    "resume_text":    "",
    "job_description": "",
    "results":        None,
}
for key, default in _DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Page imports (deferred so CSS is injected first) ─────────────────────────
from ui.sidebar            import render_sidebar
from ui.pages.home         import render_home_page
from ui.pages.analysis     import render_analysis_page
from ui.pages.suggestions  import render_suggestions_page
from ui.pages.architecture import render_architecture_page

# ── Sidebar navigation ────────────────────────────────────────────────────────
active = render_sidebar()

# ── Page router ───────────────────────────────────────────────────────────────
PAGES = {
    "🏠 Dashboard":      render_home_page,
    "📊 Analysis":       render_analysis_page,
    "💡 AI Suggestions": render_suggestions_page,
    "🏗️ Architecture":   render_architecture_page,
}

render_fn = PAGES.get(active, render_home_page)
render_fn()
