"""
Build and save FAISS index for KrishiSahay knowledge base.
Run this script once to pre-build the index for faster startup.
Usage: python scripts/build_index.py
"""
import sys
import os
import json
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.knowledge_base import KnowledgeBase


def build_faiss_index():
    print("[IndexBuilder] Starting FAISS index build...")

    try:
        import faiss
        from sentence_transformers import SentenceTransformer
    except ImportError as e:
        print(f"[IndexBuilder] Missing dependency: {e}")
        print("Run: pip install faiss-cpu sentence-transformers")
        sys.exit(1)

    kb = KnowledgeBase()
    documents = kb.get_all_documents()
    print(f"[IndexBuilder] Loaded {len(documents)} documents from knowledge base.")

    texts = [doc["content"] for doc in documents]

    print("[IndexBuilder] Loading sentence transformer model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("[IndexBuilder] Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True)
    embeddings = np.array(embeddings).astype("float32")

    dimension = embeddings.shape[1]
    print(f"[IndexBuilder] Embedding dimension: {dimension}")

    # Build FAISS flat index (for small datasets; use IVF for large datasets)
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)
    print(f"[IndexBuilder] FAISS index built. Total vectors: {index.ntotal}")

    # Save index and metadata
    os.makedirs("models", exist_ok=True)
    faiss.write_index(index, "models/krishisahay.index")

    with open("models/documents_metadata.json", "w", encoding="utf-8") as f:
        json.dump([{"id": d["id"], "title": d["title"], "category": d["category"],
                    "source": d["source"]} for d in documents], f, indent=2, ensure_ascii=False)

    print("[IndexBuilder] Saved: models/krishisahay.index")
    print("[IndexBuilder] Saved: models/documents_metadata.json")
    print(f"[IndexBuilder] Done! Index contains {index.ntotal} vectors.")


if __name__ == "__main__":
    build_faiss_index()
