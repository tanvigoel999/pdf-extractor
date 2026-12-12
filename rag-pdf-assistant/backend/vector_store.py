import chromadb

# Create persistent database
client = chromadb.PersistentClient(
    path="./chroma_db"
)

# Create or get collection
collection = client.get_or_create_collection(
    name="pdf_documents"
)


# Store chunks in vector database
def store_chunks(chunks, filename):

    ids = [
        f"{filename}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {"source": filename, "chunk_number": i}
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        metadatas=metadatas
    )

    return len(chunks)


# Search relevant chunks
def search_chunks(question, results=3):

    if collection.count() == 0:
        return {"documents": [[]]}

    response = collection.query(
        query_texts=[question],
        n_results=results
    )

    return response