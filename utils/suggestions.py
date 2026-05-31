"""
utils/suggestions.py

Rule-based AI suggestion engine.
Inspects resume text + scoring results to produce actionable improvement tips
across 5 categories — no external API needed.

Exported:
    generate_suggestions(resume_text, jd_text, score_result_dict) -> dict
"""

import re
from typing import List


# ── Patterns ──────────────────────────────────────────────────────────────────

WEAK_VERBS = {
    "worked", "helped", "assisted", "was responsible for", "participated",
    "involved in", "did", "made", "handled", "dealt with", "supported",
}

STRONG_VERBS = [
    "architected", "spearheaded", "engineered", "optimized", "automated",
    "reduced", "increased", "delivered", "launched", "scaled", "led",
]

QUANTIFIER_PATTERN = re.compile(
    r"\b(\d+\s*(%|x\b|k\b|m\b|million|thousand|users|requests|hours|days|"
    r"seconds|ms|members|engineers|clients|countries|features|services))",
    re.IGNORECASE,
)

SUMMARY_KEYWORDS = [
    "summary", "objective", "profile", "about", "overview",
]

SECTION_HEADERS = [
    "experience", "education", "skills", "projects", "certifications",
    "achievements", "publications", "awards",
]

FORMATTING_RED_FLAGS = [
    (r"\btable\b", "Avoid tables — ATS parsers often skip them."),
    (r"\bphoto\b|\bpicture\b|\bimage\b", "Remove photos — they cause ATS bias issues."),
    (r"\.jpg|\.png|\.jpeg", "Embedded images detected — remove for ATS compatibility."),
    (r"(?i)references available", "Remove 'References available on request' — it wastes space."),
    (r"(?i)dear hiring", "Remove cover-letter language from the resume body."),
    (r"\bstreet\b|\baddress\b|\bcity\b", "Consider removing full street address — city + LinkedIn is enough."),
]


# ── Main entry point ──────────────────────────────────────────────────────────

def generate_suggestions(
    resume_text: str,
    jd_text: str,
    results: dict,
) -> dict:
    """
    Returns a dict with 5 suggestion categories, each a list of strings.
    {
      "technical_skills": [...],
      "summary":          [...],
      "achievements":     [...],
      "project_wording":  [...],
      "formatting":       [...],
    }
    """
    rt = resume_text.lower()
    jt = jd_text.lower()

    return {
        "technical_skills": _check_technical_skills(rt, jt, results),
        "summary":          _check_summary(rt),
        "achievements":     _check_achievements(rt, resume_text),
        "project_wording":  _check_project_wording(rt, resume_text),
        "formatting":       _check_formatting(resume_text),
    }


# ── Category checkers ─────────────────────────────────────────────────────────

def _check_technical_skills(rt: str, jt: str, results: dict) -> List[str]:
    tips = []
    missing = results.get("missing_skills", [])

    if missing:
        top = missing[:5]
        tips.append(
            f"Add these missing skills to your Skills section: "
            f"{', '.join(s.title() for s in top)}."
        )

    # Check if skills section exists
    if "skills" not in rt and "technologies" not in rt:
        tips.append(
            "Add a dedicated 'Technical Skills' section — recruiters scan for it first."
        )

    # Check for version numbers (shows depth)
    if not re.search(r"\b(python\s*3|react\s*\d|node\s*\d|java\s*\d)", rt):
        tips.append(
            "Mention specific versions (e.g., Python 3.11, React 18) "
            "to signal up-to-date knowledge."
        )

    # Check for certifications
    cert_keywords = ["aws certified", "google certified", "azure certified",
                     "certification", "certified", "cpa", "pmp"]
    if not any(k in rt for k in cert_keywords):
        if any(k in jt for k in ["aws", "azure", "gcp", "cloud"]):
            tips.append(
                "The JD mentions cloud platforms — add any relevant certifications "
                "(e.g., AWS Cloud Practitioner) or note hands-on project experience."
            )

    # GitHub / portfolio
    if "github" not in rt and "portfolio" not in rt and "gitlab" not in rt:
        tips.append(
            "Link your GitHub profile or portfolio — it's expected for technical roles."
        )

    return tips or ["Technical skills section looks good relative to the JD."]


def _check_summary(rt: str) -> List[str]:
    tips = []
    has_summary = any(kw in rt for kw in SUMMARY_KEYWORDS)

    if not has_summary:
        tips.append(
            "Add a 3-4 line Professional Summary at the top — "
            "recruiters spend ~7 seconds on first pass; a summary hooks them."
        )
        return tips

    # Find summary block (first 400 chars after a summary keyword)
    for kw in SUMMARY_KEYWORDS:
        idx = rt.find(kw)
        if idx != -1:
            snippet = rt[idx: idx + 400]
            word_count = len(snippet.split())

            if word_count < 30:
                tips.append(
                    "Your summary is too short (<30 words). Expand it to highlight "
                    "your years of experience, core stack, and a key achievement."
                )
            elif word_count > 120:
                tips.append(
                    "Your summary is too long (>120 words). Trim it to 3-4 punchy "
                    "sentences — recruiters skim, not read."
                )

            # Check for first-person pronouns (bad practice)
            if re.search(r"\b(i am|i have|my |i've)\b", snippet):
                tips.append(
                    "Remove first-person pronouns from the summary "
                    "(e.g., change 'I have 5 years' to '5+ years of...')."
                )

            # Check for vague buzzwords
            buzzwords = ["hardworking", "team player", "passionate", "enthusiastic",
                         "go-getter", "detail-oriented", "results-driven", "synergy"]
            used = [b for b in buzzwords if b in snippet]
            if used:
                tips.append(
                    f"Replace vague buzzwords ({', '.join(used)}) with concrete claims. "
                    f"Instead of 'passionate developer', write '5 years building fintech APIs'."
                )
            break

    return tips or ["Summary looks well-structured and appropriately concise."]


