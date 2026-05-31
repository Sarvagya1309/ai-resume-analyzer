"""
ui/pages/analysis.py  —  Full analysis dashboard
"""
import streamlit as st


def _color(s):
    if s >= 75: return "#22c55e"
    if s >= 50: return "#f59e0b"
    return "#ef4444"

def _label(s):
    if s >= 75: return "Strong Match 🎯"
    if s >= 50: return "Moderate Match ⚡"
    return "Needs Work 🔧"

def _grade(s):
    if s >= 90: return "A+"
    if s >= 80: return "A"
    if s >= 70: return "B+"
    if s >= 60: return "B"
    if s >= 50: return "C"
    return "D"


def render_analysis_page():
    results = st.session_state.results

    if not results:
        st.info("💡 No analysis yet. Go to **🏠 Dashboard** to upload your resume and run the analysis.")
        return

    score   = int(results.get("match_percentage", 0))
    color   = _color(score)
    verdict = results.get("overall_verdict", "")
    expl    = results.get("score_explanation", "")

    # ── Page header ───────────────────────────────────────────────────────────
    st.markdown("""
    <div class="page-hero" style="padding-bottom:1.5rem;">
        <h2 class="page-title">📊 Analysis Report</h2>
        <p class="hero-sub">Detailed recruiter-style breakdown of your resume vs the job description.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Top metric strip ──────────────────────────────────────────────────────
    dims = results.get("dimensions", [])
    m1, m2, m3, m4, m5 = st.columns(5)
    cols = [m1, m2, m3, m4, m5]
    dim_icons = ["🔧", "🔑", "🤝", "🎓", "🚀"]
    for i, (col, dim) in enumerate(zip(cols, dims)):
        with col:
            raw = dim["raw"]
            c   = _color(raw)
            st.markdown(f"""
            <div class="metric-card" style="border-top: 3px solid {c};">
                <div class="metric-icon">{dim_icons[i]}</div>
                <div class="metric-value" style="color:{c};">{raw}%</div>
                <div class="metric-label">{dim['name'].replace(' & ', ' &amp; ')}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Score hero + grade ────────────────────────────────────────────────────
    lc, rc = st.columns([1, 1], gap="large")

    with lc:
        grade = _grade(score)
        st.markdown(f"""
        <div class="score-hero-card">
            <div class="score-hero-left">
                <div class="big-score" style="color:{color};">{score}</div>
                <div class="big-score-sub">out of 100</div>
                <div class="score-chip" style="background:{color}22; color:{color}; border:1px solid {color}44;">
                    {_label(score)}
                </div>
            </div>
            <div class="score-hero-right">
                <div class="grade-ring" style="border-color:{color}; color:{color};">{grade}</div>
                <div class="grade-sub">Grade</div>
            </div>
        </div>
        <p class="score-verdict-text">"{verdict}"</p>
        <p class="score-expl-text">{expl}</p>
        """, unsafe_allow_html=True)

    with rc:
        # Dimension progress bars
        st.markdown("<div class='breakdown-card'>", unsafe_allow_html=True)
        for dim in dims:
            raw  = dim["raw"]
            c    = _color(raw)
            wpct = dim["weight_pct"]
            st.markdown(f"""
            <div class="dim-row">
                <div class="dim-meta">
                    <span class="dim-name">{dim['name']}</span>
                    <span class="dim-weight">×{wpct}% weight</span>
                </div>
                <div class="dim-bar-wrap">
                    <div class="dim-bar" style="width:{raw}%; background:{c};"></div>
                </div>
                <span class="dim-score" style="color:{c};">{raw}%</span>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"<div class='dim-tip'>{dim['explanation']}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Overall progress bar ──────────────────────────────────────────────────
    st.markdown("<div class='section-title' style='font-size:0.88rem;color:var(--text-muted);'>OVERALL MATCH</div>",
                unsafe_allow_html=True)
    st.markdown(f"""
    <div class="progress-wrap" style="height:10px;">
        <div class="progress-bar" style="width:{score}%; background:{color};"></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Quick wins ────────────────────────────────────────────────────────────
    qw = results.get("quick_wins", [])
    if qw:
        st.markdown("<div class='section-title'>⚡ Quick Wins</div>", unsafe_allow_html=True)
        wins_html = "".join(
            f'<div class="quick-win"><span class="win-num">{i+1}</span>{w}</div>'
            for i, w in enumerate(qw)
        )
        st.markdown(f'<div class="quick-wins-card">{wins_html}</div>', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)

    # ── Skills ────────────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>🔍 Skill Match</div>", unsafe_allow_html=True)
    sc1, sc2 = st.columns(2, gap="large")

    with sc1:
        matched = results.get("matched_skills", [])
        chips = "".join(f'<span class="chip chip-green">{s}</span>' for s in matched) \
                or "<span class='empty-state'>None identified</span>"
        st.markdown(f"""
        <div class="result-card">
            <div class="card-header">
                <span class="card-icon">✅</span>
                <div><div class="card-title">Matched Skills ({len(matched)})</div>
                <div class="card-subtitle">Found in both resume and JD</div></div>
            </div>
            <div class="chip-group">{chips}</div>
        </div>""", unsafe_allow_html=True)

    with sc2:
        missing = results.get("missing_skills", [])
        chips = "".join(f'<span class="chip chip-red">{s}</span>' for s in missing) \
                or "<span class='empty-state'>None identified</span>"
        st.markdown(f"""
        <div class="result-card">
            <div class="card-header">
                <span class="card-icon">🚫</span>
                <div><div class="card-title">Missing Skills ({len(missing)})</div>
                <div class="card-subtitle">Required by JD but absent from resume</div></div>
            </div>
            <div class="chip-group">{chips}</div>
        </div>""", unsafe_allow_html=True)

    # ── Strengths & Improvements ──────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>🔎 AI Assessment</div>", unsafe_allow_html=True)
    ac1, ac2 = st.columns(2, gap="large")

    with ac1:
        _list_card("💪", "Strengths", "Where you shine for this role",
                   results.get("strengths", []), "#22c55e")
    with ac2:
        _list_card("🛠️", "Improvements", "Tailored suggestions from Claude AI",
                   results.get("improvements", []), "#f59e0b")


def _list_card(icon, title, sub, items, bullet_color):
    rows = "".join(
        f'<li class="result-item"><span class="bullet" style="color:{bullet_color};">▸</span>{it}</li>'
        for it in items
    ) or "<li class='empty-state'>None identified.</li>"
    st.markdown(f"""
    <div class="result-card">
        <div class="card-header">
            <span class="card-icon">{icon}</span>
            <div><div class="card-title">{title}</div>
            <div class="card-subtitle">{sub}</div></div>
        </div>
        <ul class="result-list">{rows}</ul>
    </div>""", unsafe_allow_html=True)
