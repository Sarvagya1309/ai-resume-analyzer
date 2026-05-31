"""
ui/layout.py
Renders the page header and footer.
"""

import streamlit as st


def render_header():
    st.markdown(
        """
        <div class="hero-header">
            <div class="hero-badge">✦ AI-Powered</div>
            <h1 class="hero-title">Resume <span class="accent">Analyzer</span></h1>
            <p class="hero-subtitle">
                Upload your resume, paste a job description, and get instant AI-driven
                insights — match score, missing skills, strengths & tailored suggestions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        """
        <div class="footer">
            <p>Built with ❤️ using Streamlit &amp; Claude AI &nbsp;·&nbsp; 
            <span class="footer-accent">AI Resume Analyzer</span></p>
        </div>
        """,
        unsafe_allow_html=True,
    )
