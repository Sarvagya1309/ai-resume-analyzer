# 🎯 AI Resume Analyzer

A recruiter-style resume analysis dashboard built with **Streamlit** and **Claude AI**.
Compares your resume against any job description and returns a weighted match score,
skill gap analysis, and AI-generated improvement suggestions.

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io)

---

## ✨ Features

- **Weighted Scoring** — 5-dimension analysis (skills, keywords, soft skills, education, projects)
- **Skill Match** — matched vs. missing skills extracted from both documents
- **AI Suggestions** — rule-based tips across 5 categories (no extra API cost)
- **Claude AI Insights** — qualitative strengths, improvements, and quick wins
- **Recruiter Dashboard** — sidebar navigation, metric cards, progress bars, letter grade

---

## 📁 Project Structure

```
ai_resume_analyzer/
│
├── app.py                        ← Entry point (Streamlit Cloud looks for this)
├── requirements.txt              ← Pinned dependencies
├── .gitignore                    ← Excludes secrets and cache
│
├── .streamlit/
│   ├── config.toml               ← Theme + server settings
│   └── secrets.toml              ← LOCAL ONLY — never commit
│
├── ui/
│   ├── sidebar.py                ← Navigation + session status
│   ├── style.css                 ← Full dark-theme CSS
│   ├── layout.py                 ← Shared header/footer helpers
│   └── pages/
│       ├── home.py               ← Upload + analyze (Dashboard)
│       ├── analysis.py           ← Score breakdown, skills, AI assessment
│       ├── suggestions.py        ← Rule-based improvement tips (5 categories)
│       └── architecture.py       ← Interview-ready system explanation
│
└── utils/
    ├── pdf_reader.py             ← pdfplumber text extraction
    ├── keyword_extractor.py      ← N-gram keyword extraction (pure Python)
    ├── scorer.py                 ← 5-dimension weighted scoring engine
    ├── analyzer.py               ← Hybrid pipeline (scorer + Claude API)
    └── suggestions.py            ← Rule-based suggestion engine
```

---

## 🚀 Deploy on Streamlit Cloud (5 Steps)

### 1. Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/ai-resume-analyzer.git
git push -u origin main
```

> ⚠️ Make sure `.streamlit/secrets.toml` is in `.gitignore` before pushing.

### 2. Connect on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click **"New app"**
3. Select your GitHub repo and branch
4. Set **Main file path** to `app.py`
5. Click **"Deploy"**

### 3. Add your API key (Secrets)

In Streamlit Cloud → your app → **⚙️ Settings → Secrets**, paste:

```toml
ANTHROPIC_API_KEY = "sk-ant-your-real-key-here"
```

Click **Save**. The app restarts automatically.

### 4. Done ✅

Your app is live at:
```
https://YOUR_USERNAME-ai-resume-analyzer-app-XXXX.streamlit.app
```

---

## 💻 Run Locally

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/ai-resume-analyzer.git
cd ai-resume-analyzer

# 2. Virtual environment
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add API key to secrets
echo 'ANTHROPIC_API_KEY = "sk-ant-your-key"' > .streamlit/secrets.toml

# 5. Run
streamlit run app.py
```

Open at **http://localhost:8501**

---

## ⚙️ Scoring Architecture

| Dimension | Weight | Method |
|---|---|---|
| Technical Skills | 40% | Set overlap (Jaccard + bonus) |
| Keyword Relevance | 25% | TF-weighted cosine similarity |
| Soft Skills | 15% | Set match with partial credit |
| Education | 12% | Degree level + field overlap |
| Projects & Experience | 8% | Action verb + quantification regex |

---

## 🔑 Environment Variables

| Variable | Where to set | Required |
|---|---|---|
| `ANTHROPIC_API_KEY` | Streamlit Cloud Secrets or `.streamlit/secrets.toml` | ✅ Yes |

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| streamlit | 1.45.0 | Web UI framework |
| anthropic | 0.51.0 | Claude AI API |
| pdfplumber | 0.11.6 | PDF text extraction |
| pdfminer.six | 20231228 | pdfplumber dependency |
| Pillow | 11.2.1 | Image handling |

---

## ⚠️ Limitations

- Text-based PDFs only (scanned/image PDFs return empty text)
- English resumes only
- Skill taxonomy covers ~120 tech skills (niche domains may score lower)

## 🚀 Future Enhancements

- OCR support for scanned PDFs (Tesseract)
- Semantic skill matching via sentence embeddings
- Multi-JD comparison mode
- Resume export with applied suggestions
