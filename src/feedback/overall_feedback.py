# overall_feedback.py

import ollama


def generate_overall_feedback(
    total_score,
    total_marks,
    percentage,
    results_summary
):

    prompt = f"""
You are an educational feedback assistant for an automated marking system.

You are given:
Overall Score:
{round(total_score,2)} / {round(total_marks,2)}
Percentage:
{percentage}%
Question-Level Summary:
{results_summary}
--------------------------------------------------
Your task is to write a concise overall evaluation of the student's performance.
The question-level summary is provided only to identify overall performance patterns.
Do NOT repeat the detailed feedback for individual questions.
Do NOT mention specific questions, concepts, or answers.
Instead, summarize the student's overall strengths and areas for improvement.
Performance Guide
90–100%
Outstanding understanding with consistently accurate answers.

80–89%
Very good understanding with only minor weaknesses.

70–79%
Good understanding with some incomplete or inaccurate responses.

60–69%
Satisfactory understanding but noticeable gaps remain.

50–59%
Basic understanding with several missing concepts.

Below 50%
Limited understanding with significant conceptual gaps.

Instructions

1. Use BOTH the overall percentage and the question-level summary.
2. Identify overall performance patterns.
3. Mention consistency of understanding when appropriate.
4. Mention whether mistakes were occasional or frequent.
5. Keep the feedback encouraging and professional.
6. Do not mention marks, percentages, question numbers, concepts, or reference answers.
7. Do not recommend specific study topics.
8. Do not repeat individual question feedback.

Return EXACTLY this format:

Strengths:
- ...
- ...

Weaknesses:
- ...
- ...

Rules

- Write ONE or TWO bullet points under each heading.
- Each bullet should contain one concise sentence.
- Keep the feedback general and personalized.
- Return ONLY the two sections.
"""

    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"].strip()