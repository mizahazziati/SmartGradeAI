#generate_question.py
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

MODEL_PATH = "models/flan_t5"

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_PATH
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_PATH
)

def generate_question(
    topic,
    subtopic,
    context,
    question_type
):

    prompt = f"""
Generate a {question_type} question.

Topic:
{topic}

Subtopic:
{subtopic}

Context:
{context}

Question:
""".strip()

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=512
    )

    outputs = model.generate(

        **inputs,

        max_new_tokens=32,

        do_sample=True,

        early_stopping=True
    )

    question = tokenizer.decode(
        outputs[0],
        skip_special_tokens=True
    )

    print("\n" + "="*60)
    print("CONTEXT:")
    print(context)

    print("\nGENERATED QUESTION:")
    print(question)
    print("="*60)

    return question.strip()