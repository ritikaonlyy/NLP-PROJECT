"""
OCR Engine
----------
Uses Groq Vision (Llama 3.2) for fast, accurate text extraction from
handwritten answer images. No local Tesseract installation required.
"""

import base64
import io
import os
import streamlit as st

try:
    from groq import Groq
    _GROQ_AVAILABLE = True
except ImportError:
    _GROQ_AVAILABLE = False

from PIL import Image


def _pil_to_base64(pil_img: Image.Image) -> tuple[str, str]:
    """Convert a PIL image to a base64 string and return (base64_str, mime_type)."""
    # Convert to RGB to ensure compatibility
    pil_img = pil_img.convert("RGB")
    buffer = io.BytesIO()
    pil_img.save(buffer, format="JPEG", quality=90)
    b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return b64, "image/jpeg"


def _get_groq_client():
    """Get Groq client using API key from Streamlit secrets or env var."""
    if not _GROQ_AVAILABLE:
        return None
    api_key = ""
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except Exception:
        api_key = os.environ.get("GROQ_API_KEY", "")
    if not api_key:
        return None
    return Groq(api_key=api_key)


def extract_text_from_image(pil_img: Image.Image) -> str:
    """
    Extract text from a PIL image using Groq Vision (Llama 3.2).
    Returns the extracted string. Falls back with an error message on failure.
    """
    client = _get_groq_client()

    if not client:
        return "[OCR Error: GROQ_API_KEY not set. Add it to .streamlit/secrets.toml]"

    try:
        b64_image, mime_type = _pil_to_base64(pil_img)

        response = client.chat.completions.create(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "You are an expert OCR system specializing in handwritten academic answer sheets. "
                                "Extract ALL text from this image exactly as written, preserving:\n"
                                "- The original structure and paragraphs\n"
                                "- All numbers, formulas, and special characters\n"
                                "- Code syntax if it appears to be programming code\n"
                                "- MCQ answer choices (e.g. 1-A, 2-C)\n\n"
                                "Do NOT summarize, interpret, or add anything. "
                                "Return ONLY the extracted text with no preamble or explanation."
                            )
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{b64_image}"
                            }
                        }
                    ]
                }
            ],
            temperature=0.1,
            max_tokens=2048,
        )

        extracted = response.choices[0].message.content.strip()
        return extracted

    except Exception as e:
        return f"[OCR Error: {str(e)}]"
