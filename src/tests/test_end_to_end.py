"""End-to-end tests for HR Chatbot."""
import pytest
from src.core.prompts import is_greeting, get_greeting_response
from src.utils.helpers import sanitize_pii, hash_email


def test_greeting_detection():
    """Test greeting detection."""
    assert is_greeting("hello") is True
    assert is_greeting("hi") is True
    assert is_greeting("What is the leave policy?") is False


def test_greeting_response():
    """Test greeting responses."""
    response = get_greeting_response("hello")
    assert len(response) > 0
    assert isinstance(response, str)


def test_pii_sanitization():
    """Test PII sanitization."""
    text = "Contact me at john.doe@example.com or 555-123-4567"
    sanitized = sanitize_pii(text)
    
    # Email should be hashed
    assert "john.doe@example.com" not in sanitized
    assert "[EMAIL:" in sanitized
    
    # Phone should be redacted
    assert "555-123-4567" not in sanitized
    assert "[PHONE:REDACTED]" in sanitized


def test_email_hashing():
    """Test email hashing consistency."""
    email = "test@example.com"
    hash1 = hash_email(email)
    hash2 = hash_email(email)
    
    assert hash1 == hash2  # Same email should hash to same value
    assert len(hash1) == 16  # Should be 16 chars


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
