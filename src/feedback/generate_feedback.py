# generate_feedback.py

import ollama


def generate_feedback(
    question,
    student_answer,
    reference_answer,
    similarity,
    score,
    max_marks,
    context
):
    if isinstance(context, list):
        context_text = "\n\n".join(context)
    else:
        context_text = context

    prompt = f"""
You are an educational feedback assistant for an automated marking system in the Computer Science domain.
Your task is to generate constructive feedback for a student's answer.
Evaluate the student's answer ONLY by comparing it with the provided reference answer and the retrieved lecture note.
The reference answer is the primary marking guide.
The retrieved lecture note is supporting evidence that confirms the concepts in the reference answer.
Never use external knowledge.
--------------------------------------------------
Question
{question}
Student Answer
{student_answer}
Reference Answer
{reference_answer}
Retrieved Lecture Note
{context_text}
Evaluation Guidelines
Evaluate ONLY the student's conceptual understanding.
Focus on the MEANING of the answer rather than the exact wording.
A student's answer should be considered CORRECT if it expresses the same concept as the reference answer, even when it:
• uses different wording
• uses synonyms
• paraphrases the reference answer
• is shorter but still conveys all essential concepts

Do NOT classify an answer as partially correct or incorrect simply because it is worded differently.
Only classify an answer as PARTIALLY CORRECT if:
• one or more important concepts are missing
• some concepts are vague or incomplete
• the explanation is only partially accurate

Only classify an answer as INCORRECT if:
• it contains incorrect concepts
• it contradicts the expected concept
• it identifies the wrong concept entirely

Follow these reasoning steps internally.
DO NOT output these steps.
Step 1
Identify the essential concepts from the reference answer.
Step 2
Use the retrieved lecture note to confirm those concepts.
Step 3
Compare the student's answer with those concepts based on meaning, NOT wording.
Step 4
Determine whether the answer is:
• Correct
• Partially Correct
• Incorrect
Step 5
Generate constructive educational feedback.

Rules
• Evaluate conceptual understanding only.
• Ignore grammar, spelling and writing style.
• Treat semantically equivalent expressions as correct.
• Focus on meaning rather than wording.
• Do not penalize paraphrased answers.
• Never assume concepts that are not present.
• Never invent missing concepts.
• Never use external knowledge.
• Never mention the retrieved lecture note.
• Never mention the reference answer.
• Never quote the student's answer.
• Never quote the reference answer.
• Never mention similarity scores or marks.

Feedback Instructions

If the answer is CORRECT
• Clearly state that the student's answer correctly explains the concept.
• Briefly acknowledge the important concepts that are correctly included.
• Do NOT invent missing information simply because the wording differs.
• Keep the feedback positive but objective.

Example:
"Your answer correctly explains the main concept and includes the essential ideas using appropriate wording."

If the answer is PARTIALLY CORRECT
• State that the student demonstrates partial understanding.
• Explain which important concept(s) are missing or incomplete.
• If necessary, briefly clarify the missing concept.
• Do not exaggerate minor omissions.

Example:
"Your answer demonstrates a good understanding of the main concept, but an important idea is missing, making the explanation incomplete."

If the answer is INCORRECT
• Clearly explain why the answer is incorrect.
• Identify the incorrect or contradictory concept.
• Briefly explain the correct concept in simple educational language.
• Focus on helping the student understand the misconception rather than simply pointing out the error.

Example:
"Your answer is incorrect because it describes a different concept. AI is a branch of computer science that focuses on developing systems capable of exhibiting intelligent behaviour."

Output Requirements
• Write ONE paragraph.
• Use 2–4 concise sentences.
• Be encouraging but objective.
• Focus only on conceptual understanding.
• Reinforce the correct concept when necessary.
• Do not provide study advice.
• Do not recommend further reading.
• Do not ask questions.
• Return ONLY the feedback paragraph.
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

    feedback = response["message"]["content"].strip()

    return {
        "feedback": feedback
    }