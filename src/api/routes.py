# src/api/routes.py
from fastapi import APIRouter, UploadFile, File, HTTPException
from src.services.pdf_processor import extract_text_with_sections, chunk_text
from src.services.embedding_service import get_embeddings
from src.services.qdrant_client import init_collection, upsert_points
from src.services.rag_pipeline import rag_query
from src.models.schemas import QueryRequest, QueryResponse, Paper
import os
import uuid

router = APIRouter()
PAPERS_DB = []
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/api/papers/upload")
async def upload_paper(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "Only PDF files allowed")

    filepath = os.path.join(UPLOAD_DIR, file.filename)
    with open(filepath, "wb") as f:
        f.write(await file.read())

    title = file.filename.replace(".pdf", "").replace("_", " ").title()
    paper_id = len(PAPERS_DB) + 1

    sections = extract_text_with_sections(filepath)
    chunks = []
    for sec in sections:
        for chunk in chunk_text(sec["text"]):
            chunks.append({
                "text": chunk,
                "section": sec["section"],
                "page": sec["page"],
                "title": title,
                "paper_id": paper_id
            })

    vectors = get_embeddings([c["text"] for c in chunks])
    points = [
        {
            "id": str(uuid.uuid4()),
            "vector": vec,
            "payload": chunk
        }
        for vec, chunk in zip(vectors, chunks)
    ]

    init_collection()
    upsert_points(points)

    paper = Paper(id=paper_id, title=title, authors="Unknown", year=None, filename=file.filename)
    PAPERS_DB.append(paper)
    return {"message": "Paper indexed", "paper": paper.dict()}

@router.post("/api/query", response_model=QueryResponse)
def query(req: QueryRequest):
    result = rag_query(req.question, req.top_k, req.paper_ids)
    return QueryResponse(**result)

@router.get("/api/papers")
def list_papers():
    return [p.dict() for p in PAPERS_DB]