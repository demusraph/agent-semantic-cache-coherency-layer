import json
import sqlite3
from fastapi import FastAPI
from typing import List, Dict, Any

# --- Core Infrastructure ---

class CacheMetrics:
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS cache_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query_hash TEXT,
                    hit_rate REAL,
                    latency_ms REAL,
                    timestamp REAL
                )
            """)

    def get_stats(self) -> List[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM cache_events ORDER BY timestamp DESC LIMIT 20")
            return [dict(row) for row in cursor.fetchall()]

# --- Web Application ---

app = FastAPI(title="Semantic Cache Coherency Layer")
metrics_engine = CacheMetrics()

@app.get("/api/metrics")
async def get_metrics():
    return metrics_engine.get_stats()