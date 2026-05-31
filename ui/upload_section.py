"""
ui/upload_section.py
Renders the PDF upload widget and job description text area.
Returns extracted resume text and raw JD string.
"""

import streamlit as st
from utils.pdf_reader import extract_text_from_pdf


def render_upload_section():
    """
    Render two-column input section.

    Returns:
        resume_text (str): Text extracted from the uploaded PDF (or "").
        job_description (str): Raw text pasted by the user.
    """
    st.markdown("<div class='section-title'>📋 Input Details</div>", unsafe_allow_html=True)

    col_left, col_right = st.columns(2, gap="large")

    # ── Left column: PDF upload ───────────────────────────────────────────────
    with col_left:
        st.markdown(
            "<div class='card-label'>📄 Upload Your Resume <span class='tag'>PDF</span></div>",
            unsafe_allow_html=True,
        )
        uploaded_file = st.file_uploader(
            label="Resume PDF",
            type=["pdf"],
            help="Upload a PDF version of your resume.",
            label_visibility="collapsed",
        )

        resume_text = ""
        if uploaded_file:
            resume_text = extract_text_from_pdf(uploaded_file)
            if resume_text:
                st.success(f"✅ Resume loaded — {len(resume_text.split())} words extracted.")
                with st.expander("👁️ Preview extracted text"):
                    st.text_area(
                        "Extracted Resume Text",
                        resume_text,
                        height=200,
                        disabled=True,
                        label_visibility="collapsed",
                    )
            else:
                st.error("❌ Could not extract text. Make sure the PDF is not scanned/image-only.")

    # ── Right column: Job description ─────────────────────────────────────────
    with col_right:
        st.markdown(
            "<div class='card-label'>💼 Paste Job Description</div>",
            unsafe_allow_html=True,
        )
        job_description = st.text_area(
            label="Job Description",
            placeholder="Paste the full job description here — including required skills, responsibilities, and qualifications...",
            height=260,
            label_visibility="collapsed",
        )
        if job_description.strip():
            word_count = len(job_description.split())
            st.caption(f"📝 {word_count} words · Ready to analyze")

    return resume_text, job_description
