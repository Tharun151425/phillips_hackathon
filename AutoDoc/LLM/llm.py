from transformers import AutoModelForCausalLM, AutoTokenizer, infer_auto_device_map
from unsloth import FastLanguageModel
import torch

# Settings
model_name = "unsloth/Meta-Llama-3.1-8B-bnb-4bit"
dtype = torch.float16
max_seq_length = 2048

# Create a device map that fits your GPU + CPU memory
device_map = infer_auto_device_map(
    model_name,
    max_memory={"cuda:0": "6GB", "cpu": "50GB"}  # Adjust CPU RAM accordingly
)

# Load model with 4-bit quantization, CPU offloading enabled, and device map
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    device_map=device_map,
    load_in_4bit=True,
    llm_int8_enable_fp32_cpu_offload=True,
    torch_dtype=dtype,
)

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_name)

# Wrap model & tokenizer with FastLanguageModel for PEFT
model = FastLanguageModel(model, tokenizer)

# Apply PEFT
model = FastLanguageModel.get_peft_model(
    model,
    r=16,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_alpha=16,
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing="unsloth",
    random_state=3407,
    use_rslora=False,
    loftq_config=None,
)

# Prepare input and generate text
input_text = "Write a short story about a robot and a dog."
inputs = tokenizer(input_text, return_tensors="pt").to(model.device)

with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=150)

print(tokenizer.decode(outputs[0], skip_special_tokens=True))
