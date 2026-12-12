from vector_store import store_chunks, search_chunks

# Sample chunks
chunks = [
    "Python is a programming language used for AI.",
    "React is a JavaScript library used to build UI.",
    "FastAPI is a Python framework for building APIs.",
    "Machine learning is a branch of artificial intelligence."
]

# Store chunks
count = store_chunks(chunks, "sample.txt")

print("Stored chunks:", count)

# Ask a question
question = "Which technology is used to build Python APIs?"

results = search_chunks(question)

print("\nRelevant results:")

for document in results["documents"][0]:
    print(document)