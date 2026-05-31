"""
ui/pages/suggestions.py  —  AI Suggestions page (rule-based)
"""
import streamlit as st
from utils.suggestions import generate_suggestions


CATEGORIES = [
    ("technical_skills", "🔧 Missing Technical Skills",
     "Skills & tools the JD requires that are absent from your resume"),
    ("summary",          "📝 Professional Summary",
     "How your opening summary reads to a recruiter"),
    ("achievements",     "📈 Quantified Achievements",
     "Are your results backed by numbers and impact verbs?"),
    ("project_wording",  "🚀 Project Descriptions",
     "How clearly and compellingly your projects are written"),
    ("formatting",       "🎨 Formatting & ATS",
     "Structural issues that could hurt ATS parsing or recruiter readability"),
]

PRIORITY = {
    "technical_skills": ("HIGH",  "#ef4444"),
    "summary":          ("MEDIUM","#f59e0b"),
    "achievements":     ("HIGH",  "#ef4444"),
    "project_wording":  ("MEDIUM","#f59e0b"),
    "formatting":       ("LOW",   "#6c63ff"),
}


def render_suggestions_page():
    st.markdown("""
    <div class="page-hero" style="padding-bottom:1.5rem;">
        <h2 class="page-title">💡 AI Improvement Suggestions</h2>
        <p class="hero-sub">Rule-based analysis across 5 key resume dimensions.
        No fluff — only actionable, recruiter-validated advice.</p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.resume_text:
        st.info("💡 Upload a resume on the **🏠 Dashboard** page first.")
        return

    results = st.session_state.results or {}

    with st.spinner("🤖 Generating suggestions…"):
        suggestions = generate_suggestions(
            st.session_state.resume_text,
            st.session_state.job_description,
            results,
        )

    # ── Summary metric strip ──────────────────────────────────────────────────
    total_tips = sum(len(v) for v in suggestions.values())
    high_count = sum(
        len(suggestions[k]) for k in ["technical_skills", "achievements"]
    )

    m1, m2, m3 = st.columns(3)
    with m1:
        st.markdown(_metric_html("📋", str(total_tips), "Total Suggestions"), unsafe_allow_html=True)
    with m2:
        st.markdown(_metric_html("🔴", str(high_count), "High Priority"), unsafe_allow_html=True)
    with m3:
        categories_ok = sum(
            1 for k, tips in suggestions.items()
            if any("✓" in t or "looks good" in t.lower() for t in tips)
        )
        st.markdown(_metric_html("✅", str(categories_ok), "Categories Passing"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Category tabs ─────────────────────────────────────────────────────────
    tab_labels = [title for _, title, _ in CATEGORIES]
    tabs = st.tabs(tab_labels)

    for tab, (key, title, subtitle) in zip(tabs, CATEGORIES):
        with tab:
            priority, p_color = PRIORITY[key]
            tips = suggestions.get(key, [])

            st.markdown(f"""
            <div class="sugg-header">
                <div>
                    <div class="sugg-title">{title}</div>
                    <div class="sugg-sub">{subtitle}</div>
                </div>
                <div class="priority-badge" style="background:{p_color}22;
                     color:{p_color}; border:1px solid {p_color}44;">
                    {priority} PRIORITY
                </div>
            </div>
            """, unsafe_allow_html=True)

            for i, tip in enumerate(tips):
                is_ok = "✓" in tip or "looks good" in tip.lower() or "well-" in tip.lower()
                icon  = "✅" if is_ok else "⚠️"
                bc    = "#22c55e" if is_ok else p_color

                st.markdown(f"""
                <div class="sugg-card" style="border-left:3px solid {bc};">
                    <div class="sugg-num" style="color:{bc};">{icon}</div>
                    <div class="sugg-text">{tip}</div>
                </div>
                """, unsafe_allow_html=True)

    # ── Action checklist ──────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>✅ Your Action Checklist</div>", unsafe_allow_html=True)

    all_tips = [tip for key, _, _ in CATEGORIES for tip in suggestions[key]
                if "✓" not in tip and "looks good" not in tip.lower()]

    if all_tips:
        st.markdown("<div class='checklist-card'>", unsafe_allow_html=True)
        for tip in all_tips[:10]:
            short = tip[:100] + "…" if len(tip) > 100 else tip
            st.markdown(f'<div class="checklist-item">☐ {short}</div>',
                        unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.success("🎉 No major issues found — your resume looks well-prepared!")


def _metric_html(icon, value, label):
    return f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-label">{label}</div>
    </div>"""
