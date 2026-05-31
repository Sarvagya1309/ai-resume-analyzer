"""
utils/pdf_reader.py
Handles PDF file reading and text extraction.
"""

import pdfplumber


def extract_text_from_pdf(uploaded_file) -> str:
    """
    Extract all text from an uploaded PDF file.

    Args:
        uploaded_file: Streamlit UploadedFile object

    Returns:
        Extracted text as a single string, or empty string on failure.
    """
    text_parts = []

    try:
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        return ""

    return "\n".join(text_parts).strip()
