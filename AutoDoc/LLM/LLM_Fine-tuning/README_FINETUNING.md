# 🚀 Llama 3.1 Fine-tuning for README Generation

This folder contains everything you need to fine-tune Llama 3.1 8B for generating README.md files.

## 📁 Files Overview

| File | Purpose |
|------|---------|
| `dataset_extractor.py` | Generate training data from GitHub repos |
| `prepare_dataset.py` | Validate & prepare your dataset |
| `finetune_llama.py` | **Main fine-tuning script** |
| `test_finetuned.py` | Test your fine-tuned model |
| `convert_to_ollama.py` | Convert to Ollama format |
| `training_dataset.jsonl` | Your training data |

## 🏃 Quick Start

### Step 1: Generate Training Data (50-200 repos recommended)

```bash
# Generate from GitHub repos
python dataset_extractor.py https://github.com/facebook/react
python dataset_extractor.py https://github.com/vercel/next.js
python dataset_extractor.py https://github.com/microsoft/vscode
# ... repeat for 50+ repos

# Check your dataset stats
python dataset_extractor.py --stats
```

### Step 2: Validate Dataset

```bash
python prepare_dataset.py --validate training_dataset.jsonl
```

### Step 3: Install Dependencies

```bash
pip install -r requirements_finetune.txt
```

### Step 4: Fine-tune the Model

```bash
# Basic training (3 epochs)
python finetune_llama.py --dataset training_dataset.jsonl --epochs 3

# With custom settings
python finetune_llama.py --dataset training_dataset.jsonl --epochs 5 --batch_size 2 --learning_rate 1e-4
```

### Step 5: Test Your Model

```bash
python test_finetuned.py --model ./llama_readme_finetuned/final
```

### Step 6: Convert to Ollama (Optional)

```bash
python convert_to_ollama.py --model ./llama_readme_finetuned/final --name readme-llama
```

## 📊 Dataset Format

### JSONL Format (Recommended)
```json
{"input": "Create a README for a React component library with TypeScript...", "output": "# Component Library\n\n## Installation\n..."}
{"input": "Generate documentation for a Python CLI tool...", "output": "# CLI Tool\n\n## Usage\n..."}
```

### CSV Format (Also Supported)
```csv
input,output
"Create a README for...", "# Project\n..."
"Generate docs for...", "# Tool\n..."
```

## 💻 Hardware Requirements

| Setup | VRAM | Training Time |
|-------|------|---------------|
| RTX 4090 | 24GB | ~30 min/epoch |
| RTX 3090 | 24GB | ~45 min/epoch |
| RTX 3080 | 10GB | May need smaller batch |
| CPU Only | 32GB+ RAM | Hours per epoch |

## 🔧 Configuration Options

Edit `Config` class in `finetune_llama.py`:

```python
class Config:
    BASE_MODEL = "meta-llama/Meta-Llama-3.1-8B-Instruct"
    LORA_R = 16           # LoRA rank (8-64)
    LORA_ALPHA = 32       # Usually 2x rank
    MAX_SEQ_LENGTH = 4096 # Max tokens per example
    BATCH_SIZE = 1        # Increase if more VRAM
    LEARNING_RATE = 2e-4  # Lower for more data
    NUM_EPOCHS = 3        # 3-5 usually enough
```

## ❓ FAQs

**Q: How many examples do I need?**
> Minimum 50, recommended 100-200 for good results. More diverse = better.

**Q: Will fine-tuning actually help?**
> Yes! Fine-tuning teaches the model:
> - Your preferred README structure
> - Specific sections to include
> - Code block formatting style
> - Project-specific terminology

**Q: Can I use this with Ollama?**
> Yes! After training, use `convert_to_ollama.py` to create an Ollama model.

**Q: What if I don't have a GPU?**
> Training works on CPU but is very slow. Consider:
> - Google Colab (free GPU)
> - Kaggle notebooks (free GPU)
> - Cloud GPU rentals (RunPod, Lambda Labs)

## 📈 Expected Results

| Dataset Size | Expected Improvement |
|--------------|---------------------|
| 20-50 | Slight style adaptation |
| 50-100 | Noticeable structure improvement |
| 100-200 | Good README generation |
| 200+ | Excellent results |

## 🐛 Troubleshooting

**CUDA Out of Memory:**
```bash
# Reduce batch size
python finetune_llama.py --batch_size 1
```

**HuggingFace Login Required:**
```bash
huggingface-cli login
# Accept Llama 3.1 license at: https://huggingface.co/meta-llama/Meta-Llama-3.1-8B-Instruct
```

**Slow Training:**
- Enable flash attention if available
- Use smaller LoRA rank (8 instead of 16)
- Consider using a quantized base model