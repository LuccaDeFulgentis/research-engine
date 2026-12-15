import json
import random
import torch
from pathlib import Path
from datasets import Dataset
from sentence_transformers import CrossEncoder
from sentence_transformers.cross_encoder import (
    CrossEncoderTrainer,
    CrossEncoderTrainingArguments
)
from sentence_transformers.cross_encoder.losses import BinaryCrossEntropyLoss

BASE_PATH = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_PATH / "datasets" / "nfcorpus" / "random_training_pairs.json"
MODEL_PATH = BASE_PATH / "models" / "nfcorpus-reranker-v4"
BASE_MODEL = "cross-encoder/ms-marco-MiniLM-L6-v2"


# Load and sample training examples
def load_training_data(sample_size=30000):
    with open(DATASET_PATH, encoding="utf-8") as file:
        examples = json.load(file)

    random.seed(42)
    examples = random.sample(
        examples,
        min(sample_size, len(examples))
    )

    return Dataset.from_list(examples)


# Fine-tune the cross-encoder
def train_model():
    dataset = load_training_data()

    model = CrossEncoder(
        BASE_MODEL,
        device="cuda",
        max_length=512
    )

    loss = BinaryCrossEntropyLoss(model)

    # Configure training
    args = CrossEncoderTrainingArguments(
        output_dir=str(MODEL_PATH),
        num_train_epochs=1,
        per_device_train_batch_size=16,
        learning_rate=2e-6,
        warmup_steps=0.1,
        fp16=True,
        logging_steps=50,
        save_strategy="epoch",
        save_total_limit=1,
        report_to="none",
        seed=42
    )

    # Initialize trainer
    trainer = CrossEncoderTrainer(
        model=model,
        args=args,
        train_dataset=dataset,
        loss=loss
    )

    print("GPU:", torch.cuda.get_device_name(0))
    print("Training examples:", len(dataset))

    trainer.train()

    # Save fine-tuned model
    model.save_pretrained(str(MODEL_PATH))

    print("Model saved:", MODEL_PATH)


if __name__ == "__main__":
    train_model()