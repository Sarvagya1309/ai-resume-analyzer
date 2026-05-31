"""
utils/scorer.py

Weighted, multi-dimension resume scorer.

Scoring breakdown (total = 100 pts):
  ┌──────────────────────────────┬────────┐
  │ Dimension                    │ Weight │
  ├──────────────────────────────┼────────┤
  │ Technical skill match        │  40 %  │
  │ Keyword / role relevance     │  25 %  │
  │ Soft skill alignment         │  15 %  │
  │ Education relevance          │  12 %  │
  │ Project / experience signals │   8 %  │
  └──────────────────────────────┴────────┘

Exported:
    compute_score(resume_kw, jd_kw, resume_text, jd_text) → ScoreResult
"""

from __future__ import annotations
import math
import re
from dataclasses import dataclass, field
from typing import List, Set


# ── Constants ─────────────────────────────────────────────────────────────────

WEIGHTS = {
    "skills":      0.40,
    "keywords":    0.25,
    "soft_skills": 0.15,
    "education":   0.12,
    "projects":    0.08,
}

# Bonus for exact degree-level match (e.g., both mention "master")
DEGREE_LEVELS = ["phd", "doctorate", "master", "bachelor", "associate"]

PROJECT_SIGNALS = [
    "project", "built", "developed", "created", "designed", "implemented",
    "deployed", "led", "architected", "shipped", "launched", "contributed",
    "open source", "github", "portfolio",
]


# ── Data classes ──────────────────────────────────────────────────────────────

@dataclass
class DimensionScore:
    name: str
    raw: float          # 0.0 – 1.0
    weighted: float     # raw * weight
    weight: float
    matched: List[str]
    missing: List[str]
    explanation: str


@dataclass
class ScoreResult:
    total: int                          # Final score out of 100
    dimensions: List[DimensionScore]
    matched_skills: List[str]
    missing_skills: List[str]
    score_breakdown: dict               # {dim_name: weighted_points}
    explanation: str                    # Human-readable paragraph


# ── Core scorer ───────────────────────────────────────────────────────────────

def compute_score(
    resume_kw: dict,
    jd_kw: dict,
    resume_text: str,
    jd_text: str,
) -> ScoreResult:
    """
    Compute weighted score across 5 dimensions.

    Args:
        resume_kw: output of keyword_extractor.extract_keywords(resume_text)
        jd_kw:     output of keyword_extractor.extract_keywords(jd_text)
        resume_text: raw resume string
        jd_text:     raw JD string

    Returns:
        ScoreResult with all breakdown details.
    """
    dimensions: list[DimensionScore] = []

    # ── 1. Technical skills (40%) ─────────────────────────────────────────────
    skill_dim = _score_set_match(
        resume_set=resume_kw["skills"],
        jd_set=jd_kw["skills"],
        weight=WEIGHTS["skills"],
        name="Technical Skills",
    )
    dimensions.append(skill_dim)

    # ── 2. Keyword relevance — TF-weighted cosine (25%) ───────────────────────
    kw_dim = _score_keyword_relevance(
        resume_freq=resume_kw["all_tokens"],
        jd_freq=jd_kw["all_tokens"],
        weight=WEIGHTS["keywords"],
    )
    dimensions.append(kw_dim)

    # ── 3. Soft skills (15%) ──────────────────────────────────────────────────
    soft_dim = _score_set_match(
        resume_set=resume_kw["soft_skills"],
        jd_set=jd_kw["soft_skills"],
        weight=WEIGHTS["soft_skills"],
        name="Soft Skills",
        partial_credit=True,    # partial credit if JD doesn't list many
    )
    dimensions.append(soft_dim)

    # ── 4. Education relevance (12%) ──────────────────────────────────────────
    edu_dim = _score_education(
        resume_edu=resume_kw["education"],
        jd_edu=jd_kw["education"],
        resume_text=resume_text.lower(),
        jd_text=jd_text.lower(),
        weight=WEIGHTS["education"],
    )
    dimensions.append(edu_dim)

    # ── 5. Project / experience signals (8%) ─────────────────────────────────
    proj_dim = _score_projects(
        resume_text=resume_text.lower(),
        jd_text=jd_text.lower(),
        weight=WEIGHTS["projects"],
    )
    dimensions.append(proj_dim)

    # ── Aggregate ─────────────────────────────────────────────────────────────
    total_float = sum(d.weighted for d in dimensions) * 100
    total = min(100, max(0, round(total_float)))

    breakdown = {d.name: round(d.weighted * 100, 1) for d in dimensions}

    # All matched / missing skills
    matched_skills = sorted(skill_dim.matched + soft_dim.matched)
    missing_skills = sorted(skill_dim.missing)

    explanation = _build_explanation(total, dimensions)

    return ScoreResult(
        total=total,
        dimensions=dimensions,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        score_breakdown=breakdown,
        explanation=explanation,
    )


