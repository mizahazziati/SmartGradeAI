import os
import re
import pandas as pd
from functools import wraps
from flask import session, redirect, url_for, flash

_topic_data = None


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


def lecturer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('user_role') != 'lecturer':
            flash('Access restricted to lecturers.', 'danger')
            return redirect(url_for('student.dashboard'))
        return f(*args, **kwargs)
    return decorated


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('user_role') != 'student':
            flash('Access restricted to students.', 'danger')
            return redirect(url_for('lecturer.dashboard'))
        return f(*args, **kwargs)
    return decorated


def parse_overall_feedback(text):
    """Split raw LLM feedback into (strengths_list, weaknesses_list).

    Strategy: split the whole text at the "Weaknesses" heading so the two
    halves are completely independent — no lookaheads that depend on the
    next section being present.
    """
    if not text:
        return [], []

    # ── Step 1: divide at "Weaknesses" heading ────────────────────────────
    # Handles: "Weaknesses:", "**Weaknesses**:", "### Weaknesses", etc.
    _WEAKNESS_HDR = re.compile(
        r'\n*(?:#{1,3}\s*\d*\.?\s*)?(?:\*\*)?Weaknesses(?:\*\*)?[:\s]*\n',
        re.IGNORECASE
    )
    parts = _WEAKNESS_HDR.split(text, maxsplit=1)
    strengths_block = parts[0]
    weaknesses_block = parts[1] if len(parts) == 2 else ''

    # ── Step 2: strip everything before/including "Strengths" heading ─────
    s_header = re.search(
        r'(?:#{1,3}\s*\d*\.?\s*)?(?:\*\*)?Strengths(?:\*\*)?[:\s]*\n',
        strengths_block, re.IGNORECASE
    )
    if s_header:
        strengths_block = strengths_block[s_header.end():]

    # ── Step 3: strip trailing sections (Recommendations, etc.) ───────────
    _EXTRA_HDR = re.compile(
        r'\n*(?:#{1,3}\s*\d*\.?\s*)?(?:\*\*)?Recommendations(?:\*\*)?[:\s]*\n',
        re.IGNORECASE
    )
    weaknesses_block = _EXTRA_HDR.split(weaknesses_block, maxsplit=1)[0]

    # ── Step 4: extract bullet points from each block ─────────────────────
    def extract_bullets(block):
        lines = []
        for raw in block.split('\n'):
            line = raw.strip().lstrip('-*•').strip()
            # Skip blank lines and any stray heading lines
            if line and not re.match(r'^#{1,3}', line):
                lines.append(line)
        return lines

    return extract_bullets(strengths_block), extract_bullets(weaknesses_block)


def get_topic_data():
    global _topic_data
    if _topic_data is not None:
        return _topic_data

    csv_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        'data', 'processed', 'cleaned_dataset.csv'
    )
    try:
        df = pd.read_csv(csv_path)
        data = {}
        for _, row in df.iterrows():
            topic = str(row['topic']).strip()
            subtopic = str(row['subtopic']).strip()
            if topic not in data:
                data[topic] = set()
            data[topic].add(subtopic)
        _topic_data = {t: sorted(list(s)) for t, s in sorted(data.items())}
    except Exception:
        _topic_data = {}

    return _topic_data
