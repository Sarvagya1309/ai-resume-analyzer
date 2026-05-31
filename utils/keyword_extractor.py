"""
utils/keyword_extractor.py

Extracts structured keywords from raw text using simple NLP rules + curated
skill dictionaries — no heavy ML dependencies needed.

Exported:
    extract_keywords(text)  → dict with keys: skills, tools, education, roles, soft_skills
"""

import re
from collections import Counter

# ── Curated skill taxonomy ─────────────────────────────────────────────────────

TECH_SKILLS = {
    # Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
    "kotlin", "swift", "r", "scala", "php", "ruby", "bash", "shell", "sql",
    "html", "css", "dart", "matlab",

    # Frameworks / Libraries
    "react", "angular", "vue", "next.js", "nuxt", "django", "flask", "fastapi",
    "spring", "express", "node.js", "tensorflow", "pytorch", "keras", "scikit-learn",
    "pandas", "numpy", "opencv", "hugging face", "langchain", "streamlit",

    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "github actions", "ci/cd", "linux", "nginx", "apache",

    # Databases
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "sqlite",
    "cassandra", "dynamodb", "bigquery", "snowflake",

    # Data / ML
    "machine learning", "deep learning", "nlp", "computer vision", "data science",
    "data engineering", "etl", "spark", "hadoop", "airflow", "dbt", "tableau",
    "power bi", "excel", "data analysis", "statistics", "a/b testing",

    # Other
    "rest api", "graphql", "microservices", "agile", "scrum", "git", "jira",
    "blockchain", "cybersecurity", "penetration testing",
}

SOFT_SKILLS = {
    "communication", "leadership", "teamwork", "problem solving", "critical thinking",
    "time management", "adaptability", "creativity", "collaboration", "mentoring",
    "project management", "stakeholder management", "presentation", "negotiation",
    "analytical", "detail-oriented", "self-motivated", "multitasking",
}

EDUCATION_KEYWORDS = {
    # Degrees
    "bachelor", "master", "phd", "doctorate", "associate", "b.sc", "m.sc",
    "b.tech", "m.tech", "mba", "b.e", "m.e",
    # Fields
    "computer science", "information technology", "software engineering",
    "data science", "artificial intelligence", "electrical engineering",
    "mathematics", "statistics", "physics", "business administration",
    "finance", "economics", "mechanical engineering",
}

SENIORITY_ROLES = {
    "intern", "junior", "senior", "lead", "staff", "principal", "manager",
    "director", "vp", "head of", "architect", "engineer", "developer",
    "analyst", "scientist", "consultant", "specialist", "coordinator",
}


def _normalize(text: str) -> str:
    """Lowercase, strip punctuation except dots/slashes (for version nums)."""
    text = text.lower()
    text = re.sub(r"[^\w\s\.\/\+#]", " ", text)
    return text


def _ngrams(tokens: list, n: int) -> list:
    return [" ".join(tokens[i : i + n]) for i in range(len(tokens) - n + 1)]


def extract_keywords(text: str) -> dict:
    """
    Parse text and return a structured dict:
    {
        "skills":      set of technical skill strings,
        "soft_skills": set of soft skill strings,
        "education":   set of education-related strings,
        "roles":       set of role/seniority strings,
        "all_tokens":  Counter of all meaningful words (for TF weighting),
    }
    """
    norm = _normalize(text)
    tokens = norm.split()

    # Build unigrams + bigrams + trigrams for multi-word matching
    all_ngrams = (
        tokens
        + _ngrams(tokens, 2)
        + _ngrams(tokens, 3)
    )

    found_skills      = {ng for ng in all_ngrams if ng in TECH_SKILLS}
    found_soft        = {ng for ng in all_ngrams if ng in SOFT_SKILLS}
    found_education   = {ng for ng in all_ngrams if ng in EDUCATION_KEYWORDS}
    found_roles       = {ng for ng in all_ngrams if ng in SENIORITY_ROLES}

    # Token frequency (remove stop words for weight calc)
    stop_words = {
        "the","a","an","and","or","in","on","at","to","for","of","with",
        "is","are","was","were","be","been","have","has","had","do","does",
        "did","will","would","could","should","may","might","can","that",
        "this","it","its","we","you","they","he","she","i","my","our",
        "your","their","not","but","from","by","as","if","so","up","out",
    }
    meaningful_tokens = [t for t in tokens if t not in stop_words and len(t) > 2]
    token_freq = Counter(meaningful_tokens)

    return {
        "skills":      found_skills,
        "soft_skills": found_soft,
        "education":   found_education,
        "roles":       found_roles,
        "all_tokens":  token_freq,
    }
