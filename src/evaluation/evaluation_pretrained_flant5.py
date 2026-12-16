import pandas as pd

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

from evaluate import load
from bert_score import score

# =====================================
# LOAD PRETRAINED T5 MODEL
# =====================================

MODEL_NAME = "google/flan-t5-small"

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_NAME
)

# =====================================
# LOAD TEST SET
# =====================================

df = pd.read_csv(
    "data/splits/test.csv"
)

predictions = []
references = []

# =====================================
# GENERATE QUESTIONS
# =====================================

print("\nGenerating Questions using Pretrained T5...")

for _, row in df.iterrows():

    inputs = tokenizer(

        row["input"],

        return_tensors="pt",

        truncation=True,

        max_length=512

    )

    outputs = model.generate(

        **inputs,

        max_new_tokens=64,

        num_beams=4,

        early_stopping=True

    )

    generated_question = tokenizer.decode(

        outputs[0],

        skip_special_tokens=True

    )

    predictions.append(
        generated_question
    )

    references.append(
        row["target"]
    )

# =====================================
# BLEU
# =====================================

bleu_metric = load("bleu")

bleu_result = bleu_metric.compute(

    predictions=predictions,

    references=[
        [x] for x in references
    ]
)

# =====================================
# ROUGE
# =====================================

rouge_metric = load("rouge")

rouge_result = rouge_metric.compute(

    predictions=predictions,

    references=references
)

# =====================================
# BERTScore
# =====================================

P, R, F1 = score(

    predictions,

    references,

    lang="en"

)

bert_f1 = F1.mean().item()

# =====================================
# SAVE GENERATED QUESTIONS
# =====================================

pd.DataFrame({

    "reference_question": references,

    "generated_question": predictions

}).to_csv(

    "question_generation_results_flant5_pretrained.csv",

    index=False
)

# =====================================
# RESULTS
# =====================================

print("\nPRETRAINED FLAN-T5 RESULTS")
print("=" * 50)

print(
    f"BLEU          : {bleu_result['bleu']:.4f}"
)

print(
    f"ROUGE-1       : {rouge_result['rouge1']:.4f}"
)

print(
    f"ROUGE-2       : {rouge_result['rouge2']:.4f}"
)

print(
    f"ROUGE-L       : {rouge_result['rougeL']:.4f}"
)

print(
    f"BERTScore F1  : {bert_f1:.4f}"
)

print("\nGenerated questions saved to:")
print("question_generation_results_t5_pretrained.csv")