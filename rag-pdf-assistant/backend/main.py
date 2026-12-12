from fastapi import FastAPI, UploadFile, File, HTTPException
from pdf_reader import extract_text_from_pdf
from chunking import split_text_into_chunks
from vector_store import store_chunks
from pydantic import BaseModel
from rag import ask_question
from fastapi.middleware.cors import CORSMiddleware
import os
frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        frontend_url
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
class QuestionRequest(BaseModel):
    question: str
@app.get("/")
def home():
    return {"message": "RAG PDF Assistant is running!"}


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_content = await file.read()

    extracted_text = extract_text_from_pdf(file_content)

    if not extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF"
        )
    chunks = split_text_into_chunks(
    extracted_text,
    chunk_size=500,
    overlap=50
      )
    stored_count = store_chunks(
    chunks,
    file.filename
)

    return {
        "filename": file.filename,
        "total_chunks": len(chunks),
        "stored_chunks": stored_count,
        "message": "PDF processed and stored successfully"
    }
@app.post("/ask")
def ask_pdf_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    answer = ask_question(request.question)

    return {
        "question": request.question,
        "answer": answer
    }