def _check_achievements(rt: str, resume_text: str) -> List[str]:
    tips = []
    quant_hits = QUANTIFIER_PATTERN.findall(resume_text)
    quant_count = len(quant_hits)

    if quant_count == 0:
        tips.append(
            "No quantified achievements found. Add numbers everywhere possible: "
            "'Reduced API latency by 40%', 'Served 200K daily users', "
            "'Cut CI build time from 18 min to 4 min'."
        )
    elif quant_count < 3:
        tips.append(
            f"Only {quant_count} quantified result(s) found. Aim for 5+ numbers across "
            "your experience — recruiters trust metrics over adjectives."
        )

    # Check for weak verbs
    weak_used = [v for v in WEAK_VERBS if re.search(rf"\b{re.escape(v)}\b", rt)]
    if weak_used:
        examples = weak_used[:3]
        tips.append(
            f"Replace weak verbs ({', '.join(examples)}…) with impact verbs like: "
            f"{', '.join(STRONG_VERBS[:4])}."
        )

    # Check for bullet usage in experience
    bullet_chars = ["-", "•", "▸", "*"]
    bullet_count = sum(resume_text.count(b) for b in bullet_chars)
    if bullet_count < 5:
        tips.append(
            "Use bullet points for each role's responsibilities — "
            "walls of text are hard to skim and hurt ATS parsing."
        )

    # Check for impact framing
    if not re.search(r"\b(result|impact|outcome|saving|revenue|growth|improve|reduc|increas)\b", rt):
        tips.append(
            "Frame achievements around business impact: "
            "not just what you did, but what it achieved for the company."
        )

    return tips or ["Achievements are well-quantified and impact-oriented. ✓"]


def _check_project_wording(rt: str, resume_text: str) -> List[str]:
    tips = []
    has_projects = "project" in rt or "built" in rt or "developed" in rt

    if not has_projects:
        tips.append(
            "Add a Projects section — especially important for <5 years experience. "
            "Include: project name, tech stack used, your role, and measurable outcome."
        )
        return tips

    # Check for tech stack mentioned in projects
    if not re.search(r"\b(using|built with|stack:|technologies:|tech:)\b", rt):
        tips.append(
            "Explicitly mention the tech stack in each project: "
            "'Built with React, FastAPI, PostgreSQL' beats 'full-stack web app'."
        )

    # Check for links
    if not re.search(r"(github\.com|gitlab\.com|live|demo|deployed|vercel|netlify|heroku)", rt):
        tips.append(
            "Add live URLs or GitHub links to projects — "
            "recruiters want to click and verify your work."
        )

    # Check for role clarity in team projects
    if re.search(r"\b(team|group|collaborative|we)\b", rt):
        if not re.search(r"\b(my role|i was responsible|i led|i built|i designed)\b", rt):
            tips.append(
                "For team projects, clearly state YOUR specific role and contribution "
                "— avoid 'we built' (ambiguous) in favour of 'I owned the backend API'."
            )

    # Check for problem → solution → result format
    if not re.search(r"\b(challenge|problem|issue|goal|objective)\b", rt):
        tips.append(
            "Structure project descriptions as: Problem → Solution → Result. "
            "This shows engineering thinking, not just execution."
        )

    return tips or ["Project descriptions are detailed and well-structured. ✓"]


def _check_formatting(resume_text: str) -> List[str]:
    tips = []

    for pattern, message in FORMATTING_RED_FLAGS:
        if re.search(pattern, resume_text, re.IGNORECASE):
            tips.append(message)

    # Check resume length (rough estimate via word count)
    word_count = len(resume_text.split())
    if word_count > 1200:
        tips.append(
            f"Resume appears long (~{word_count} words). "
            "Keep to 1 page for <5 yrs experience, 2 pages max for senior roles."
        )
    elif word_count < 200:
        tips.append(
            f"Resume seems thin (~{word_count} words). "
            "Expand your experience bullets and add a projects section."
        )

    # Check for section headers
    found_sections = [s for s in SECTION_HEADERS if s in resume_text.lower()]
    if len(found_sections) < 3:
        missing_sections = [s.title() for s in SECTION_HEADERS if s not in resume_text.lower()]
        tips.append(
            f"Add these standard sections: {', '.join(missing_sections[:4])}. "
            "ATS systems look for recognisable headings."
        )

    # Email format check
    if not re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", resume_text):
        tips.append("No email address detected — ensure contact info is text-based, not an image.")

    # LinkedIn
    if "linkedin" not in resume_text.lower():
        tips.append("Add your LinkedIn profile URL — it's expected by 95% of recruiters.")

    # Date format consistency
    date_formats = {
        "mm/yyyy": bool(re.search(r"\b\d{2}/\d{4}\b", resume_text)),
        "month year": bool(re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]* \d{4}\b", resume_text, re.IGNORECASE)),
        "yyyy": bool(re.search(r"\b20\d{2}\b", resume_text)),
    }
    formats_used = sum(date_formats.values())
    if formats_used > 1:
        tips.append(
            "Inconsistent date formats detected. Pick one style throughout "
            "(e.g., 'Jan 2022 – Mar 2024') for a polished look."
        )

    return tips or [
        "No major formatting issues detected. ✓",
        "Ensure your PDF exports cleanly without garbled characters.",
        "Use a single consistent font (Calibri, Arial, or Garamond) at 10-12pt.",
    ]
