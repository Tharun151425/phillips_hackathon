"""
🧪 Test Fine-tuned Llama 3.1 README Generator
=============================================
Test your fine-tuned model before converting to Ollama.

Usage:
    python test_finetuned.py
    python test_finetuned.py --model ./llama_readme_finetuned/final
"""

import argparse
import torch
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import PeftModel


def load_finetuned_model(model_path: str):
    """Load the fine-tuned LoRA model"""
    print(f"📦 Loading fine-tuned model from: {model_path}")
    
    # Base model (same as training)
    base_model_name = "meta-llama/Meta-Llama-3.1-8B-Instruct"
    
    # Quantization config
    bnb_config = None
    if torch.cuda.is_available():
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16,
            bnb_4bit_use_double_quant=True,
        )
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    tokenizer.pad_token = tokenizer.eos_token
    
    # Load base model
    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
    )
    
    # Load LoRA weights
    model = PeftModel.from_pretrained(base_model, model_path)
    model.eval()
    
    print("✅ Model loaded!\n")
    return model, tokenizer


def generate_readme(model, tokenizer, prompt: str, max_new_tokens: int = 2048):
    """Generate README from prompt"""
    system_prompt = """You are an expert technical documentation writer specializing in creating comprehensive README.md files for software projects. 
You create well-structured, professional READMEs with proper markdown formatting, clear sections, and helpful information for developers."""
    
    # Format as Llama 3.1 chat
    full_prompt = f"""<|begin_of_text|><|start_header_id|>system<|end_header_id|>

{system_prompt}<|eot_id|><|start_header_id|>user<|end_header_id|>

{prompt}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""
    
    # Tokenize
    inputs = tokenizer(full_prompt, return_tensors="pt").to(model.device)
    
    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.convert_tokens_to_ids("<|eot_id|>"),
        )
    
    # Decode
    generated = tokenizer.decode(outputs[0], skip_special_tokens=False)
    
    # Extract just the assistant response
    if "<|start_header_id|>assistant<|end_header_id|>" in generated:
        response = generated.split("<|start_header_id|>assistant<|end_header_id|>")[-1]
        response = response.split("<|eot_id|>")[0].strip()
    else:
        response = generated[len(full_prompt):].strip()
    
    return response


def interactive_test(model, tokenizer):
    """Interactive testing mode"""
    print("\n" + "="*60)
    print("🧪 INTERACTIVE README GENERATOR")
    print("="*60)
    print("Enter a prompt describing the project you want a README for.")
    print("Type 'quit' to exit.\n")
    
    while True:
        print("-" * 60)
        prompt = input("\n📝 Enter prompt (or 'quit'): ").strip()
        
        if prompt.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not prompt:
            continue
        
        print("\n⏳ Generating README...")
        readme = generate_readme(model, tokenizer, prompt)
        
        print("\n" + "="*60)
        print("📄 GENERATED README:")
        print("="*60)
        print(readme)
        print("="*60)
        
        # Option to save
        save = input("\n💾 Save to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = f"generated_readme_{len(prompt)}.md"
            Path(filename).write_text(readme, encoding="utf-8")
            print(f"✅ Saved to: {filename}")


def main():
    parser = argparse.ArgumentParser(description="Test fine-tuned README generator")
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="./llama_readme_finetuned/final",
        help="Path to fine-tuned model"
    )
    parser.add_argument(
        "--prompt", "-p",
        type=str,
        default=None,
        help="Single prompt to test (if not provided, enters interactive mode)"
    )
    
    args = parser.parse_args()
    
    # Check model exists
    if not Path(args.model).exists():
        print(f"❌ Model not found: {args.model}")
        print("\nTrain the model first with:")
        print("  python finetune_llama.py --dataset training_dataset.jsonl")
        return
    
    # Load model
    model, tokenizer = load_finetuned_model(args.model)
    
    if args.prompt:
        # Single generation
        print(f"\n📝 Prompt: {args.prompt}\n")
        readme = generate_readme(model, tokenizer, args.prompt)
        print("📄 Generated README:\n")
        print(readme)
    else:
        # Interactive mode
        interactive_test(model, tokenizer)


if __name__ == "__main__":
    main()
