
import os
from dotenv import load_dotenv
from openai import OpenAI

from vector_store import search_chunks

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
is_openrouter = bool(api_key and api_key.startswith("sk-or-"))
client = OpenAI(
    api_key=api_key,
    base_url=os.getenv("OPENAI_BASE_URL")
    or ("https://openrouter.ai/api/v1" if is_openrouter else None),
)

MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "openai/gpt-4o-mini" if is_openrouter else "gpt-4o-mini",
)


def ask_question(question):

    # Step 1: Retrieve relevant chunks
    results = search_chunks(question, results=3)

    documents = results["documents"][0]

    if not documents:
        return "No relevant information found."

    # Step 2: Combine retrieved chunks
    context = "\n\n".join(documents)

    # Step 3: Prepare prompt
    prompt = f"""
    You are a helpful PDF assistant.

    Answer using ONLY the context below.

    If the answer is not available,
    say: I could not find this information in the PDF.

    Context:
    {context}

    Question:
    {question}
    """

    # Step 4: Call OpenAI API
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "Answer questions accurately using the supplied context."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    # Step 5: Return answer
    return response.choices[0].message.content
