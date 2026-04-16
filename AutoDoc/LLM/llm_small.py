from unsloth import FastLanguageModel
import torch

# Use a smaller 2B 4-bit quantized model from Unsloth repo
model_name = "unsloth/Meta-Llama-2-2B-bnb-4bit"

dtype = torch.float16

# Load model and tokenizer simply
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name=model_name,
    dtype=dtype,
    load_in_4bit=True,
    device_map="auto",  # Automatically uses GPU if available, else CPU
    llm_int8_enable_fp32_cpu_offload=True  # enable CPU offload for parts if needed
)

# Simple input text
input_text = "Tell me a joke about cats."

# Tokenize input and move to model device
inputs = tokenizer(input_text, return_tensors="pt").to(model.device)

with torch.no_grad():
    outputs = model.generate(**inputs, max_new_tokens=100)

print(tokenizer.decode(outputs[0], skip_special_tokens=True))
