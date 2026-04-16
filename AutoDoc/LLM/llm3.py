# import os
# from huggingface_hub import InferenceClient

# client = InferenceClient(
#     provider="nebius",
#     api_key=os.environ["HF_TOKEN"],
# )

# completion = client.chat.completions.create(
#     model="meta-llama/Llama-3.1-8B-Instruct",
#     messages=[
#         {
#             "role": "user",
#             "content": "What is the capital of France?"
#         }
#     ],
# )

# print(completion.choices[0].message)

from nltk.text import Text

tokens = ["This", "is", "an", "example", "text", ".", "Another", "example", "is", "here", "."]
my_text = Text(tokens)

my_text.concordance("example")
