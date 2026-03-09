"""
Query Engine: Handles RAG (Retrieval Augmented Generation) pipeline
using FAISS for vector search and IBM Watson AI for response generation.
"""
import os
import json
import numpy as np
from typing import Optional
import faiss
from sentence_transformers import SentenceTransformer

from app.knowledge_base import KnowledgeBase
from app.ibm_client import IBMWatsonClient


class QueryEngine:
    def __init__(self):
        self.knowledge_base = KnowledgeBase()
        self.ibm_client = IBMWatsonClient()
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        self.index = None
        self.documents = []
        self._build_index()

    def _build_index(self):
        """Build FAISS index from knowledge base documents."""
        print("[KrishiSahay] Building FAISS index...")
        self.documents = self.knowledge_base.get_all_documents()
        if not self.documents:
            print("[KrishiSahay] Warning: No documents found in knowledge base.")
            return

        texts = [doc["content"] for doc in self.documents]
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        embeddings = np.array(embeddings).astype("float32")

        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        print(f"[KrishiSahay] FAISS index built with {len(self.documents)} documents.")

    def _retrieve_context(self, query: str, top_k: int = 5) -> list:
        """Retrieve top-k relevant documents for the query."""
        if self.index is None or len(self.documents) == 0:
            return []

        query_embedding = self.embedding_model.encode([query]).astype("float32")
        distances, indices = self.index.search(query_embedding, top_k)

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.documents):
                doc = self.documents[idx].copy()
                doc["score"] = float(1 / (1 + dist))  # Convert L2 distance to similarity
                results.append(doc)
        return results

    def _build_prompt(self, query: str, context_docs: list, location: Optional[str], crop_type: Optional[str]) -> str:
        """Build a structured prompt for the LLM."""
        context_text = "\n\n".join([
            f"[Source: {doc.get('source', 'Agricultural Database')}]\n{doc['content']}"
            for doc in context_docs
        ])

        location_info = f"\nFarmer's Location: {location}" if location else ""
        crop_info = f"\nCrop Type: {crop_type}" if crop_type else ""

        prompt = f"""You are KrishiSahay, an expert agricultural assistant helping Indian farmers.
Answer the farmer's question clearly, practically, and in simple language.
Provide actionable advice based on the context below.{location_info}{crop_info}

--- KNOWLEDGE BASE CONTEXT ---
{context_text}
--- END CONTEXT ---

Farmer's Question: {query}

Instructions:
- Give a direct, helpful answer based on the context
- Include specific quantities, timings, or steps where relevant
- Mention any relevant government schemes if applicable
- Keep language simple and farmer-friendly
- If context doesn't fully answer, use general agricultural knowledge

Answer:"""
        return prompt

    def answer_query(self, query: str, location: Optional[str] = None, crop_type: Optional[str] = None) -> dict:
        """Main method: retrieve context + generate answer."""
        # Retrieve relevant documents
        context_docs = self._retrieve_context(query, top_k=5)

        # Build sources list
        sources = [
            {
                "title": doc.get("title", "Agricultural Knowledge Base"),
                "source": doc.get("source", "KrishiSahay DB"),
                "relevance": round(doc.get("score", 0.8), 3)
            }
            for doc in context_docs
        ]

        # Calculate confidence from retrieval scores
        confidence = float(np.mean([doc.get("score", 0.5) for doc in context_docs])) if context_docs else 0.5

        # Build prompt
        prompt = self._build_prompt(query, context_docs, location, crop_type)

        # Generate answer via IBM Watson or fallback
        answer = self.ibm_client.generate_response(prompt)

        # Generate related queries
        related_queries = self._generate_related_queries(query, crop_type)

        return {
            "answer": answer,
            "sources": sources,
            "confidence": min(confidence * 1.2, 1.0),  # Slightly boost confidence
            "related_queries": related_queries
        }

    def _generate_related_queries(self, query: str, crop_type: Optional[str]) -> list:
        """Generate related follow-up queries for the farmer."""
        crop = crop_type or "crops"
        base_related = [
            f"Best fertilizer schedule for {crop}",
            f"Common pests affecting {crop} and remedies",
            "Government subsidy schemes for farmers 2024",
            f"Irrigation methods for {crop}",
            "Soil testing and improvement methods"
        ]
        # Return top 3 that don't overlap with original query
        query_words = set(query.lower().split())
        filtered = [q for q in base_related if not any(w in q.lower() for w in query_words)]
        return filtered[:3] if filtered else base_related[:3]
