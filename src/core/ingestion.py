"""Document ingestion module for loading and processing HR policy documents."""
import os
from pathlib import Path
from typing import List, Dict, Any
from tqdm import tqdm

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.document_loaders.word_document import UnstructuredWordDocumentLoader

from src.utils.config import get_settings, get_raw_docs_path, get_default_sources
from src.utils.helpers import download_file, clean_text, is_supported_file


def load_pdf(file_path: Path) -> List[Document]:
    """Load PDF document."""
    try:
        loader = PyPDFLoader(str(file_path))
        documents = loader.load()
        
        # Add filename to metadata
        for doc in documents:
            doc.metadata['source_file'] = file_path.name
            doc.metadata['file_type'] = 'pdf'
            # Clean text
            doc.page_content = clean_text(doc.page_content)
        
        return documents
    except Exception as e:
        print(f"Error loading PDF {file_path}: {e}")
        return []


def load_docx(file_path: Path) -> List[Document]:
    """Load DOCX document."""
    try:
        loader = Docx2txtLoader(str(file_path))
        documents = loader.load()
        
        # Add metadata and clean
        for doc in documents:
            doc.metadata['source_file'] = file_path.name
            doc.metadata['file_type'] = 'docx'
            doc.metadata['page'] = 1  # DOCX doesn't have pages
            doc.page_content = clean_text(doc.page_content)
        
        return documents
    except Exception as e:
        print(f"Error loading DOCX {file_path}: {e}")
        return []


def load_text(file_path: Path) -> List[Document]:
    """Load plain text document."""
    try:
        loader = TextLoader(str(file_path), encoding='utf-8')
        documents = loader.load()
        
        for doc in documents:
            doc.metadata['source_file'] = file_path.name
            doc.metadata['file_type'] = 'txt'
            doc.metadata['page'] = 1
            doc.page_content = clean_text(doc.page_content)
        
        return documents
    except Exception as e:
        print(f"Error loading text file {file_path}: {e}")
        return []


def load_document(file_path: Path) -> List[Document]:
    """
    Load a document based on its file extension.
    
    Args:
        file_path: Path to the document
        
    Returns:
        List of Document objects
    """
    if not file_path.exists():
        print(f"File not found: {file_path}")
        return []
    
    extension = file_path.suffix.lower()
    
    if extension == '.pdf':
        return load_pdf(file_path)
    elif extension in ['.docx', '.doc']:
        return load_docx(file_path)
    elif extension in ['.txt', '.md']:
        return load_text(file_path)
    else:
        print(f"Unsupported file type: {extension}")
        return []


def load_documents(paths: List[str] = None) -> List[Document]:
    """
    Load multiple documents from paths or default directory.
    
    Args:
        paths: List of file paths to load. If None, loads all from raw_docs directory.
        
    Returns:
        List of all loaded documents
    """
    all_documents = []
    
    if paths is None:
        # Load all documents from raw_docs directory
        docs_dir = get_raw_docs_path()
        paths = [str(f) for f in docs_dir.iterdir() if f.is_file() and is_supported_file(f.name)]
    
    print(f"Loading {len(paths)} document(s)...")
    
    for path in tqdm(paths, desc="Loading documents"):
        file_path = Path(path)
        documents = load_document(file_path)
        all_documents.extend(documents)
        
        if documents:
            print(f"  ✓ Loaded {len(documents)} pages from {file_path.name}")
    
    print(f"\nTotal pages loaded: {len(all_documents)}")
    return all_documents


def split_documents(
    documents: List[Document],
    chunk_size: int = None,
    chunk_overlap: int = None
) -> List[Document]:
    """
    Split documents into chunks.
    
    Args:
        documents: List of documents to split
        chunk_size: Size of each chunk (tokens)
        chunk_overlap: Overlap between chunks
        
    Returns:
        List of document chunks
    """
    settings = get_settings()
    
    if chunk_size is None:
        chunk_size = settings.chunk_size
    if chunk_overlap is None:
        chunk_overlap = settings.chunk_overlap
    
    print(f"\nSplitting documents (chunk_size={chunk_size}, overlap={chunk_overlap})...")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    
    # Add chunk index to metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata['chunk_index'] = i
    
    print(f"Created {len(chunks)} chunks")
    return chunks


def download_default_documents() -> List[Path]:
    """
    Download default HR policy documents from URLs.
    
    Returns:
        List of paths to downloaded files
    """
    sources = get_default_sources()
    docs_dir = get_raw_docs_path()
    downloaded_files = []
    
    print("Downloading default HR policy documents...")
    
    for source in sources:
        file_name = source['name']
        url = source['url']
        destination = docs_dir / file_name
        
        # Skip if already exists
        if destination.exists():
            print(f"  ✓ {file_name} already exists")
            downloaded_files.append(destination)
            continue
        
        print(f"  Downloading {file_name}...")
        if download_file(url, destination):
            print(f"  ✓ Downloaded {file_name}")
            downloaded_files.append(destination)
        else:
            print(f"  ✗ Failed to download {file_name}")
    
    return downloaded_files


def ingest_and_index(
    paths: List[str] = None,
    download_defaults: bool = True,
    chunk_size: int = None,
    chunk_overlap: int = None
) -> List[Document]:
    """
    Complete ingestion pipeline: download, load, and split documents.
    
    Args:
        paths: Specific paths to ingest. If None, uses all in raw_docs
        download_defaults: Whether to download default documents first
        chunk_size: Chunk size for splitting
        chunk_overlap: Overlap for splitting
        
    Returns:
        List of document chunks ready for embedding
    """
    print("=" * 60)
    print("HR CHATBOT - DOCUMENT INGESTION PIPELINE")
    print("=" * 60)
    
    # Step 1: Download default documents
    if download_defaults:
        download_default_documents()
    
    # Step 2: Load documents
    documents = load_documents(paths)
    
    if not documents:
        print("\n⚠️  No documents loaded! Please add documents to data/raw_docs/")
        return []
    
    # Step 3: Split into chunks
    chunks = split_documents(documents, chunk_size, chunk_overlap)
    
    print("\n" + "=" * 60)
    print(f"✓ Ingestion complete: {len(chunks)} chunks ready for indexing")
    print("=" * 60)
    
    return chunks


def list_ingested_documents() -> Dict[str, Any]:
    """
    List all documents in raw_docs directory.
    
    Returns:
        Dictionary with document information
    """
    docs_dir = get_raw_docs_path()
    documents = []
    
    for file_path in docs_dir.iterdir():
        if file_path.is_file() and is_supported_file(file_path.name):
            documents.append({
                'name': file_path.name,
                'path': str(file_path),
                'size': file_path.stat().st_size,
                'type': file_path.suffix.lower()
            })
    
    return {
        'count': len(documents),
        'documents': documents
    }


# CLI interface for running ingestion
if __name__ == "__main__":
    import sys
    
    # Allow command line arguments for custom paths
    custom_paths = sys.argv[1:] if len(sys.argv) > 1 else None
    
    # Run ingestion pipeline
    chunks = ingest_and_index(paths=custom_paths)
    
    if chunks:
        # Import here to avoid circular dependency
        from src.core.embeddings_store import create_vector_store
        
        print("\nCreating vector store...")
        vector_store = create_vector_store(chunks)
        
        if vector_store:
            print("\n✓ Vector store created successfully!")
            print("You can now run the chatbot with: streamlit run src/app.py")
        else:
            print("\n✗ Failed to create vector store")
            sys.exit(1)
    else:
        print("\n✗ No documents to index")
        sys.exit(1)
