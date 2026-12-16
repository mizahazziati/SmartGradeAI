#train_t5.py
import pandas as pd
import numpy as np

from datasets import Dataset

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    DataCollatorForSeq2Seq,
    Seq2SeqTrainer,
    Seq2SeqTrainingArguments,
    EarlyStoppingCallback
)

import evaluate

# CONFIG

MODEL_NAME = "google/flan-t5-small"

MAX_INPUT_LENGTH = 512
MAX_TARGET_LENGTH = 128

# LOAD DATA

train_df = pd.read_csv(
    "data/splits/train.csv"
)

valid_df = pd.read_csv(
    "data/splits/valid.csv"
)

train_dataset = Dataset.from_pandas(
    train_df
)

valid_dataset = Dataset.from_pandas(
    valid_df
)

# TOKENIZER

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME
)

# PREPROCESS

def preprocess_function(examples):

    model_inputs = tokenizer(
        examples["input"],
        max_length=MAX_INPUT_LENGTH,
        truncation=True,
        padding="max_length"
    )

    labels = tokenizer(
        examples["target"],
        max_length=MAX_TARGET_LENGTH,
        truncation=True,
        padding="max_length"
    )

    model_inputs["labels"] = labels["input_ids"]

    return model_inputs

train_dataset = train_dataset.map(
    preprocess_function,
    batched=True
)

valid_dataset = valid_dataset.map(
    preprocess_function,
    batched=True
)

# =====================================
# MODEL
# =====================================

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_NAME
)

# =====================================
# METRICS
# =====================================

bleu_metric = evaluate.load("bleu")
rouge_metric = evaluate.load("rouge")

def compute_metrics(eval_pred):

    predictions, labels = eval_pred

    decoded_preds = tokenizer.batch_decode(
        predictions,
        skip_special_tokens=True
    )

    labels = np.where(
        labels != -100,
        labels,
        tokenizer.pad_token_id
    )

    decoded_labels = tokenizer.batch_decode(
        labels,
        skip_special_tokens=True
    )

    bleu = bleu_metric.compute(
        predictions=decoded_preds,
        references=[[x] for x in decoded_labels]
    )

    rouge = rouge_metric.compute(
        predictions=decoded_preds,
        references=decoded_labels
    )

    return {
        "bleu": bleu["bleu"],
        "rouge1": rouge["rouge1"],
        "rouge2": rouge["rouge2"],
        "rougeL": rouge["rougeL"]
    }

# =====================================
# COLLATOR
# =====================================

data_collator = DataCollatorForSeq2Seq(
    tokenizer=tokenizer,
    model=model
)

# TRAINING ARGUMENTS

training_args = Seq2SeqTrainingArguments(

    output_dir="models/flan_t5",
    eval_strategy="epoch",
    save_strategy="epoch",
    learning_rate=5e-5,
    per_device_train_batch_size=4,
    per_device_eval_batch_size=4,
    num_train_epochs=10,
    predict_with_generate=True,
    load_best_model_at_end=True,
    metric_for_best_model="rougeL",
    greater_is_better=True,
    save_total_limit=2,
    logging_steps=20
)

# TRAINER


trainer = Seq2SeqTrainer(

    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=valid_dataset,
    processing_class=tokenizer,
    data_collator=data_collator,
    compute_metrics=compute_metrics,
    callbacks=[
        EarlyStoppingCallback(
            early_stopping_patience=3
        )
    ]
)

# =====================================
# TRAIN
# =====================================

trainer.train()

# =====================================
# SAVE
# =====================================

trainer.save_model(
    "models/flan_t5"
)

tokenizer.save_pretrained(
    "models/flan_t5"
)

print("\nTraining Complete")