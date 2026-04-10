import streamlit as st
from PIL import Image
import time

from ocr_engine import extract_text_from_image
from evaluator import evaluate_answer
from result_renderer import render_results

st.set_page_config(
    page_title="Answer Evaluator",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Hide Streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }

    /* ── Page background ── */
    .stApp { background: #f4f6f9; }

    /* ── Top header bar ── */
    .page-header {
        background: linear-gradient(135deg, #0f2044 0%, #1a3a6b 100%);
        border-radius: 14px;
        padding: 2rem 2.5rem;
        margin-bottom: 2rem;
        color: white;
    }
    .page-header h1 {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.3rem 0;
        letter-spacing: -0.3px;
        color: white;
    }
    .page-header p {
        margin: 0;
        color: rgba(255,255,255,0.65);
        font-size: 0.92rem;
        font-weight: 400;
    }

    /* ── Section labels ── */
    .section-label {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #8492a6;
        margin-bottom: 0.5rem;
    }
    .section-title {
        font-size: 1.05rem;
        font-weight: 600;
        color: #1a2640;
        margin-bottom: 1rem;
    }

    /* ── Cards ── */
    .card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid #e8ecf2;
        margin-bottom: 1rem;
        box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    }

    /* ── Upload zone ── */
    .stFileUploader > div {
        border: 2px dashed #d0d9e8 !important;
        border-radius: 10px !important;
        background: #f8fafc !important;
    }
    .stFileUploader > div:hover {
        border-color: #1a3a6b !important;
        background: #f0f4ff !important;
    }

    /* ── Selectbox & inputs ── */
    .stSelectbox > div > div,
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stTextArea > div > div > textarea {
        border-radius: 8px !important;
        border-color: #dde3ee !important;
        font-size: 0.9rem !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* ── Evaluate button ── */
    .stButton > button {
        background: linear-gradient(135deg, #0f2044, #1a3a6b) !important;
        color: white !important;
        border: none !important;
        border-radius: 9px !important;
        padding: 0.65rem 2rem !important;
        font-size: 0.92rem !important;
        font-weight: 600 !important;
        width: 100% !important;
        letter-spacing: 0.2px !important;
        transition: opacity 0.2s !important;
        font-family: 'Inter', sans-serif !important;
    }
    .stButton > button:hover {
        opacity: 0.88 !important;
    }

    /* ── Divider ── */
    hr { border-color: #eaecf2 !important; }

    /* ── Result area header ── */
    .results-header {
        font-size: 1.3rem;
        font-weight: 700;
        color: #0f2044;
        margin-bottom: 0.2rem;
        letter-spacing: -0.2px;
    }
    .results-sub {
        font-size: 0.85rem;
        color: #8492a6;
        margin-bottom: 1.5rem;
    }

    /* ── Answer type badge ── */
    .type-badge {
        display: inline-block;
        background: #eef2ff;
        color: #3b5bdb;
        border-radius: 20px;
        padding: 0.2rem 0.8rem;
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.3px;
    }

    /* ── Helper hint text ── */
    .hint-text {
        font-size: 0.8rem;
        color: #a0aab8;
        margin-top: 0.25rem;
        margin-bottom: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="page-header">
    <h1>Answer Evaluation System</h1>
    <p>Upload a handwritten answer image and a reference to receive a detailed AI-powered assessment.</p>
</div>
""", unsafe_allow_html=True)

# ── ANSWER TYPE ─────────────────────────────────────────────────────────────────
col_type, col_spacer = st.columns([2, 1])
with col_type:
    st.markdown('<div class="section-label">Evaluation Mode</div>', unsafe_allow_html=True)
    answer_type = st.selectbox(
        "Answer type",
        ["Theory / Descriptive", "MCQ (Multiple Choice)", "Code / Programming", "Short Answer"],
        label_visibility="collapsed"
    )

st.divider()

# ── UPLOAD PANELS ───────────────────────────────────────────────────────────────
left, right = st.columns(2, gap="large")

with left:
    st.markdown('<div class="section-label">Student Answer</div>', unsafe_allow_html=True)
    st.markdown('<div class="hint-text">Upload a photo or scan of the handwritten answer sheet</div>', unsafe_allow_html=True)
    student_file = st.file_uploader(
        "Upload image",
        type=["jpg", "jpeg", "png", "webp", "bmp"],
        key="student_upload",
        label_visibility="collapsed"
    )
    if student_file:
        img = Image.open(student_file)
        st.image(img, caption="Student's answer", use_container_width=True)

with right:
    st.markdown('<div class="section-label">Reference / Instructions</div>', unsafe_allow_html=True)

    if answer_type == "MCQ (Multiple Choice)":
        st.markdown('<div class="hint-text">Paste the correct options — e.g. 1-A  2-C  3-B  4-D</div>', unsafe_allow_html=True)
        reference_text = st.text_area(
            "MCQ answer key",
            placeholder="1-A\n2-C\n3-B\n4-D\n5-A",
            height=180,
            label_visibility="collapsed"
        )
    elif answer_type == "Theory / Descriptive":
        st.markdown('<div class="hint-text">Enter keywords or paste a full model answer</div>', unsafe_allow_html=True)
        reference_text = st.text_area(
            "Keywords / model answer",
            placeholder="e.g. photosynthesis, chlorophyll, light energy, glucose, oxygen\n\nOR paste a full model answer here.",
            height=180,
            label_visibility="collapsed"
        )
    elif answer_type == "Code / Programming":
        st.markdown('<div class="hint-text">Describe the task — the AI generates evaluation criteria automatically</div>', unsafe_allow_html=True)
        reference_text = st.text_area(
            "Topic description",
            placeholder="e.g. Write a Python function that reverses a string using slicing.\n\nOR: Implement a linked list with insert and delete in C++.",
            height=180,
            label_visibility="collapsed"
        )
    else:
        st.markdown('<div class="hint-text">Provide the correct answer or key points expected</div>', unsafe_allow_html=True)
        reference_text = st.text_area(
            "Correct answer / key points",
            placeholder="Enter the correct answer or expected key points here.",
            height=180,
            label_visibility="collapsed"
        )

    col_subj, col_marks = st.columns(2)
    with col_subj:
        st.markdown('<div class="hint-text">Subject (optional)</div>', unsafe_allow_html=True)
        subject = st.text_input("Subject", placeholder="e.g. Biology, Python", label_visibility="collapsed")
    with col_marks:
        st.markdown('<div class="hint-text">Total marks</div>', unsafe_allow_html=True)
        total_marks = st.number_input("Total marks", min_value=1, max_value=100, value=10, label_visibility="collapsed")

st.divider()

# ── EVALUATE BUTTON ─────────────────────────────────────────────────────────────
_, btn_col, _ = st.columns([1.5, 2, 1.5])
with btn_col:
    evaluate_clicked = st.button("Evaluate Answer", use_container_width=True)

if evaluate_clicked:
    if not student_file:
        st.error("Please upload the student's answer image.")
    elif not reference_text.strip():
        st.error("Please fill in the reference / instructions section.")
    else:
        st.divider()
        st.markdown('<div class="results-header">Evaluation Results</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="results-sub">Answer type: <span class="type-badge">{answer_type}</span></div>', unsafe_allow_html=True)

        with st.spinner("Extracting text from image..."):
            t0 = time.time()
            student_img = Image.open(student_file)
            extracted_text = extract_text_from_image(student_img)
            ocr_time = round(time.time() - t0, 2)

        if not extracted_text.strip() or extracted_text.startswith("[OCR Error"):
            st.error(f"Could not extract text from the image. {extracted_text}")
        else:
            with st.expander("Extracted Text from Image", expanded=False):
                st.text_area("", extracted_text, height=150, disabled=True)
                st.caption(f"Extracted in {ocr_time}s")

            with st.spinner("Analysing and scoring the answer..."):
                results = evaluate_answer(
                    student_text=extracted_text,
                    reference=reference_text,
                    answer_type=answer_type,
                    subject=subject,
                    total_marks=total_marks
                )

            render_results(results, extracted_text, total_marks, answer_type)
