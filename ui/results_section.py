"""
ui/results_section.py
Renders the full analysis: score breakdown, skills, strengths, suggestions, quick wins.
"""

import streamlit as st


def _score_color(score: int) -> str:
    if score >= 75:
        return "#22c55e"
    elif score >= 50:
        return "#f59e0b"
    else:
        return "#ef4444"


def _score_label(score: int) -> str:
    if score >= 75:
        return "Strong Match 🎯"
    elif score >= 50:
        return "Moderate Match ⚡"
    else:
        return "Weak Match 🔧"


def render_results(results: dict):
    st.markdown("<hr class='divider'>", unsafe_allow_html=True)
    st.markdown("<div class='section-title'>📊 Analysis Results</div>", unsafe_allow_html=True)

    score   = int(results.get("match_percentage", 0))
    color   = _score_color(score)
    label   = _score_label(score)
    verdict = results.get("overall_verdict", "")
    explanation = results.get("score_explanation", "")

    # Score hero
    st.markdown(
        f"""
        <div class="score-hero">
            <div class="score-ring" style="--score-color:{color};">
                <span class="score-number" style="color:{color};">{score}</span>
                <span class="score-pts">/ 100</span>
                <span class="score-label">{label}</span>
            </div>
            <p class="score-verdict">"{verdict}"</p>
            <p class="score-explanation">{explanation}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="progress-wrap">
            <div class="progress-bar" style="width:{score}%; background:{color};"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # Score breakdown
    dimensions = results.get("dimensions", [])
    if dimensions:
        st.markdown("<div class='section-title' style='font-size:0.95rem;'>🔬 Score Breakdown</div>", unsafe_allow_html=True)
        _render_score_breakdown(dimensions)
        st.markdown("<br>", unsafe_allow_html=True)

    # Quick wins
    quick_wins = results.get("quick_wins", [])
    if quick_wins:
        wins_html = "".join(
            f'<div class="quick-win"><span class="win-num">{i+1}</span>{win}</div>'
            for i, win in enumerate(quick_wins)
        )
        st.markdown(
            f"""
            <div class="quick-wins-card">
                <div class="card-header">
                    <span class="card-icon">⚡</span>
                    <div>
                        <div class="card-title">Quick Wins</div>
                        <div class="card-subtitle">Make these changes today to instantly improve your score</div>
                    </div>
                </div>
                {wins_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)

    # Skills cards
    col1, col2 = st.columns(2, gap="large")
    with col1:
        matched = results.get("matched_skills", [])
        _render_chip_card("✅", "Matched Skills", f"{len(matched)} skills aligned with the JD", matched, "chip-green")
    with col2:
        missing = results.get("missing_skills", [])
        _render_chip_card("🚫", "Missing Skills", f"{len(missing)} skills to add or highlight", missing, "chip-red")

    col3, col4 = st.columns(2, gap="large")
    with col3:
        _render_list_card("💪", "Your Strengths", "What makes you stand out for this role",
                          results.get("strengths", []), "#22c55e")
    with col4:
        _render_list_card("🛠️", "Improvement Suggestions", "Actionable tips to boost your application",
                          results.get("improvements", []), "#f59e0b")


def _render_score_breakdown(dimensions: list):
    bars_html = ""
    for dim in dimensions:
        raw   = dim["raw"]
        w_pct = dim["weight_pct"]
        color = _score_color(raw)
        tip   = dim["explanation"]
        bars_html += f"""
        <div class="dim-row">
            <div class="dim-meta">
                <span class="dim-name">{dim['name']}</span>
                <span class="dim-weight">weight {w_pct}%</span>
            </div>
            <div class="dim-bar-wrap">
                <div class="dim-bar" style="width:{raw}%; background:{color};"></div>
            </div>
            <span class="dim-score" style="color:{color};">{raw}%</span>
        </div>
        <div class="dim-tip">{tip}</div>
        """
    st.markdown(f'<div class="breakdown-card">{bars_html}</div>', unsafe_allow_html=True)


def _render_chip_card(icon, title, subtitle, items, chip_class):
    chips = "".join(
        f'<span class="chip {chip_class}">{item}</span>' for item in items
    ) if items else "<p class='empty-state'>None identified.</p>"
    st.markdown(
        f"""
        <div class="result-card">
            <div class="card-header">
                <span class="card-icon">{icon}</span>
                <div><div class="card-title">{title}</div>
                <div class="card-subtitle">{subtitle}</div></div>
            </div>
            <div class="chip-group">{chips}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def _render_list_card(icon, title, subtitle, items, bullet_color):
    rows = "".join(
        f'<li class="result-item"><span class="bullet" style="color:{bullet_color};">▸</span>{item}</li>'
        for item in items
    ) if items else "<li class='empty-state'>None identified.</li>"
    st.markdown(
        f"""
        <div class="result-card">
            <div class="card-header">
                <span class="card-icon">{icon}</span>
                <div><div class="card-title">{title}</div>
                <div class="card-subtitle">{subtitle}</div></div>
            </div>
            <ul class="result-list">{rows}</ul>
        </div>""",
        unsafe_allow_html=True,
    )
