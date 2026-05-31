"""
utils/analyzer.py  —  100% FREE, no API key required.

Pipeline:
  1. Keyword extractor  → structured keyword sets from resume + JD
  2. Weighted scorer    → deterministic score/100 across 5 dimensions
  3. Local insight engine → strengths, improvements, verdict, quick wins
                            generated from scoring data (no API needed)
"""

"""
utils/analyzer.py  —  100% local, no API, no quota limits.
"""
import re
from utils.keyword_extractor import extract_keywords
from utils.scorer import compute_score, ScoreResult


def _generate_strengths(score_result, resume_text):
    strengths = []
    rt = resume_text.lower()
    for dim in score_result.dimensions:
        if dim.raw >= 0.70:
            if dim.name == "Technical Skills" and dim.matched:
                top = ", ".join(list(dim.matched)[:5])
                strengths.append(f"Strong technical alignment — your skills ({top}) directly match the JD.")
            elif dim.name == "Keyword Relevance":
                strengths.append("Good keyword density — your resume language closely mirrors the JD terminology.")
            elif dim.name == "Soft Skills" and dim.matched:
                top = ", ".join(list(dim.matched)[:3])
                strengths.append(f"Relevant soft skills present ({top}) aligned with the role.")
            elif dim.name == "Education":
                strengths.append("Educational background meets the qualification requirements in the JD.")
            elif dim.name == "Projects & Experience":
                strengths.append("Resume shows hands-on project experience with action-oriented language.")
    quant_hits = len(re.findall(r"\d+\s*(%|x\b|k\b|m\b|million|users|requests)", rt))
    if quant_hits >= 3:
        strengths.append(f"Strong use of quantified achievements ({quant_hits} metrics found).")
    if any(k in rt for k in ["github", "portfolio", "gitlab"]):
        strengths.append("Portfolio or GitHub presence linked — direct evidence of practical skills.")
    if any(k in rt for k in ["led", "managed", "mentored", "architected"]):
        strengths.append("Leadership signals present — positions you above purely execution-level candidates.")
    while len(strengths) < 3:
        strengths.append("Resume covers the core requirements with a solid foundation to build on.")
    return strengths[:6]


def _generate_improvements(score_result, resume_text, jd_text):
    improvements = []
    rt = resume_text.lower()
    for dim in score_result.dimensions:
        if dim.raw < 0.60:
            if dim.name == "Technical Skills" and dim.missing:
                top = ", ".join(list(dim.missing)[:5])
                improvements.append(f"Add missing technical skills to your Skills section: {top}.")
            elif dim.name == "Keyword Relevance":
                improvements.append("Mirror the JD's exact phrasing — ATS systems match exact keywords, not synonyms.")
            elif dim.name == "Soft Skills" and dim.missing:
                top = ", ".join(list(dim.missing)[:3])
                improvements.append(f"Weave these soft skills into your bullet points naturally: {top}.")
            elif dim.name == "Education":
                improvements.append("Add your degree, field, institution and graduation year prominently.")
            elif dim.name == "Projects & Experience":
                improvements.append("Strengthen project descriptions with action verbs and measurable results.")
    quant_count = len(re.findall(r"\d+\s*(%|x\b|k\b|m\b|million|users)", rt))
    if quant_count < 3:
        improvements.append(f"Only {quant_count} quantified result(s) found. Add metrics to every role.")
    if not any(k in rt for k in ["summary", "objective", "profile"]):
        improvements.append("Add a 3-line Professional Summary at the top of your resume.")
    if not any(k in rt for k in ["github", "gitlab", "portfolio"]):
        improvements.append("Add a GitHub or portfolio link — expected for technical roles.")
    while len(improvements) < 3:
        improvements.append("Tailor your resume specifically for this role using the JD's exact language.")
    return improvements[:6]


def _generate_verdict(score_result):
    score = score_result.total
    weakest  = min(score_result.dimensions, key=lambda d: d.raw)
    strongest = max(score_result.dimensions, key=lambda d: d.raw)
    if score >= 80:
        return f"Strong candidate — excellent {strongest.name.lower()} alignment; minor refinements will make this highly competitive."
    elif score >= 65:
        return f"Good foundation — strong {strongest.name.lower()} but closing the gap in {weakest.name.lower()} will strengthen your application."
    elif score >= 50:
        return f"Moderate fit — relevant experience present but resume needs to better reflect the JD, especially {weakest.name.lower()}."
    else:
        return f"Significant gaps exist — focus on {weakest.name.lower()} and rewrite to align more directly with the role."


def _generate_quick_wins(score_result, resume_text):
    wins = []
    rt = resume_text.lower()
    if score_result.missing_skills:
        top = ", ".join(score_result.missing_skills[:3])
        wins.append(f"Add '{top}' to your Skills section — takes 30 seconds, big impact.")
    if not any(k in rt for k in ["summary", "profile", "objective"]):
        wins.append("Write a 2-3 sentence summary at the top — first thing recruiters read.")
    if len(re.findall(r"\d+\s*(%|x\b|k\b|m\b|million|users)", rt)) < 2:
        wins.append("Add a number to your top 3 bullet points — team size, % improvement, or users served.")
    if "github" not in rt:
        wins.append("Add your GitHub URL to the contact header — instant credibility for technical roles.")
    return wins[:3]


def analyze_resume(resume_text: str, job_description: str) -> dict:
    resume_kw = extract_keywords(resume_text)
    jd_kw     = extract_keywords(job_description)
    score_result: ScoreResult = compute_score(resume_kw, jd_kw, resume_text, job_description)

    return {
        "match_percentage":  score_result.total,
        "score_explanation": score_result.explanation,
        "score_breakdown":   score_result.score_breakdown,
        "dimensions": [
            {
                "name":        d.name,
                "raw":         round(d.raw * 100),
                "weighted":    round(d.weighted * 100, 1),
                "weight_pct":  round(d.weight * 100),
                "explanation": d.explanation,
            }
            for d in score_result.dimensions
        ],
        "matched_skills":  score_result.matched_skills,
        "missing_skills":  score_result.missing_skills,
        "strengths":       _generate_strengths(score_result, resume_text),
        "improvements":    _generate_improvements(score_result, resume_text, job_description),
        "overall_verdict": _generate_verdict(score_result),
        "quick_wins":      _generate_quick_wins(score_result, resume_text),
    }