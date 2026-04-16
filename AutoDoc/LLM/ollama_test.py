import ollama

client = ollama.Client()

model = "llama3.1"
prompt = ""

response = client.generate(model=model, prompt=prompt)

print("response:\n", response['response'])

# import time
# from ollama import Client

# client = Client()

# model = "llama3.1"

# # 🧠 Conversation memory store
# history = []

# print("🔵 Chat started. Type 'exit' to quit.\n")

# while True:
#     # User input
#     user_input = input("You: ")

#     if user_input.lower() == "exit":
#         print("Goodbye!")
#         break

#     # Add user message to history
#     history.append({"role": "user", "content": user_input})

#     # Build the full conversation for the model
#     messages = []
#     for msg in history:
#         messages.append(msg)

#     # Time the response
#     start = time.time()
#     response = client.chat(model=model, messages=messages)
#     end = time.time()

#     assistant_reply = response["message"]["content"]

#     # Save assistant reply in history
#     history.append({"role": "assistant", "content": assistant_reply})

#     print("\nAI:", assistant_reply)
#     print(f"\n⏱️ Time taken: {end - start:.2f} seconds\n")


