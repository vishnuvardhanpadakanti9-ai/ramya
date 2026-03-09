"""
Offline Cache Module for KrishiSahay.
Implements SQLite-based local caching of Q&A pairs for offline/low-connectivity use.
"""
import sqlite3
import json
import hashlib
import os
from datetime import datetime
from typing import Optional, Dict


DB_PATH = "data/krishisahay_cache.db"


class OfflineCache:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize SQLite database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS query_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_hash TEXT UNIQUE NOT NULL,
                query_text TEXT NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT,
                confidence REAL,
                language TEXT DEFAULT 'en',
                category TEXT,
                created_at TEXT,
                access_count INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS popular_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query_text TEXT NOT NULL,
                category TEXT,
                language TEXT DEFAULT 'en',
                cached_answer TEXT,
                view_count INTEGER DEFAULT 0
            )
        """)

        conn.commit()
        conn.close()
        self._seed_popular_queries()

    def _seed_popular_queries(self):
        """Pre-populate with the most common farmer queries."""
        common_queries = [
            ("How to control stem borer in rice?", "Pest Control", "en"),
            ("What fertilizer is best for wheat?", "Fertilizers", "en"),
            ("How to apply for PM-KISAN?", "Government Schemes", "en"),
            ("What is the sowing time for kharif crops?", "Crop Management", "en"),
            ("How to treat tomato leaf curl virus?", "Pest Control", "en"),
            ("What are symptoms of nitrogen deficiency?", "Fertilizers", "en"),
            ("How to get crop insurance?", "Government Schemes", "en"),
            ("Best variety of rice for my region?", "Crop Management", "en"),
        ]

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        for query, category, lang in common_queries:
            cursor.execute(
                "INSERT OR IGNORE INTO popular_queries (query_text, category, language) VALUES (?, ?, ?)",
                (query, category, lang)
            )
        conn.commit()
        conn.close()

    def _hash_query(self, query: str) -> str:
        """Generate a consistent hash for a query."""
        normalized = query.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()

    def get_cached_response(self, query: str) -> Optional[Dict]:
        """Check if a cached response exists for this query."""
        query_hash = self._hash_query(query)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT answer, sources, confidence, language FROM query_cache WHERE query_hash = ?",
            (query_hash,)
        )
        row = cursor.fetchone()

        if row:
            # Update access count
            cursor.execute(
                "UPDATE query_cache SET access_count = access_count + 1 WHERE query_hash = ?",
                (query_hash,)
            )
            conn.commit()
            conn.close()
            return {
                "answer": row[0],
                "sources": json.loads(row[1]) if row[1] else [],
                "confidence": row[2],
                "language": row[3],
                "from_cache": True
            }

        conn.close()
        return None

    def cache_response(self, query: str, answer: str, sources: list,
                       confidence: float, language: str = "en", category: str = ""):
        """Save a query-response pair to cache."""
        query_hash = self._hash_query(query)
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO query_cache
            (query_hash, query_text, answer, sources, confidence, language, category, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            query_hash, query, answer,
            json.dumps(sources), confidence, language, category,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()

    def get_popular_queries(self, limit: int = 10) -> list:
        """Get the most frequently accessed queries."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT query_text, category, view_count FROM popular_queries ORDER BY view_count DESC LIMIT ?",
            (limit,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [{"query": r[0], "category": r[1], "views": r[2]} for r in rows]

    def get_cache_stats(self) -> dict:
        """Return cache statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*), SUM(access_count) FROM query_cache")
        row = cursor.fetchone()
        conn.close()
        return {
            "total_cached_queries": row[0] or 0,
            "total_cache_hits": row[1] or 0
        }
