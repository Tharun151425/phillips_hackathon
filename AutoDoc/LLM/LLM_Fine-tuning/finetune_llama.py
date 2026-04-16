"""
🚀 Llama 3.1 Fine-tuning for README Generation
==============================================
This script fine-tunes Llama 3.1 8B using QLoRA for memory efficiency.
Works on consumer GPUs with 16GB+ VRAM (or CPU with more time).

Dataset Format:
- JSONL: {"input": "prompt...", "output": "readme content..."}
- CSV: input,output columns

Usage:
    python finetune_llama.py --dataset training_dataset.jsonl --epochs 3
    python finetune_llama.py --dataset data.csv --epochs 5 --batch_size 2
"""

import os
import sys
import json
import argparse
import torch
from pathlib import Path
from datetime import datetime

# Check GPU availability early
print("="*60)
print("🔍 SYSTEM CHECK")
print("="*60)
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")
    print(f"VRAM: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
else:
    print("⚠️  No GPU detected - training will be SLOW on CPU")
print("="*60 + "\n")

from datasets import Dataset, load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
    pipeline,
)
from peft import (
    LoraConfig,
    get_peft_model,
    prepare_model_for_kbit_training,
    PeftModel,
)
from trl import SFTTrainer, DataCollatorForCompletionOnlyLM
import pandas as pd


# ==================== CONFIGURATION ====================
class Config:
    # Model settings
    BASE_MODEL = "meta-llama/Meta-Llama-3.1-8B-Instruct"  # or "unsloth/llama-3-8b-bnb-4bit" for faster
    
    # LoRA settings (efficient fine-tuning)
    LORA_R = 16              # LoRA rank - higher = more capacity but more VRAM
    LORA_ALPHA = 32          # LoRA alpha - usually 2x rank
    LORA_DROPOUT = 0.05      # Dropout for regularization
    
    # Training settings
    MAX_SEQ_LENGTH = 4096    # Max tokens per example (README can be long!)
    BATCH_SIZE = 1           # Batch size (increase if you have more VRAM)
    GRADIENT_ACCUMULATION = 4  # Effective batch = BATCH_SIZE * GRADIENT_ACCUMULATION
    LEARNING_RATE = 2e-4     # Learning rate
    NUM_EPOCHS = 3           # Training epochs
    WARMUP_RATIO = 0.03      # Warmup steps ratio
    
    # Quantization (saves VRAM)
    USE_4BIT = True          # Use 4-bit quantization (QLoRA)
    BNB_4BIT_COMPUTE_DTYPE = "float16"
    BNB_4BIT_QUANT_TYPE = "nf4"
    
    # Output
    OUTPUT_DIR = "./llama_readme_finetuned"
    LOGGING_STEPS = 10


# ==================== DATASET LOADING ====================
def load_training_data(file_path: str) -> Dataset:
    """
    Load dataset from JSONL or CSV file
    Expected format: 'input' and 'output' columns
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"Dataset not found: {file_path}")
    
    print(f"📂 Loading dataset from: {file_path}")
    
    if file_path.suffix == ".jsonl":
        # Load JSONL
        data = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                entry = json.loads(line.strip())
                data.append({
                    "input": entry.get("input", ""),
                    "output": entry.get("output", "")
                })
        dataset = Dataset.from_list(data)
        
    elif file_path.suffix == ".csv":
        # Load CSV
        df = pd.read_csv(file_path)
        if "input" not in df.columns or "output" not in df.columns:
            raise ValueError("CSV must have 'input' and 'output' columns")
        dataset = Dataset.from_pandas(df[["input", "output"]])
        
    else:
        raise ValueError(f"Unsupported file format: {file_path.suffix}")
    
    print(f"✅ Loaded {len(dataset)} training examples")
    return dataset


def format_prompt(example: dict) -> dict:
    """
    Format training example into Llama 3.1 chat format
    """
    # Llama 3.1 Instruct format
    system_prompt = """You are an expert technical documentation writer specializing in creating comprehensive README.md files for software projects. 
You create well-structured, professional READMEs with proper markdown formatting, clear sections, and helpful information for developers."""
    
    text = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>

{example['input']}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

{example['output']}<|eot_id|>"""
    
    return {"text": text}


# ==================== MODEL SETUP ====================
def setup_model_and_tokenizer(config: Config):
    """
    Load base model with QLoRA configuration
    """
    print("\n📦 Loading base model...")
    print(f"   Model: {config.BASE_MODEL}")
    
    # Quantization config for memory efficiency
    if config.USE_4BIT and torch.cuda.is_available():
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type=config.BNB_4BIT_QUANT_TYPE,
            bnb_4bit_compute_dtype=getattr(torch, config.BNB_4BIT_COMPUTE_DTYPE),
            bnb_4bit_use_double_quant=True,
        )
        print("   Using 4-bit quantization (QLoRA)")
    else:
        bnb_config = None
        print("   Using full precision (no quantization)")
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(
        config.BASE_MODEL,
        trust_remote_code=True,
    )
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    # Load model
    model = AutoModelForCausalLM.from_pretrained(
        config.BASE_MODEL,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    )
    
    if config.USE_4BIT and torch.cuda.is_available():
        model = prepare_model_for_kbit_training(model)
    
    # LoRA configuration
    lora_config = LoraConfig(
        r=config.LORA_R,
        lora_alpha=config.LORA_ALPHA,
        lora_dropout=config.LORA_DROPOUT,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj", "k_proj", "v_proj", "o_proj",  # Attention
            "gate_proj", "up_proj", "down_proj",      # MLP
        ],
    )
    
    # Apply LoRA
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()
    
    print("✅ Model loaded successfully!\n")
    return model, tokenizer


