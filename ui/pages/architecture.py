"""
ui/pages/architecture.py  —  System architecture explanation (interview-ready)
"""
import streamlit as st


def render_architecture_page():
    st.markdown("""
    <div class="page-hero" style="padding-bottom:1.5rem;">
        <h2 class="page-title">🏗️ System Architecture</h2>
        <p class="hero-sub">Interview-ready explanation of how every layer of this
        system works — frontend, backend, scoring logic, and beyond.</p>
    </div>
    """, unsafe_allow_html=True)

    # ── Overview diagram (ASCII in styled card) ───────────────────────────────
    st.markdown("<div class='section-title'>🗺️ High-Level Flow</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class="arch-diagram">
<pre>
  USER BROWSER
       │
       ▼
  ┌─────────────────────────────────────────────┐
  │           Streamlit Frontend                │
  │  Sidebar Nav ─ Pages ─ Custom CSS           │
  └─────────────┬───────────────────────────────┘
                │  PDF bytes + JD text
                ▼
  ┌─────────────────────────────────────────────┐
  │          PDF Parser  (pdfplumber)            │
  │  Page iteration → text extraction → string  │
  └─────────────┬───────────────────────────────┘
                │  raw resume_text
                ▼
  ┌─────────────────────────────────────────────┐
  │       Keyword Extractor  (pure Python)       │
  │  N-gram matching against curated taxonomy   │
  │  Output: skills, soft_skills, education,    │
  │          roles, token frequency Counter     │
  └──────┬──────────────────────────────────────┘
         │  resume_kw + jd_kw structs
         ▼
  ┌─────────────────────────────────────────────┐
  │       Weighted Scorer  (pure Python)         │
  │  5 dimensions → weighted sum → score/100    │
  └──────┬──────────────────────────────────────┘
         │  ScoreResult dataclass
         ▼
  ┌─────────────────────────────────────────────┐
  │        Claude API  (Anthropic)               │
  │  Qualitative: strengths, improvements,      │
  │  verdict, quick_wins  (JSON output)         │
  └──────┬──────────────────────────────────────┘
         │  merged results dict
         ▼
  ┌─────────────────────────────────────────────┐
  │     Rule-Based Suggestion Engine            │
  │  5 checks: skills, summary, achievements,   │
  │  projects, formatting  (no API needed)      │
  └──────┬──────────────────────────────────────┘
         │
         ▼
  ┌─────────────────────────────────────────────┐
  │         Streamlit UI Renderer                │
  │  Dashboard │ Analysis │ Suggestions │ Arch  │
  └─────────────────────────────────────────────┘
</pre>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Section: Frontend ─────────────────────────────────────────────────────
    _arch_section("🖥️ Frontend Layer", [
        ("Framework", "Streamlit — Python-native web app framework. Each page is a Python function. "
                      "Session state (`st.session_state`) persists data between page navigations without a database."),
        ("Navigation", "Custom sidebar with radio-style button routing. "
                       "Active page stored in `st.session_state.active_page`. Each page is an isolated module in `ui/pages/`."),
        ("Styling", "All custom CSS lives in `ui/style.css` and is injected via `st.markdown(<style>…</style>)`. "
                    "We override Streamlit's default theme with CSS variables for consistent dark-mode theming."),
        ("State Management", "`st.session_state` acts as a global store. Keys: `resume_text`, "
                             "`job_description`, `results`, `active_page`. No database or cache needed for this scale."),
    ])

    # ── Section: PDF Parsing ──────────────────────────────────────────────────
    _arch_section("📄 PDF Parsing", [
        ("Library", "`pdfplumber` — Python library that wraps `pdfminer.six`. "
                    "It iterates over pages and calls `.extract_text()` which reconstructs "
                    "text from the PDF's character objects and their bounding boxes."),
        ("Limitation", "Only works with text-based PDFs. Scanned PDFs (images) return empty text. "
                       "For scanned resumes, you'd need OCR (e.g., Tesseract via `pytesseract`)."),
        ("Output", "Raw string concatenated across all pages, stripped of extra whitespace. "
                   "Passed directly into the keyword extractor and Claude API."),
    ])

    # ── Section: Keyword Extraction ───────────────────────────────────────────
    _arch_section("🔍 Keyword Extraction (`utils/keyword_extractor.py`)", [
        ("Approach", "Rule-based NLP using curated taxonomy sets. No ML model needed. "
                     "Text is lowercased, punctuation-stripped, then tokenized. "
                     "Unigrams + bigrams + trigrams are checked against skill dictionaries."),
        ("Why N-grams?", "Single words miss multi-word skills: 'machine learning', 'next.js', 'ci/cd'. "
                         "Trigrams catch phrases like 'deep learning' or 'computer vision'."),
        ("Output", "A dict with `skills` (set), `soft_skills` (set), `education` (set), "
                   "`roles` (set), `all_tokens` (Counter). Same structure for both resume and JD."),
        ("Taxonomy", "~120 tech skills, 18 soft skills, 20 education terms maintained as Python sets. "
                     "Easy to extend — just add strings to the sets."),
    ])

    # ── Section: Scoring ──────────────────────────────────────────────────────
    _arch_section("⚖️ Weighted Scoring Engine (`utils/scorer.py`)", [
        ("Architecture", "5 independent scorers, each returning a raw 0.0–1.0 float. "
                         "Final score = Σ(raw_i × weight_i) × 100, clamped to [0, 100]."),
        ("Dimension 1 — Technical Skills (40%)",
         "Jaccard-inspired: matched_skills / jd_skills. Bonus of +2% per extra skill "
         "in resume beyond JD requirements (capped at +10%)."),
        ("Dimension 2 — Keyword Relevance (25%)",
         "TF-weighted cosine similarity between token vectors. Log-TF weighting "
         "(1 + log(freq)) prevents keyword stuffing from inflating the score."),
        ("Dimension 3 — Soft Skills (15%)",
         "Set intersection. If JD doesn't list soft skills, gives partial credit (0.6) "
         "rather than penalising the candidate unfairly."),
        ("Dimension 4 — Education (12%)",
         "Two-part: degree level comparison (PhD > Master > Bachelor indexed list) "
         "weighted 60%, and field-of-study overlap weighted 40%."),
        ("Dimension 5 — Projects & Experience (8%)",
         "Regex-based: counts action verb hits (built, deployed, led…) and quantified "
         "achievement patterns (numbers followed by %, k, M, users, etc.)."),
    ])

    # ── Section: Claude API ───────────────────────────────────────────────────
    _arch_section("🤖 Claude AI Integration (`utils/analyzer.py`)", [
        ("Role", "Claude handles the qualitative layer: strengths, improvement suggestions, "
                 "one-line verdict, quick wins. The hard score is computed locally."),
        ("Prompt Engineering", "The prompt gives Claude the pre-computed score breakdown "
                                "as context, so it anchors its narrative to the actual numbers "
                                "rather than inventing a score. Output format is strict JSON."),
        ("Why Hybrid?", "Local scoring = deterministic, fast, explainable, no API cost. "
                        "Claude = nuanced language, contextual advice, human-readable narrative. "
                        "Separating them makes each layer independently testable."),
        ("Error Handling", "Regex strips accidental markdown fences (` ```json `) before parsing. "
                           "Wrapped in try/except — on failure, the app can still show the local score."),
    ])

    # ── Section: Rule-Based Suggestions ──────────────────────────────────────
    _arch_section("💡 Rule-Based Suggestion Engine (`utils/suggestions.py`)", [
        ("Why Rule-Based?", "Rules are transparent, fast, deterministic, and free. "
                            "Recruiters apply the same checklist every time — rules replicate that reliably."),
        ("5 Checkers", "technical_skills, summary, achievements, project_wording, formatting. "
                       "Each returns a list of strings. Positive feedback (✓) is included when checks pass."),
        ("Key Patterns", "Weak verb detection (regex word-boundary match), quantification regex "
                         "(digits + unit), ATS red-flag patterns (tables, photos, inconsistent dates), "
                         "summary word count, LinkedIn/GitHub presence checks."),
    ])

    # ── Section: Limitations ─────────────────────────────────────────────────
    _arch_section("⚠️ Current Limitations", [
        ("Scanned PDFs", "pdfplumber cannot extract text from image-based PDFs. "
                         "Fix: add Tesseract OCR as a fallback."),
        ("Taxonomy Coverage", "The skill dictionary covers ~120 tech skills — niche domains "
                              "(biotech, legal, finance) are under-represented."),
        ("No Semantic Similarity", "Keyword matching is lexical: 'ML' and 'machine learning' "
                                   "are different strings. Fix: add synonym mapping or sentence embeddings."),
        ("Single-Language", "The extractor assumes English text. Multilingual resumes will score poorly."),
        ("No Resume Structure Awareness", "The scorer treats the resume as a flat string, "
                                          "not understanding which section a skill appears in "
                                          "(Skills section vs. hobbies gives same weight)."),
        ("Stateless", "No user accounts or history. Session state resets on page reload."),
    ])

    # ── Section: Future Enhancements ─────────────────────────────────────────
    _arch_section("🚀 Future Enhancements", [
        ("Semantic Search", "Replace lexical matching with `sentence-transformers` embeddings. "
                            "Cosine similarity in vector space catches synonyms and paraphrases."),
        ("OCR Support", "Integrate Tesseract (`pytesseract`) for scanned PDFs, with "
                        "image preprocessing via OpenCV."),
        ("Resume Builder", "Auto-generate a tailored resume section by section using Claude, "
                           "based on the gap analysis from the scorer."),
        ("Multi-JD Comparison", "Upload one resume and compare against multiple JDs simultaneously "
                                "to find the best-fit role."),
        ("User Accounts + History", "Add Supabase/Firebase auth + storage to track score "
                                    "improvement over multiple resume iterations."),
        ("ATS Simulation", "Simulate how specific ATS systems (Workday, Taleo, Greenhouse) "
                           "would parse and rank the resume."),
        ("Resume Scoring API", "Expose the scorer as a REST API (FastAPI) so it can be "
                               "embedded in job boards, HR tools, or browser extensions."),
    ])


def _arch_section(title: str, items: list):
    rows = "".join(
        f"""
        <div class="arch-row">
            <div class="arch-term">{term}</div>
            <div class="arch-desc">{desc}</div>
        </div>
        """
        for term, desc in items
    )
    st.markdown(f"""
    <div class="arch-card">
        <div class="arch-card-title">{title}</div>
        {rows}
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
