from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

from app.query_engine import QueryEngine
from app.language_handler import LanguageHandler

app = FastAPI(
    title="KrishiSahay API",
    description="Generative AI-Powered Agricultural Query Resolution System",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")

query_engine = QueryEngine()
language_handler = LanguageHandler()


class QueryRequest(BaseModel):
    query: str
    language: Optional[str] = "en"
    farmer_location: Optional[str] = None
    crop_type: Optional[str] = None


class QueryResponse(BaseModel):
    answer: str
    sources: list
    confidence: float
    language: str
    related_queries: list


@app.get("/", response_class=HTMLResponse)
async def root():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.post("/query", response_model=QueryResponse)
async def resolve_query(request: QueryRequest):
    """Main endpoint to resolve farmer queries using RAG + GenAI"""
    try:
        detected_lang = language_handler.detect_language(request.query)
        english_query = language_handler.translate_to_english(request.query, detected_lang)

        result = query_engine.answer_query(
            query=english_query,
            location=request.farmer_location,
            crop_type=request.crop_type
        )

        target_lang = request.language if request.language != "auto" else detected_lang
        final_answer = language_handler.translate_from_english(result["answer"], target_lang)

        return QueryResponse(
            answer=final_answer,
            sources=result["sources"],
            confidence=result["confidence"],
            language=target_lang,
            related_queries=result["related_queries"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "KrishiSahay"}


@app.get("/languages")
async def get_supported_languages():
    return {"languages": language_handler.get_supported_languages()}


@app.get("/categories")
async def get_query_categories():
    return {
        "categories": [
            "Crop Management", "Pest Control", "Fertilizers & Nutrients",
            "Government Schemes", "Weather & Irrigation", "Market Prices",
            "Soil Health", "Seeds & Varieties"
        ]
    }


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
