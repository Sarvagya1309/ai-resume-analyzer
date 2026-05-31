"""
ui/sidebar.py  —  Sidebar navigation + branding
"""
import streamlit as st


NAV_ITEMS = [
    ("🏠 Dashboard",      "Upload & analyze your resume"),
    ("📊 Analysis",       "Detailed score breakdown"),
    ("💡 AI Suggestions", "Rule-based improvement tips"),
    ("🏗️ Architecture",   "How this system works"),
]


def render_sidebar() -> str:
    with st.sidebar:
        # Brand
        st.markdown("""
        <div class="sb-brand">
            <div class="sb-logo">🎯</div>
            <div>
                <div class="sb-title">ResumeAI</div>
                <div class="sb-sub">Recruiter Dashboard</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)

        # Nav
        st.markdown("<div class='sb-section-label'>NAVIGATION</div>", unsafe_allow_html=True)
        for label, hint in NAV_ITEMS:
            active = st.session_state.active_page == label
            css = "sb-nav-item sb-nav-active" if active else "sb-nav-item"
            if st.button(label, key=f"nav_{label}", use_container_width=True,
                         help=hint, type="secondary"):
                st.session_state.active_page = label
                st.rerun()

        st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)

        # Status panel
        st.markdown("<div class='sb-section-label'>SESSION STATUS</div>", unsafe_allow_html=True)
        has_resume = bool(st.session_state.resume_text)
        has_jd     = bool(st.session_state.job_description)
        has_result = st.session_state.results is not None

        def status_dot(ok): return "🟢" if ok else "🔴"
        st.markdown(f"""
        <div class="sb-status">
            <div class="sb-status-row">{status_dot(has_resume)} Resume uploaded</div>
            <div class="sb-status-row">{status_dot(has_jd)} Job description</div>
            <div class="sb-status-row">{status_dot(has_result)} Analysis complete</div>
        </div>
        """, unsafe_allow_html=True)

        if has_result:
            score = st.session_state.results.get("match_percentage", 0)
            color = "#22c55e" if score >= 75 else "#f59e0b" if score >= 50 else "#ef4444"
            st.markdown(f"""
            <div class="sb-score-badge" style="border-color:{color}; color:{color};">
                Match Score: <strong>{score}/100</strong>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<div class='sb-divider'></div>", unsafe_allow_html=True)
        st.markdown("<div class='sb-footer'>Powered by Claude AI</div>", unsafe_allow_html=True)

    return st.session_state.active_page
