"""Tests for document retrieval."""
import pytest
from src.core.embeddings_store import vector_store_exists
from src.utils.helpers import validate_query


def test_vector_store_exists():
    """Test if vector store existence check works."""
    # This will check both FAISS and Chroma
    result = vector_store_exists('faiss')
    assert isinstance(result, bool)


def test_query_validation():
    """Test query validation."""
    # Valid query
    is_valid, msg = validate_query("What is the leave policy?")
    assert is_valid is True
    
    # Empty query
    is_valid, msg = validate_query("")
    assert is_valid is False
    
    # Too long query
    is_valid, msg = validate_query("a" * 2000)
    assert is_valid is False


def test_query_sanitization():
    """Test that queries with suspicious content are caught."""
    is_valid, msg = validate_query("<script>alert('xss')</script>")
    assert is_valid is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
