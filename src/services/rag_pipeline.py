# src/services/rag_pipeline.py
import ollama
from src.services.qdrant_client import search
from src.services.embedding_service import get_embeddings
from src.config import settings

def rag_query(question: str, top_k: int = 5, paper_ids=None):
    query_vec = get_embeddings([question])[0]
    results = search(query_vec, top_k, paper_ids)

    context = ""
    citations = []
    for hit in results:
        p = hit.payload
        snippet = p["text"][:500] + "..." if len(p["text"]) > 500 else p["text"]
        context += f"[Source: {p['title']}, Section: {p['section']}, Page: {p['page']}]\n{snippet}\n\n"
        citations.append({
            "paper_title": p["title"],
            "section": p["section"],
            "page": p["page"],
            "relevance_score": round(hit.score, 3)
        })

    prompt = f"""You are a precise research assistant. Answer using **only** the provided context.

Question: {question}

Context:
{context}

Answer in 2–4 sentences. End with citations like: [Title, Page X]."""

    response = ollama.generate(model=settings.OLLAMA_MODEL, prompt=prompt)
    answer = response['response'].strip()

    return {
        "answer": answer,
        "citations": citations,
        "sources_used": list(set(c["paper_title"] for c in citations)),
        "confidence": round(sum(c["relevance_score"] for c in citations) / len(citations), 3) if citations else 0
    }