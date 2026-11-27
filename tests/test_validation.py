import unittest
from datetime import datetime, timedelta
from pydantic import ValidationError
from agent_semantic_cache_coherency_layer.models import CacheConfig, CacheEntry

class TestValidation(unittest.TestCase):
    """Exhaustive validation suite for ASCCL data models."""

    def test_cache_config_valid_defaults(self):
        """Verify default configuration values are within bounds."""
        config = CacheConfig()
        self.assertEqual(config.threshold, 0.95)
        self.assertEqual(config.ttl_seconds, 3600)
        self.assertEqual(config.max_entries, 1000)

    def test_cache_config_invalid_threshold_high(self):
        """Threshold must be <= 1.0."""
        with self.assertRaises(ValidationError):
            CacheConfig(threshold=1.01)

    def test_cache_config_invalid_threshold_low(self):
        """Threshold must be >= 0.0."""
        with self.assertRaises(ValidationError):
            CacheConfig(threshold=-0.1)

    def test_cache_config_invalid_ttl(self):
        """TTL must be strictly greater than 0."""
        with self.assertRaises(ValidationError):
            CacheConfig(ttl_seconds=0)

    def test_cache_config_invalid_max_entries(self):
        """Max entries must be strictly greater than 0."""
        with self.assertRaises(ValidationError):
            CacheConfig(max_entries=0)

    def test_cache_entry_required_fields(self):
        """Ensure CacheEntry requires mandatory fields."""
        with self.assertRaises(ValidationError):
            CacheEntry(prompt_hash="abc")  # Missing embedding and response

    def test_cache_entry_valid_instantiation(self):
        """Verify valid CacheEntry creation."""
        entry = CacheEntry(
            prompt_hash="test_hash",
            embedding=[0.1, 0.2, 0.3],
            response={"data": "test"}
        )
        self.assertEqual(entry.prompt_hash, "test_hash")
        self.assertEqual(len(entry.embedding), 3)
        self.assertIsInstance(entry.created_at, datetime)

    def test_cache_entry_expiration_logic(self):
        """Verify expiration logic with past timestamps."""
        past_time = datetime.utcnow() - timedelta(seconds=100)
        entry = CacheEntry(
            prompt_hash="h",
            embedding=[0.0],
            response={},
            created_at=past_time
        )
        # Should be expired if TTL is 50 seconds
        self.assertTrue(entry.is_expired(50))
        # Should not be expired if TTL is 150 seconds
        self.assertFalse(entry.is_expired(150))

    def test_cache_entry_metadata_default(self):
        """Verify metadata defaults to empty dict."""
        entry = CacheEntry(
            prompt_hash="h",
            embedding=[0.0],
            response={}
        )
        self.assertEqual(entry.metadata, {})

    def test_cache_entry_uuid_generation(self):
        """Verify unique ID generation for entries."""
        entry1 = CacheEntry(prompt_hash="h1", embedding=[0.0], response={})
        entry2 = CacheEntry(prompt_hash="h2", embedding=[0.0], response={})
        self.assertNotEqual(entry1.id, entry2.id)

if __name__ == "__main__":
    unittest.main()