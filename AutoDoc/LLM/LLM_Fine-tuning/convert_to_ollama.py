"""
🔄 Convert Fine-tuned Model to Ollama
=====================================
Merges LoRA weights with base model and creates an Ollama-compatible model.

Usage:
    python convert_to_ollama.py
    python convert_to_ollama.py --model ./llama_readme_finetuned/final --name readme-llama
"""

import argparse
import subprocess
import torch
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel


def merge_lora_weights(lora_model_path: str, output_path: str):
    """
    Merge LoRA weights with base model to create a standalone model
    """
    print("="*60)
    print("🔀 MERGING LORA WEIGHTS WITH BASE MODEL")
    print("="*60)
    
    base_model_name = "meta-llama/Meta-Llama-3.1-8B-Instruct"
    
    print(f"📦 Loading base model: {base_model_name}")
    
    # Load base model (full precision for merging)
    base_model = AutoModelForCausalLM.from_pretrained(
        base_model_name,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
    )
    
    print(f"📦 Loading LoRA weights from: {lora_model_path}")
    
    # Load LoRA model
    model = PeftModel.from_pretrained(base_model, lora_model_path)
    
    print("🔀 Merging weights...")
    
    # Merge and unload LoRA
    model = model.merge_and_unload()
    
    # Load tokenizer
    tokenizer = AutoTokenizer.from_pretrained(lora_model_path)
    
    # Save merged model
    print(f"💾 Saving merged model to: {output_path}")
    Path(output_path).mkdir(parents=True, exist_ok=True)
    
    model.save_pretrained(output_path, safe_serialization=True)
    tokenizer.save_pretrained(output_path)
    
    print("✅ Merged model saved!\n")
    return output_path


def create_modelfile(model_path: str, model_name: str):
    """
    Create Ollama Modelfile for the fine-tuned model
    """
    modelfile_content = f'''# Ollama Modelfile for README Generator
# Based on fine-tuned Llama 3.1 8B

FROM {model_path}

# Set parameters
PARAMETER temperature 0.7
PARAMETER top_p 0.9
PARAMETER top_k 40
PARAMETER num_ctx 4096

# System prompt for README generation
SYSTEM """You are an expert technical documentation writer specializing in creating comprehensive README.md files for software projects. You create well-structured, professional READMEs with proper markdown formatting, clear sections, and helpful information for developers.

When creating READMEs, include:
- Project title and description
- Features list
- Installation instructions
- Usage examples with code
- Configuration options
- API documentation if applicable
- Contributing guidelines
- License information

Use proper markdown formatting with headers, code blocks, lists, and badges where appropriate."""

# Template for Llama 3.1 format
TEMPLATE """<|begin_of_text|><|start_header_id|>system<|end_header_id|>

{{{{ .System }}}}<|eot_id|><|start_header_id|>user<|end_header_id|>

{{{{ .Prompt }}}}<|eot_id|><|start_header_id|>assistant<|end_header_id|>

"""
'''
    
    modelfile_path = Path(f"Modelfile_{model_name}")
    modelfile_path.write_text(modelfile_content)
    print(f"📝 Created Modelfile: {modelfile_path}")
    return str(modelfile_path)


def convert_to_gguf(model_path: str, output_path: str):
    """
    Convert model to GGUF format for Ollama
    Requires llama.cpp to be installed
    """
    print("\n" + "="*60)
    print("🔧 CONVERTING TO GGUF FORMAT")
    print("="*60)
    
    # Check if llama.cpp convert script exists
    convert_script = Path("llama.cpp/convert_hf_to_gguf.py")
    
    if not convert_script.exists():
        print("""
⚠️  llama.cpp not found! To convert to GGUF:

1. Clone llama.cpp:
   git clone https://github.com/ggerganov/llama.cpp

2. Install requirements:
   pip install -r llama.cpp/requirements.txt

3. Run conversion:
   python llama.cpp/convert_hf_to_gguf.py {model_path} --outfile {output_path}.gguf --outtype f16

4. Quantize (optional, for smaller size):
   ./llama.cpp/quantize {output_path}.gguf {output_path}_q4.gguf Q4_K_M
""".format(model_path=model_path, output_path=output_path))
        return None
    
    # Run conversion
    gguf_path = f"{output_path}.gguf"
    cmd = [
        "python", str(convert_script),
        model_path,
        "--outfile", gguf_path,
        "--outtype", "f16"
    ]
    
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)
    
    print(f"✅ GGUF model saved to: {gguf_path}")
    return gguf_path


def create_ollama_model(gguf_path: str, model_name: str):
    """
    Create Ollama model from GGUF file
    """
    print("\n" + "="*60)
    print("🦙 CREATING OLLAMA MODEL")
    print("="*60)
    
    # Create Modelfile
    modelfile = create_modelfile(gguf_path, model_name)
    
    # Create model in Ollama
    cmd = ["ollama", "create", model_name, "-f", modelfile]
    print(f"Running: {' '.join(cmd)}")
    
    try:
        subprocess.run(cmd, check=True)
        print(f"\n✅ Ollama model created: {model_name}")
        print(f"\nTest with: ollama run {model_name}")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create Ollama model: {e}")
        print("\nManual steps:")
        print(f"1. Edit {modelfile} to point to your GGUF file")
        print(f"2. Run: ollama create {model_name} -f {modelfile}")


def main():
    parser = argparse.ArgumentParser(description="Convert fine-tuned model to Ollama")
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="./llama_readme_finetuned/final",
        help="Path to fine-tuned LoRA model"
    )
    parser.add_argument(
        "--name", "-n",
        type=str,
        default="readme-llama",
        help="Name for the Ollama model"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="./llama_readme_merged",
        help="Output path for merged model"
    )
    parser.add_argument(
        "--skip-merge",
        action="store_true",
        help="Skip merging (use if already merged)"
    )
    
    args = parser.parse_args()
    
    # Check model exists
    if not Path(args.model).exists():
        print(f"❌ Model not found: {args.model}")
        return
    
    print("\n" + "="*60)
    print("🔄 OLLAMA CONVERSION PIPELINE")
    print("="*60)
    print(f"Source model: {args.model}")
    print(f"Target name: {args.name}")
    print("="*60 + "\n")
    
    # Step 1: Merge LoRA weights
    if not args.skip_merge:
        merged_path = merge_lora_weights(args.model, args.output)
    else:
        merged_path = args.output
    
    # Step 2: Convert to GGUF
    gguf_path = convert_to_gguf(merged_path, f"{args.output}/{args.name}")
    
    # Step 3: Create Ollama model
    if gguf_path:
        create_ollama_model(gguf_path, args.name)
    else:
        print("\n📋 MANUAL CONVERSION STEPS:")
        print("="*60)
        print(f"""
1. Install llama.cpp:
   git clone https://github.com/ggerganov/llama.cpp
   cd llama.cpp && pip install -r requirements.txt

2. Convert to GGUF:
   python llama.cpp/convert_hf_to_gguf.py {merged_path} --outfile {args.name}.gguf

3. (Optional) Quantize for smaller size:
   Build llama.cpp: make
   ./quantize {args.name}.gguf {args.name}_q4.gguf Q4_K_M

4. Create Modelfile (already created: Modelfile_{args.name})
   Edit it to point FROM to your .gguf file

5. Create Ollama model:
   ollama create {args.name} -f Modelfile_{args.name}

6. Test:
   ollama run {args.name}
""")


if __name__ == "__main__":
    main()
