"""
Result Renderer
---------------
Professional, clean result dashboard. No emojis. Card-based layout.
"""

import streamlit as st
import math

GRADE_COLORS = {
    "A+": "#0d6e3f",
    "A":  "#1a8a50",
    "B":  "#1a5fb4",
    "C":  "#b08700",
    "D":  "#c05c00",
    "F":  "#b02a2a",
    "N/A": "#6c757d"
}

GRADE_BG = {
    "A+": "#e6f4ed",
    "A":  "#eaf5ee",
    "B":  "#e8f0fb",
    "C":  "#fdf8e1",
    "D":  "#fff0e6",
    "F":  "#fce8e8",
    "N/A": "#f0f0f0"
}


def _css():
    st.markdown("""
    <style>
    /* ── Metric card ── */
    .metric-card {
        background: white;
        border: 1px solid #e8ecf2;
        border-radius: 12px;
        padding: 1.2rem 1.4rem;
        text-align: center;
        box-shadow: 0 1px 4px rgba(0,0,0,0.04);
    }
    .metric-label {
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.9px;
        color: #8492a6;
        margin-bottom: 0.4rem;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #0f2044;
        line-height: 1;
    }
    .metric-sub {
        font-size: 0.78rem;
        color: #a0aab8;
        margin-top: 0.25rem;
    }

    /* ── Grade badge ── */
    .grade-badge {
        display: inline-block;
        font-size: 2rem;
        font-weight: 800;
        padding: 0.3rem 1.2rem;
        border-radius: 10px;
        line-height: 1;
    }

    /* ── Progress bar ── */
    .progress-wrap {
        background: #eef0f5;
        border-radius: 8px;
        height: 10px;
        width: 100%;
        margin: 1rem 0 1.5rem 0;
        overflow: hidden;
    }
    .progress-fill {
        height: 100%;
        border-radius: 8px;
        transition: width 0.4s ease;
    }

    /* ── Section heading ── */
    .res-section-title {
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #8492a6;
        margin: 1.4rem 0 0.7rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 1px solid #eaecf2;
    }

    /* ── Keyword chips ── */
    .chip-present {
        display: inline-block;
        background: #eaf5ee;
        color: #1a6640;
        border: 1px solid #b7dfc9;
        border-radius: 20px;
        padding: 0.18rem 0.7rem;
        margin: 0.15rem;
        font-size: 0.78rem;
        font-weight: 500;
    }
    .chip-missing {
        display: inline-block;
        background: #fce8e8;
        color: #8b1a1a;
        border: 1px solid #f0b8b8;
        border-radius: 20px;
        padding: 0.18rem 0.7rem;
        margin: 0.15rem;
        font-size: 0.78rem;
        font-weight: 500;
    }

    /* ── Feedback pill ── */
    .pill-strength {
        background: #eaf5ee;
        border-left: 3px solid #1a8a50;
        border-radius: 0 8px 8px 0;
        padding: 0.55rem 0.9rem;
        margin-bottom: 0.4rem;
        font-size: 0.85rem;
        color: #0d4d2c;
    }
    .pill-improve {
        background: #fff8e1;
        border-left: 3px solid #c09000;
        border-radius: 0 8px 8px 0;
        padding: 0.55rem 0.9rem;
        margin-bottom: 0.4rem;
        font-size: 0.85rem;
        color: #6b4d00;
    }

    /* ── MCQ grid cell ── */
    .mcq-cell-ok {
        background: #eaf5ee;
        border: 1px solid #b7dfc9;
        border-radius: 8px;
        padding: 0.5rem;
        text-align: center;
        font-size: 0.82rem;
        margin-bottom: 0.4rem;
        color: #0d4d2c;
    }
    .mcq-cell-wrong {
        background: #fce8e8;
        border: 1px solid #f0b8b8;
        border-radius: 8px;
        padding: 0.5rem;
        text-align: center;
        font-size: 0.82rem;
        margin-bottom: 0.4rem;
        color: #6b0000;
    }

    /* ── Info panel ── */
    .info-panel {
        background: #f4f7fe;
        border: 1px solid #d5e0f7;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        font-size: 0.86rem;
        color: #2a3f6b;
        margin: 0.6rem 0;
    }
    .warn-panel {
        background: #fffbea;
        border: 1px solid #ffe080;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        font-size: 0.86rem;
        color: #6b4d00;
        margin: 0.6rem 0;
    }
    .error-panel {
        background: #fff0f0;
        border: 1px solid #f5b8b8;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        font-size: 0.86rem;
        color: #7a0000;
        margin: 0.6rem 0;
    }
    .success-panel {
        background: #eaf5ee;
        border: 1px solid #b7dfc9;
        border-radius: 10px;
        padding: 0.9rem 1.1rem;
        font-size: 0.86rem;
        color: #0d4d2c;
        margin: 0.6rem 0;
    }

    /* ── Code evaluation panel ── */
    .code-feedback-box {
        background: #f8fafc;
        border: 1px solid #e0e6f0;
        border-radius: 10px;
        padding: 1rem 1.2rem;
        font-size: 0.87rem;
        color: #2a3a55;
        margin: 0.5rem 0;
        line-height: 1.6;
    }

    /* ── Grade scale table row ── */
    .gs-cell {
        border-radius: 6px;
        padding: 0.4rem;
        text-align: center;
        font-size: 0.8rem;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)


def render_results(results: dict, extracted_text: str, total_marks: int, answer_type: str):
    _css()

    score = results.get("score", 0)
    percentage = results.get("percentage", 0)
    grade = results.get("grade", "N/A")
    wc = results.get("word_count", len(extracted_text.split()))

    g_color = GRADE_COLORS.get(grade, "#6c757d")
    g_bg    = GRADE_BG.get(grade, "#f0f0f0")

    pct_clamped = min(percentage, 100)
    bar_color = "#1a8a50" if pct_clamped >= 70 else ("#c09000" if pct_clamped >= 50 else "#b02a2a")

    # ── TOP METRIC ROW ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Score</div>
            <div class="metric-value">{score}<span style="font-size:1rem;color:#8492a6"> / {total_marks}</span></div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Grade</div>
            <div style="margin-top:0.2rem">
                <span class="grade-badge" style="background:{g_bg};color:{g_color}">{grade}</span>
            </div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Percentage</div>
            <div class="metric-value">{pct_clamped:.0f}<span style="font-size:1rem;color:#8492a6">%</span></div>
        </div>""", unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Word Count</div>
            <div class="metric-value">{wc}</div>
            <div class="metric-sub">words extracted</div>
        </div>""", unsafe_allow_html=True)

    # ── SCORE BAR ───────────────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="progress-wrap">
        <div class="progress-fill" style="width:{pct_clamped:.1f}%;background:{bar_color}"></div>
    </div>""", unsafe_allow_html=True)

    # ── TYPE-SPECIFIC DETAIL ─────────────────────────────────────────────────────
    if answer_type == "MCQ (Multiple Choice)":
        _render_mcq(results)
    elif answer_type in ["Theory / Descriptive", "Short Answer"]:
        _render_theory(results)
    elif answer_type == "Code / Programming":
        _render_code(results)

    # ── STRENGTHS & IMPROVEMENTS ─────────────────────────────────────────────────
    st.markdown('<div class="res-section-title">Feedback</div>', unsafe_allow_html=True)
    col_s, col_i = st.columns(2)

    with col_s:
        st.markdown("<div style='font-size:0.85rem;font-weight:600;color:#1a2640;margin-bottom:0.5rem'>Strengths</div>", unsafe_allow_html=True)
        strengths = results.get("strengths", [])
        if strengths:
            for s in strengths:
                st.markdown(f'<div class="pill-strength">{s}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="pill-improve">No specific strengths identified.</div>', unsafe_allow_html=True)

    with col_i:
        st.markdown("<div style='font-size:0.85rem;font-weight:600;color:#1a2640;margin-bottom:0.5rem'>Areas to Improve</div>", unsafe_allow_html=True)
        improvements = results.get("improvements", [])
        if improvements:
            for imp in improvements:
                st.markdown(f'<div class="pill-improve">{imp}</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="pill-strength">No major improvements needed.</div>', unsafe_allow_html=True)

    # ── GRADING BASIS ─────────────────────────────────────────────────────────────
    st.markdown('<div class="res-section-title">Grading Basis</div>', unsafe_allow_html=True)
    _render_grading_basis(results, answer_type)

    # ── GRADE SCALE ───────────────────────────────────────────────────────────────
    with st.expander("Grade Scale Reference"):
        scale = [("A+","90-100%"),("A","80-89%"),("B","70-79%"),("C","60-69%"),("D","50-59%"),("F","<50%")]
        cols = st.columns(6)
        for col, (g, r) in zip(cols, scale):
            c = GRADE_COLORS[g]
            bg = GRADE_BG[g]
            col.markdown(
                f"<div class='gs-cell' style='background:{bg};color:{c}'>{g}<br><span style='font-weight:400;font-size:0.72rem'>{r}</span></div>",
                unsafe_allow_html=True
            )