# ── Dimension scorers ─────────────────────────────────────────────────────────

def _score_set_match(
    resume_set: Set[str],
    jd_set: Set[str],
    weight: float,
    name: str,
    partial_credit: bool = False,
) -> DimensionScore:
    """Jaccard-inspired set overlap with partial credit option."""

    if not jd_set:
        # JD doesn't specify → give partial credit (0.6)
        raw = 0.6 if partial_credit else 0.5
        return DimensionScore(
            name=name, raw=raw, weighted=raw * weight,
            weight=weight, matched=list(resume_set),
            missing=[], explanation=f"JD didn't specify {name.lower()} explicitly.",
        )

    matched = resume_set & jd_set
    missing = jd_set - resume_set

    # Precision: how much of JD's required set do we cover?
    precision = len(matched) / len(jd_set)

    # Bonus: resume has extra relevant skills beyond JD (up to +10%)
    extra = resume_set - jd_set
    bonus = min(0.10, len(extra) * 0.02)

    raw = min(1.0, precision + bonus)

    explanation = (
        f"Matched {len(matched)}/{len(jd_set)} required {name.lower()}. "
        f"{len(extra)} additional relevant {name.lower()} in resume."
    )

    return DimensionScore(
        name=name, raw=raw, weighted=raw * weight,
        weight=weight, matched=sorted(matched),
        missing=sorted(missing), explanation=explanation,
    )


def _score_keyword_relevance(
    resume_freq: "Counter",
    jd_freq: "Counter",
    weight: float,
) -> DimensionScore:
    """
    TF-weighted cosine similarity between resume and JD token vectors.
    Penalises keyword stuffing via log-TF.
    """

    # log-TF to reduce impact of repeated words
    def log_tf(freq_dict: dict) -> dict:
        return {k: 1 + math.log(v) for k, v in freq_dict.items() if v > 0}

    r_vec = log_tf(resume_freq)
    j_vec = log_tf(jd_freq)

    common_terms = set(r_vec) & set(j_vec)
    if not common_terms:
        return DimensionScore(
            name="Keyword Relevance", raw=0.0, weighted=0.0,
            weight=weight, matched=[], missing=list(j_vec.keys())[:10],
            explanation="No common keywords found between resume and JD.",
        )

    dot   = sum(r_vec[t] * j_vec[t] for t in common_terms)
    mag_r = math.sqrt(sum(v ** 2 for v in r_vec.values()))
    mag_j = math.sqrt(sum(v ** 2 for v in j_vec.values()))

    cosine = dot / (mag_r * mag_j) if mag_r and mag_j else 0.0

    # Top matched / missing keywords
    matched = sorted(common_terms, key=lambda t: j_vec[t], reverse=True)[:12]
    jd_only = sorted(set(j_vec) - set(r_vec), key=lambda t: j_vec[t], reverse=True)[:10]

    explanation = (
        f"Keyword cosine similarity: {cosine:.2%}. "
        f"Resume shares {len(common_terms)} meaningful terms with the JD."
    )

    return DimensionScore(
        name="Keyword Relevance", raw=cosine, weighted=cosine * weight,
        weight=weight, matched=matched, missing=jd_only,
        explanation=explanation,
    )


