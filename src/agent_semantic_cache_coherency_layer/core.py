import sqlite3
import json
import numpy as np
from datetime import datetime
from scipy.spatial.distance import cosine
from typing import List, Optional, Tuple
from .models import CacheEntry, CacheConfig

class SemanticCacheEngine:
    def __init__(self, db_path: str = "asccl_cache.db", config: CacheConfig = CacheConfig()):
        self.config = config
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                id TEXT PRIMARY KEY,
                prompt_hash TEXT,
                embedding BLOB,
                response TEXT,
                created_at TIMESTAMP
            )
        """)
        self.conn.commit()

    def _serialize_vector(self, vector: List[float]) -> bytes:
        return np.array(vector, dtype=np.float32).tobytes()

    def _deserialize_vector(self, blob: bytes) -> np.ndarray:
        return np.frombuffer(blob, dtype=np.float32)

    def store(self, entry: CacheEntry):
        self.conn.execute(
            "INSERT OR REPLACE INTO cache VALUES (?, ?, ?, ?, ?)",
            (entry.id, entry.prompt_hash, self._serialize_vector(entry.embedding), 
             json.dumps(entry.response), entry.created_at.isoformat())
        )
        self.conn.commit()

    def lookup(self, query_embedding: List[float]) -> Optional[CacheEntry]:
        cursor = self.conn.execute("SELECT * FROM cache")
        best_match: Optional[Tuple[float, CacheEntry]] = None
        query_vec = np.array(query_embedding)

        for row in cursor:
            entry_id, p_hash, emb_blob, resp_json, created = row
            stored_vec = self._deserialize_vector(emb_blob)
            
            # 1 - cosine distance = cosine similarity
            # Handle potential NaN from zero vectors
            dist = cosine(query_vec, stored_vec)
            similarity = 1.0 - dist if not np.isnan(dist) else 0.0
            
            if similarity >= self.config.threshold:
                if best_match is None or similarity > best_match[0]:
                    entry = CacheEntry(
                        id=entry_id,
                        prompt_hash=p_hash,
                        embedding=stored_vec.tolist(),
                        response=json.loads(resp_json),
                        created_at=datetime.fromisoformat(created)
                    )
                    if not entry.is_expired(self.config.ttl_seconds):
                        best_match = (similarity, entry)
        
        return best_match[1] if best_match else None

    def close(self):
        self.conn.close()