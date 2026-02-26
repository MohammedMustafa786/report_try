"""Tests for document ingestion."""
import pytest
from pathlib import Path
from src.core.ingestion import load_document, split_documents
from langchain.docstore.document import Document


def test_split_documents():
    """Test document splitting."""
    # Create sample documents
    docs = [
        Document(page_content="This is a test document. " * 100, metadata={"source": "test.pdf"}),
        Document(page_content="Another test document. " * 100, metadata={"source": "test2.pdf"})
    ]
    
    # Split documents
    chunks = split_documents(docs, chunk_size=500, chunk_overlap=50)
    
    # Assertions
    assert len(chunks) > len(docs), "Should create more chunks than documents"
    assert all('chunk_index' in chunk.metadata for chunk in chunks)
    assert all(len(chunk.page_content) <= 550 for chunk in chunks)  # Allow some margin


def test_document_metadata():
    """Test that metadata is preserved during ingestion."""
    docs = [Document(page_content="Test content", metadata={"source": "test.pdf", "page": 1})]
    chunks = split_documents(docs, chunk_size=100)
    
    assert chunks[0].metadata.get("source") == "test.pdf"
    assert chunks[0].metadata.get("page") == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
