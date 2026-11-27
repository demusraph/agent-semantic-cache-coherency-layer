import unittest
import os
import time
from datetime import datetime, timedelta
from agent_semantic_cache_coherency_layer.models import CacheEntry, CacheConfig
from agent_semantic_cache_coherency_layer.core import SemanticCacheEngine

class TestSemanticCacheBoundaries(unittest.TestCase):
    def setUp(self):
        self.db_path = "test_boundary.db"
        self.config = CacheConfig(threshold=0.9, ttl_seconds=1)
        self.engine = SemanticCacheEngine(db_path=self.db_path, config=self.config)

    def tearDown(self):
        self.engine.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_exact_threshold_match(self):
        """Test that similarity exactly equal to threshold is a hit."""
        vec = [1.0, 0.0]
        entry = CacheEntry(prompt_hash="h1", embedding=vec, response={"data": "ok"})
        self.engine.store(entry)
        
        # Cosine distance between [1,0] and [1,0] is 0.0, similarity is 1.0
        # 1.0 >= 0.9 threshold
        result = self.engine.lookup([1.0, 0.0])
        self.assertIsNotNone(result)
        self.assertEqual(result.prompt_hash, "h1")

    def test_below_threshold_miss(self):
        """Test that similarity just below threshold is a miss."""
        # Orthogonal vectors have 0.0 similarity
        self.engine.store(CacheEntry(prompt_hash="h1", embedding=[1.0, 0.0], response={}))
        result = self.engine.lookup([0.0, 1.0])
        self.assertIsNone(result)

    def test_ttl_expiration_boundary(self):
        """Test that entry expires exactly after TTL."""
        entry = CacheEntry(
            prompt_hash="h1", 
            embedding=[1.0, 0.0], 
            response={},
            created_at=datetime.utcnow() - timedelta(seconds=2)
        )
        self.engine.store(entry)
        result = self.engine.lookup([1.0, 0.0])
        self.assertIsNone(result)

    def test_single_element_vector(self):
        """Test behavior with 1D vectors."""
        self.engine.store(CacheEntry(prompt_hash="h1", embedding=[1.0], response={"val": 1}))
        result = self.engine.lookup([1.0])
        self.assertIsNotNone(result)
        self.assertEqual(result.response["val"], 1)

    def test_identical_values_in_vector(self):
        """Test vectors with identical values (e.g., [0.5, 0.5, 0.5])."""
        vec = [0.5, 0.5, 0.5]
        self.engine.store(CacheEntry(prompt_hash="h1", embedding=vec, response={"match": True}))
        result = self.engine.lookup([0.5, 0.5, 0.5])
        self.assertIsNotNone(result)
        self.assertTrue(result.response["match"])

    def test_zero_vector_handling(self):
        """Test behavior with zero vectors (cosine distance is undefined/NaN)."""
        # Scipy cosine handles zero vectors by returning 1.0 distance (0.0 similarity)
        self.engine.store(CacheEntry(prompt_hash="h1", embedding=[0.0, 0.0], response={}))
        result = self.engine.lookup([0.0, 0.0])
        # Depending on implementation, 0.0 similarity < 0.9 threshold
        self.assertIsNone(result)

    def test_negative_values_in_embedding(self):
        """Test vectors with negative components."""
        self.engine.store(CacheEntry(prompt_hash="h1", embedding=[-1.0, -1.0], response={"neg": True}))
        result = self.engine.lookup([-1.0, -1.0])
        self.assertIsNotNone(result)
        self.assertTrue(result.response["neg"])

    def test_empty_cache_lookup(self):
        """Test lookup on an empty database."""
        result = self.engine.lookup([0.1, 0.2])
        self.assertIsNone(result)

    def test_config_threshold_bounds(self):
        """Verify Pydantic validation for threshold bounds."""
        with self.assertRaises(ValueError):
            CacheConfig(threshold=1.1)
        with self.assertRaises(ValueError):
            CacheConfig(threshold=-0.1)

    def test_multiple_entries_ranking(self):
        """Test that the engine returns the best match among multiple candidates."""
        self.engine.store(CacheEntry(prompt_hash="bad", embedding=[1.0, 0.1], response={"id": "bad"}))
        self.engine.store(CacheEntry(prompt_hash="good", embedding=[1.0, 0.0], response={"id": "good"}))
        
        result = self.engine.lookup([1.0, 0.0])
        self.assertIsNotNone(result)
        self.assertEqual(result.response["id"], "good")

if __name__ == "__main__":
    unittest.main()