# ==================== TRAINING ====================
def train(
    dataset_path: str,
    output_dir: str = None,
    num_epochs: int = None,
    batch_size: int = None,
    learning_rate: float = None,
):
    """
    Main training function
    """
    config = Config()
    
    # Override config with arguments
    if output_dir:
        config.OUTPUT_DIR = output_dir
    if num_epochs:
        config.NUM_EPOCHS = num_epochs
    if batch_size:
        config.BATCH_SIZE = batch_size
    if learning_rate:
        config.LEARNING_RATE = learning_rate
    
    # Create output directory
    Path(config.OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    
    # Load and format dataset
    dataset = load_training_data(dataset_path)
    dataset = dataset.map(format_prompt)
    
    # Show sample
    print("\n📝 Sample formatted training example:")
    print("-" * 60)
    sample = dataset[0]["text"]
    print(sample[:500] + "..." if len(sample) > 500 else sample)
    print("-" * 60 + "\n")
    
    # Setup model
    model, tokenizer = setup_model_and_tokenizer(config)
    
    # Training arguments
    training_args = TrainingArguments(
        output_dir=config.OUTPUT_DIR,
        num_train_epochs=config.NUM_EPOCHS,
        per_device_train_batch_size=config.BATCH_SIZE,
        gradient_accumulation_steps=config.GRADIENT_ACCUMULATION,
        learning_rate=config.LEARNING_RATE,
        weight_decay=0.01,
        warmup_ratio=config.WARMUP_RATIO,
        logging_steps=config.LOGGING_STEPS,
        save_strategy="epoch",
        save_total_limit=2,
        fp16=torch.cuda.is_available(),
        bf16=False,
        optim="paged_adamw_32bit" if torch.cuda.is_available() else "adamw_torch",
        lr_scheduler_type="cosine",
        report_to="tensorboard",
        logging_dir=f"{config.OUTPUT_DIR}/logs",
    )
    
    # Response template for completion-only training
    response_template = "<|start_header_id|>assistant<|end_header_id|>\n\n"
    collator = DataCollatorForCompletionOnlyLM(
        response_template=response_template,
        tokenizer=tokenizer,
    )
    
    # Initialize trainer
    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        tokenizer=tokenizer,
        data_collator=collator,
        max_seq_length=config.MAX_SEQ_LENGTH,
        dataset_text_field="text",
        packing=False,  # Disable packing for README (long sequences)
    )
    
    # Train!
    print("\n" + "="*60)
    print("🚀 STARTING TRAINING")
    print("="*60)
    print(f"   Dataset size: {len(dataset)} examples")
    print(f"   Epochs: {config.NUM_EPOCHS}")
    print(f"   Batch size: {config.BATCH_SIZE}")
    print(f"   Gradient accumulation: {config.GRADIENT_ACCUMULATION}")
    print(f"   Effective batch size: {config.BATCH_SIZE * config.GRADIENT_ACCUMULATION}")
    print(f"   Learning rate: {config.LEARNING_RATE}")
    print(f"   Output: {config.OUTPUT_DIR}")
    print("="*60 + "\n")
    
    trainer.train()
    
    # Save final model
    print("\n💾 Saving fine-tuned model...")
    trainer.save_model(f"{config.OUTPUT_DIR}/final")
    tokenizer.save_pretrained(f"{config.OUTPUT_DIR}/final")
    
    print("\n" + "="*60)
    print("✅ TRAINING COMPLETE!")
    print("="*60)
    print(f"Model saved to: {config.OUTPUT_DIR}/final")
    print("\nNext steps:")
    print("1. Test the model with: python test_finetuned.py")
    print("2. Convert to Ollama with: python convert_to_ollama.py")
    print("="*60)
    
    return trainer


# ==================== CLI ====================
def main():
    parser = argparse.ArgumentParser(
        description="Fine-tune Llama 3.1 for README generation"
    )
    parser.add_argument(
        "--dataset", "-d",
        type=str,
        default="training_dataset.jsonl",
        help="Path to training dataset (JSONL or CSV)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="./llama_readme_finetuned",
        help="Output directory for fine-tuned model"
    )
    parser.add_argument(
        "--epochs", "-e",
        type=int,
        default=3,
        help="Number of training epochs"
    )
    parser.add_argument(
        "--batch_size", "-b",
        type=int,
        default=1,
        help="Training batch size"
    )
    parser.add_argument(
        "--learning_rate", "-lr",
        type=float,
        default=2e-4,
        help="Learning rate"
    )
    
    args = parser.parse_args()
    
    # Validate dataset exists
    if not Path(args.dataset).exists():
        print(f"❌ Dataset not found: {args.dataset}")
        print("\nGenerate training data first with:")
        print("  python dataset_extractor.py <github_repo_url>")
        sys.exit(1)
    
    # Run training
    train(
        dataset_path=args.dataset,
        output_dir=args.output,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate,
    )


if __name__ == "__main__":
    main()