# ══════════════════════════════════════════════════════════════════════════════
#  MCQ
# ══════════════════════════════════════════════════════════════════════════════

def _render_mcq(results: dict):
    details = results.get("mcq_details", [])
    if not details:
        st.markdown(f'<div class="warn-panel">{results.get("error", "No MCQ details available.")}</div>', unsafe_allow_html=True)
        return

    correct = results.get("correct_count", 0)
    total_q = results.get("total_questions", len(details))

    st.markdown('<div class="res-section-title">Question Breakdown</div>', unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:0.85rem;color:#8492a6;margin-bottom:0.7rem'>{correct} correct out of {total_q} questions</div>", unsafe_allow_html=True)

    cols_per_row = 5
    rows = math.ceil(len(details) / cols_per_row)

    for row_i in range(rows):
        cols = st.columns(cols_per_row)
        for col_i in range(cols_per_row):
            idx = row_i * cols_per_row + col_i
            if idx < len(details):
                d = details[idx]
                with cols[col_i]:
                    cls = "mcq-cell-ok" if d["is_correct"] else "mcq-cell-wrong"
                    indicator = "Correct" if d["is_correct"] else "Wrong"
                    st.markdown(
                        f"<div class='{cls}'><b>Q{d['question']}</b><br>Yours: <b>{d['student']}</b><br>Key: <b>{d['correct']}</b><br><small>{indicator}</small></div>",
                        unsafe_allow_html=True
                    )


# ══════════════════════════════════════════════════════════════════════════════
#  THEORY / SHORT ANSWER
# ══════════════════════════════════════════════════════════════════════════════

def _render_theory(results: dict):
    kw = results.get("keyword_analysis", {})
    sem_score = results.get("semantic_score")
    sem_available = results.get("sem_available", False)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="res-section-title">Keyword Coverage</div>', unsafe_allow_html=True)
        matched = kw.get("matched", [])
        missing = kw.get("missing", [])
        total_kw = kw.get("total_keywords", 0)
        kw_score = kw.get("keyword_score", 0)

        if total_kw:
            st.markdown(
                f"<div style='font-size:0.85rem;color:#2a3a55;margin-bottom:0.6rem'>"
                f"<b>{len(matched)}</b> of <b>{total_kw}</b> keywords matched &nbsp;·&nbsp; "
                f"<b>{kw_score:.0f}%</b> coverage</div>",
                unsafe_allow_html=True
            )
            if matched:
                st.markdown("<div style='font-size:0.78rem;font-weight:600;color:#1a6640;margin-bottom:0.3rem'>Present</div>", unsafe_allow_html=True)
                chips = "".join([f'<span class="chip-present">{k}</span>' for k in matched])
                st.markdown(chips, unsafe_allow_html=True)
                st.markdown("")
            if missing:
                st.markdown("<div style='font-size:0.78rem;font-weight:600;color:#8b1a1a;margin-bottom:0.3rem;margin-top:0.5rem'>Missing</div>", unsafe_allow_html=True)
                chips = "".join([f'<span class="chip-missing">{k}</span>' for k in missing])
                st.markdown(chips, unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-panel">No keywords could be extracted from the reference.</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="res-section-title">Semantic Similarity</div>', unsafe_allow_html=True)
        if sem_available and sem_score is not None:
            bar_color = "#1a8a50" if sem_score >= 75 else ("#c09000" if sem_score >= 50 else "#b02a2a")
            st.markdown(
                f"<div style='font-size:2rem;font-weight:700;color:#0f2044'>{sem_score:.0f}<span style='font-size:1rem;color:#8492a6'>%</span></div>",
                unsafe_allow_html=True
            )
            st.markdown(f"""
            <div class="progress-wrap" style="margin-top:0.4rem;margin-bottom:0.8rem">
                <div class="progress-fill" style="width:{min(sem_score,100):.1f}%;background:{bar_color}"></div>
            </div>""", unsafe_allow_html=True)

            if sem_score >= 75:
                st.markdown('<div class="success-panel">High conceptual alignment with the reference answer.</div>', unsafe_allow_html=True)
            elif sem_score >= 50:
                st.markdown('<div class="warn-panel">Moderate alignment — some concepts may be missing or off-topic.</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-panel">Low alignment — the answer may be missing core concepts.</div>', unsafe_allow_html=True)

            st.markdown("<div style='font-size:0.78rem;color:#a0aab8;margin-top:0.5rem'>Measures conceptual closeness using AI sentence embeddings. A score of 70%+ is generally good.</div>", unsafe_allow_html=True)
        else:
            st.markdown('<div class="info-panel">Semantic analysis unavailable. Install <code>sentence-transformers</code> to enable.</div>', unsafe_allow_html=True)

    # Length analysis
    st.markdown('<div class="res-section-title">Answer Length</div>', unsafe_allow_html=True)
    lc1, lc2, lc3 = st.columns(3)
    wc = results.get("word_count", 0)
    ideal = results.get("ideal_length", "—")
    char_count = results.get("char_count", 0)

    lc1.markdown(f"<div class='metric-card'><div class='metric-label'>Student Words</div><div class='metric-value'>{wc}</div></div>", unsafe_allow_html=True)
    lc2.markdown(f"<div class='metric-card'><div class='metric-label'>Ideal Length</div><div class='metric-value' style='font-size:1.1rem;padding-top:0.3rem'>{ideal}</div></div>", unsafe_allow_html=True)
    lc3.markdown(f"<div class='metric-card'><div class='metric-label'>Characters</div><div class='metric-value'>{char_count}</div></div>", unsafe_allow_html=True)
    st.markdown("")

    if wc < 20:
        st.markdown('<div class="error-panel">Answer is very short. May indicate an incomplete response or OCR extraction issue.</div>', unsafe_allow_html=True)
    elif wc < 50:
        st.markdown('<div class="warn-panel">Answer is fairly brief. Consider elaborating for a higher score.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="success-panel">Answer length is adequate.</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CODE
# ══════════════════════════════════════════════════════════════════════════════

def _render_code(results: dict):
    ai_evaluated = results.get("ai_evaluated", False)

    if ai_evaluated:
        st.markdown('<div class="res-section-title">AI Code Evaluation</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="code-feedback-box">{results.get("overall_feedback", "")}</div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            logic_ok = results.get("logic_correct")
            if logic_ok is True:
                st.markdown('<div class="success-panel">Logic is correct</div>', unsafe_allow_html=True)
            elif logic_ok is False:
                st.markdown('<div class="error-panel">Logic has issues</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="info-panel">Logic correctness could not be determined</div>', unsafe_allow_html=True)

            syntax_issues = results.get("syntax_issues", [])
            st.markdown("<div style='font-size:0.82rem;font-weight:600;color:#1a2640;margin:0.7rem 0 0.3rem'>Syntax Issues</div>", unsafe_allow_html=True)
            if syntax_issues:
                for issue in syntax_issues:
                    st.markdown(f"<div class='error-panel' style='margin-bottom:0.3rem'>{issue}</div>", unsafe_allow_html=True)
            else:
                st.markdown('<div class="success-panel">No syntax issues detected</div>', unsafe_allow_html=True)

            logic_issues = results.get("logic_issues", [])
            st.markdown("<div style='font-size:0.82rem;font-weight:600;color:#1a2640;margin:0.7rem 0 0.3rem'>Logic Issues</div>", unsafe_allow_html=True)
            if logic_issues:
                for issue in logic_issues:
                    st.markdown(f"<div class='warn-panel' style='margin-bottom:0.3rem'>{issue}</div>", unsafe_allow_html=True)
            else:
                st.markdown('<div class="success-panel">No logic issues detected</div>', unsafe_allow_html=True)

        with col2:
            good = results.get("good_points", [])
            st.markdown("<div style='font-size:0.82rem;font-weight:600;color:#1a2640;margin-bottom:0.3rem'>What You Did Well</div>", unsafe_allow_html=True)
            if good:
                for g in good:
                    st.markdown(f'<div class="pill-strength">{g}</div>', unsafe_allow_html=True)

            improvements = results.get("improvements", [])
            st.markdown("<div style='font-size:0.82rem;font-weight:600;color:#1a2640;margin:0.7rem 0 0.3rem'>Specific Fixes Needed</div>", unsafe_allow_html=True)
            if improvements:
                for imp in improvements:
                    st.markdown(f'<div class="pill-improve">{imp}</div>', unsafe_allow_html=True)

        expected = results.get("expected_approach", "")
        if expected:
            st.markdown('<div class="res-section-title">Expected Approach</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="info-panel">{expected}</div>', unsafe_allow_html=True)

        ocr_note = results.get("ocr_note", "")
        if ocr_note:
            st.markdown(f"<div style='font-size:0.78rem;color:#a0aab8;margin-top:0.5rem'>OCR note: {ocr_note}</div>", unsafe_allow_html=True)

    else:
        st.markdown('<div class="warn-panel">Full AI evaluation is unavailable — showing basic structural check. Add a valid Groq API key to enable full evaluation.</div>', unsafe_allow_html=True)
        good = results.get("good_points", [])
        if good:
            st.markdown("<div style='font-size:0.85rem;font-weight:600;color:#1a2640;margin-bottom:0.4rem'>Code structure elements found</div>", unsafe_allow_html=True)
            for g in good:
                st.markdown(f'<div class="pill-strength">{g}</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  GRADING BASIS
# ══════════════════════════════════════════════════════════════════════════════

def _render_grading_basis(results: dict, answer_type: str):
    if answer_type == "MCQ (Multiple Choice)":
        st.markdown("""
        | Component | Weight | Detail |
        |---|---|---|
        | Correct answers | 100% | Each correct option earns equal marks |
        | Partial credit | None | No partial credit for MCQs |
        """)

    elif answer_type in ["Theory / Descriptive", "Short Answer"]:
        sem_available = results.get("sem_available", False)
        if sem_available:
            st.markdown("""
            | Component | Weight | Detail |
            |---|---|---|
            | Keyword matching | 50% | Presence of key concepts from the reference |
            | Semantic similarity | 50% | Conceptual closeness via AI sentence embeddings |
            | Length penalty | Modifier | Answers under 25% of reference length are capped at 40% |
            """)
        else:
            st.markdown("""
            | Component | Weight | Detail |
            |---|---|---|
            | Keyword matching | 100% | Presence of key concepts from the reference |
            | Length penalty | Modifier | Answers under 25% of reference length are capped at 40% |
            """)
            st.markdown('<div class="info-panel">Install <code>sentence-transformers</code> to enable semantic similarity scoring.</div>', unsafe_allow_html=True)

    elif answer_type == "Code / Programming":
        if results.get("ai_evaluated"):
            st.markdown("""
            | Component | Weight | Detail |
            |---|---|---|
            | Logic correctness | 50% | Does the code solve the stated problem? |
            | Syntax quality | 25% | Correct language syntax and structure |
            | Code style & approach | 25% | Clarity, efficiency, best practices |
            """)
            st.markdown('<div class="info-panel">Evaluated by Groq LLaMA 3.3 — OCR noise is accounted for by the model.</div>', unsafe_allow_html=True)
        else:
            st.markdown("""
            | Component | Detail |
            |---|---|
            | Structural checks | Presence of functions, loops, conditions, variables |
            """)
