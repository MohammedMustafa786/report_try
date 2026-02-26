"""Vector store management for embeddings."""
import os
from pathlib import Path
from typing import List, Optional
from langchain.docstore.document import Document
from langchain_community.vectorstores import FAISS, Chroma
from langchain_openai import OpenAIEmbeddings

from src.utils.config import get_settings, get_vector_store_path


def get_embeddings():
    """Get OpenAI embeddings instance."""
    settings = get_settings()
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key
    )


def create_vector_store(chunks: List[Document], store_type: str = None) -> Optional[object]:
    """
    Create vector store from document chunks.
    
    Args:
        chunks: List of document chunks
        store_type: 'faiss' or 'chroma'. Uses config default if None.
        
    Returns:
        Vector store object
    """
    if not chunks:
        print("No chunks provided")
        return None
    
    settings = get_settings()
    store_type = store_type or settings.vector_store_type
    vector_store_path = get_vector_store_path()
    
    print(f"Creating {store_type.upper()} vector store with {len(chunks)} chunks...")
    
    try:
        embeddings = get_embeddings()
        
        if store_type.lower() == 'faiss':
            vector_store = FAISS.from_documents(chunks, embeddings)
            # Persist to disk
            faiss_path = vector_store_path / "faiss_index"
            vector_store.save_local(str(faiss_path))
            print(f"✓ FAISS index saved to {faiss_path}")
            
        elif store_type.lower() == 'chroma':
            chroma_path = vector_store_path / "chroma_db"
            vector_store = Chroma.from_documents(
                documents=chunks,
                embedding=embeddings,
                persist_directory=str(chroma_path)
            )
            print(f"✓ Chroma DB saved to {chroma_path}")
            
        else:
            print(f"Unsupported vector store type: {store_type}")
            return None
        
        return vector_store
        
    except Exception as e:
        print(f"Error creating vector store: {e}")
        return None


def load_vector_store(store_type: str = None) -> Optional[object]:
    """
    Load existing vector store from disk.
    
    Args:
        store_type: 'faiss' or 'chroma'. Uses config default if None.
        
    Returns:
        Vector store object or None if not found
    """
    settings = get_settings()
    store_type = store_type or settings.vector_store_type
    vector_store_path = get_vector_store_path()
    
    try:
        embeddings = get_embeddings()
        
        if store_type.lower() == 'faiss':
            faiss_path = vector_store_path / "faiss_index"
            if not faiss_path.exists():
                print(f"FAISS index not found at {faiss_path}")
                return None
            vector_store = FAISS.load_local(
                str(faiss_path),
                embeddings,
                allow_dangerous_deserialization=True
            )
            print(f"✓ Loaded FAISS index from {faiss_path}")
            
        elif store_type.lower() == 'chroma':
            chroma_path = vector_store_path / "chroma_db"
            if not chroma_path.exists():
                print(f"Chroma DB not found at {chroma_path}")
                return None
            vector_store = Chroma(
                persist_directory=str(chroma_path),
                embedding_function=embeddings
            )
            print(f"✓ Loaded Chroma DB from {chroma_path}")
            
        else:
            print(f"Unsupported vector store type: {store_type}")
            return None
        
        return vector_store
        
    except Exception as e:
        print(f"Error loading vector store: {e}")
        return None


def vector_store_exists(store_type: str = None) -> bool:
    """Check if vector store exists."""
    settings = get_settings()
    store_type = store_type or settings.vector_store_type
    vector_store_path = get_vector_store_path()
    
    if store_type.lower() == 'faiss':
        return (vector_store_path / "faiss_index").exists()
    elif store_type.lower() == 'chroma':
        return (vector_store_path / "chroma_db").exists()
    
    return False


def delete_vector_store(store_type: str = None):
    """Delete existing vector store."""
    import shutil
    
    settings = get_settings()
    store_type = store_type or settings.vector_store_type
    vector_store_path = get_vector_store_path()
    
    if store_type.lower() == 'faiss':
        path = vector_store_path / "faiss_index"
    else:
        path = vector_store_path / "chroma_db"
    
    if path.exists():
        shutil.rmtree(path)
        print(f"✓ Deleted vector store at {path}")
    else:
        print("Vector store not found")


def reindex_documents(chunks: List[Document]) -> bool:
    """Delete old index and create new one."""
    print("Reindexing documents...")
    delete_vector_store()
    vector_store = create_vector_store(chunks)
    return vector_store is not None
