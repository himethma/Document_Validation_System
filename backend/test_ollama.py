import ollama

response = ollama.chat(
    model="gemma2:2b",
    messages=[
        {"role": "user", "content": "Respond with: Local Gemma is working!"}
    ],
)

print(response["message"]["content"])