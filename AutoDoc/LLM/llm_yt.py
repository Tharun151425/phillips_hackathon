import transformers
import torch

model_id = "meta-llama/Llama-3.1-8B"

pipeline = transformers.pipeline(
    "text-generation",
    model=model_id,
    device_map="auto",
    model_kwargs={
        "torch_dtype": torch.bfloat16,
        "load_in_4bit": True,      # <-- REQUIRED
    }
)

print(pipeline("Hey, how are you doing today?")[0]["generated_text"])

# from transformers import pipeline

# model = pipeline(task="summarization", model="facebook/bart-large-cnn")
# response = model("text to sumamrize")
# print(response)