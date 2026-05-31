"""
ui/pages/home.py  —  Dashboard / Upload page
"""
import streamlit as st
from utils.pdf_reader import extract_text_from_pdf
from utils.analyzer import analyze_resume
from utils.keyword_extractor import extract_keywords
from utils.scorer import compute_score


def render_home_page():
    # Hero
    st.markdown("""
    <div class="page-hero">
        <div class="hero-badge">✦ AI-Powered · Free to Use</div>
        <h1 class="hero-title">Resume <span class="accent">Analyzer</span></h1>
        <p class="hero-sub">Upload your resume + paste a job description to get an instant
        recruiter-style match report with AI improvement suggestions.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Metric strip ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1: _metric("5 Dimensions", "Scored", "📐")
    with c2: _metric("Rule-Based", "AI Suggestions", "🤖")
    with c3: _metric("Weighted", "Scoring", "⚖️")
    with c4: _metric("Instant", "Analysis", "⚡")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Upload section ────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>📋 Step 1 — Provide Inputs</div>", unsafe_allow_html=True)
    col_l, col_r = st.columns(2, gap="large")

    with col_l:
        st.markdown("<div class='input-label'>📄 Upload Resume <span class='tag'>PDF</span></div>",
                    unsafe_allow_html=True)
        uploaded = st.file_uploader("Resume", type=["pdf"], label_visibility="collapsed")
        if uploaded:
            text = extract_text_from_pdf(uploaded)
            if text:
                st.session_state.resume_text = text
                wc = len(text.split())
                st.success(f"✅ Resume loaded — {wc} words extracted")
                with st.expander("👁️ Preview extracted text"):
                    st.text_area("", text, height=180, disabled=True, label_visibility="collapsed")
            else:
                st.error("❌ Could not extract text. Use a text-based PDF (not a scan).")

    with col_r:
        st.markdown("<div class='input-label'>💼 Paste Job Description</div>", unsafe_allow_html=True)
        jd = st.text_area("JD", placeholder="Paste the full job description here…",
                          height=240, label_visibility="collapsed",
                          value=st.session_state.job_description)
        if jd != st.session_state.job_description:
            st.session_state.job_description = jd
        if jd.strip():
            st.caption(f"📝 {len(jd.split())} words · Ready")

    # ── Analyze button ────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    bc1, bc2, bc3 = st.columns([3, 2, 3])
    with bc2:
        go = st.button("🚀 Analyze Resume", use_container_width=True, type="primary")

    if go:
        if not st.session_state.resume_text:
            st.error("⚠️ Please upload a PDF resume first.")
        elif not st.session_state.job_description.strip():
            st.error("⚠️ Please paste a job description.")
        else:
            with st.spinner("🔍 Running AI analysis…"):
                results = analyze_resume(
                    st.session_state.resume_text,
                    st.session_state.job_description,
                )
                st.session_state.results = results
            st.success("✅ Analysis complete! Navigate to **📊 Analysis** or **💡 AI Suggestions**.")
            st.session_state.active_page = "📊 Analysis"
            st.rerun()


def _metric(value, label, icon):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>
    """, unsafe_allow_html=True)