def _score_education(
    resume_edu: Set[str],
    jd_edu: Set[str],
    resume_text: str,
    jd_text: str,
    weight: float,
) -> DimensionScore:
    """
    Education scorer:
    - Check degree-level match/exceed
    - Check field-of-study overlap
    - Fall back to 0.7 if JD doesn't specify education requirements
    """

    jd_requires_edu = bool(jd_edu) or any(
        kw in jd_text for kw in ["degree", "graduate", "university", "college"]
    )

    if not jd_requires_edu:
        return DimensionScore(
            name="Education", raw=0.7, weighted=0.7 * weight,
            weight=weight, matched=[], missing=[],
            explanation="JD does not specify education requirements.",
        )

    # Degree level match
    resume_level = next((d for d in DEGREE_LEVELS if d in resume_text), None)
    jd_level     = next((d for d in DEGREE_LEVELS if d in jd_text), None)

    if resume_level and jd_level:
        r_idx = DEGREE_LEVELS.index(resume_level)
        j_idx = DEGREE_LEVELS.index(jd_level)
        degree_score = 1.0 if r_idx <= j_idx else 0.6  # lower degree → partial
    elif resume_level and not jd_level:
        degree_score = 0.85   # has degree, JD is vague
    elif not resume_level and jd_level:
        degree_score = 0.4    # JD wants degree, resume doesn't show one
    else:
        degree_score = 0.5

    # Field-of-study overlap
    matched_fields = resume_edu & jd_edu
    field_score = min(1.0, len(matched_fields) / max(len(jd_edu), 1) + 0.3)

    raw = (degree_score * 0.6) + (field_score * 0.4)
    raw = min(1.0, raw)

    matched = sorted(matched_fields)
    missing = sorted(jd_edu - resume_edu)

    explanation = (
        f"Degree level: {resume_level or 'not found'} "
        f"(JD requires: {jd_level or 'not specified'}). "
        f"Field match: {len(matched_fields)}/{len(jd_edu)} areas."
    )

    return DimensionScore(
        name="Education", raw=raw, weighted=raw * weight,
        weight=weight, matched=matched, missing=missing,
        explanation=explanation,
    )


def _score_projects(
    resume_text: str,
    jd_text: str,
    weight: float,
) -> DimensionScore:
    """
    Score presence of project/experience signals in resume relative to JD hints.
    Uses regex patterns to detect:
    - action verbs (built, designed, …)
    - quantified achievements  (e.g., "reduced by 40%", "served 1M users")
    - explicit project sections
    """

    # Action verb hits
    action_hits = sum(
        len(re.findall(rf"\b{sig}\b", resume_text)) for sig in PROJECT_SIGNALS
    )

    # Quantification hits (numbers with %, x, k, M following)
    quant_hits = len(re.findall(r"\d+\s*(%|x\b|k\b|m\b|million|thousand|users|requests)", resume_text))

    # JD expects experience?
    jd_exp_required = bool(re.search(
        r"\b(\d+\+?\s*years?|experience|projects?|portfolio)\b", jd_text
    ))

    # Normalize
    action_score = min(1.0, action_hits / 10)
    quant_score  = min(1.0, quant_hits / 5)

    raw = (action_score * 0.5) + (quant_score * 0.5)

    if not jd_exp_required:
        raw = max(raw, 0.6)   # JD doesn't stress projects → floor the score

    explanation = (
        f"Found {action_hits} action-verb signals and "
        f"{quant_hits} quantified achievements in resume. "
        + ("JD expects project/experience evidence." if jd_exp_required
           else "JD does not heavily emphasise project experience.")
    )

    return DimensionScore(
        name="Projects & Experience", raw=raw, weighted=raw * weight,
        weight=weight, matched=[], missing=[],
        explanation=explanation,
    )


# ── Explanation builder ───────────────────────────────────────────────────────

def _build_explanation(total: int, dimensions: list[DimensionScore]) -> str:
    strongest = max(dimensions, key=lambda d: d.raw)
    weakest   = min(dimensions, key=lambda d: d.raw)

    if total >= 80:
        verdict = "Excellent fit."
    elif total >= 65:
        verdict = "Good fit with some gaps."
    elif total >= 50:
        verdict = "Moderate fit — targeted improvements recommended."
    else:
        verdict = "Significant gaps exist — resume needs tailoring."

    return (
        f"{verdict} "
        f"Strongest area: {strongest.name} ({strongest.raw:.0%}). "
        f"Biggest gap: {weakest.name} ({weakest.raw:.0%}). "
        f"Overall weighted score: {total}/100."
    )
