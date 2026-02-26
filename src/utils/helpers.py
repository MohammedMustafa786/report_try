"""Utility helper functions for HR Chatbot."""
import hashlib
import re
from typing import Any, Dict, List
from pathlib import Path
import requests
from tqdm import tqdm


def hash_email(email: str) -> str:
    """Hash email address for PII protection."""
    return hashlib.sha256(email.encode()).hexdigest()[:16]


def sanitize_pii(text: str) -> str:
    """Remove or hash PII from text."""
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    text = re.sub(email_pattern, lambda m: f"[EMAIL:{hash_email(m.group())}]", text)
    
    # Phone pattern (basic)
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    text = re.sub(phone_pattern, '[PHONE:REDACTED]', text)
    
    # SSN pattern (US format)
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    text = re.sub(ssn_pattern, '[SSN:REDACTED]', text)
    
    return text


def download_file(url: str, destination: Path, chunk_size: int = 8192) -> bool:
    """
    Download file from URL to destination with progress bar.
    
    Args:
        url: URL to download from
        destination: Path to save file
        chunk_size: Size of chunks for streaming download
        
    Returns:
        True if successful, False otherwise
    """
    try:
        response = requests.get(url, stream=True, timeout=30)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        destination.parent.mkdir(parents=True, exist_ok=True)
        
        with open(destination, 'wb') as f, tqdm(
            desc=destination.name,
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as progress_bar:
            for chunk in response.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    progress_bar.update(len(chunk))
        
        return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return False


def format_sources(sources: List[Dict[str, Any]]) -> str:
    """
    Format source documents for display.
    
    Args:
        sources: List of source document metadata
        
    Returns:
        Formatted string with source information
    """
    if not sources:
        return "No sources available."
    
    formatted = []
    for i, source in enumerate(sources, 1):
        doc_name = source.get('title', source.get('source', 'Unknown'))
        page = source.get('page', source.get('page_number', 'N/A'))
        score = source.get('score', 0)
        
        formatted.append(f"{i}. **{doc_name}** (Page {page}) - Relevance: {score:.2f}")
    
    return "\n".join(formatted)


def truncate_text(text: str, max_length: int = 1000) -> str:
    """Truncate text to maximum length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."


def extract_page_number(metadata: Dict[str, Any]) -> int:
    """Extract page number from document metadata."""
    # Try various common metadata keys
    for key in ['page', 'page_number', 'page_num', 'pageNumber']:
        if key in metadata:
            try:
                return int(metadata[key])
            except (ValueError, TypeError):
                pass
    return 0


def clean_text(text: str) -> str:
    """Clean and normalize text."""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters that might cause issues
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)
    return text.strip()


def calculate_token_count(text: str, model: str = "gpt-4") -> int:
    """
    Estimate token count for text.
    Simple heuristic: ~4 chars per token for English text.
    For production, use tiktoken for accurate counts.
    """
    try:
        import tiktoken
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except Exception:
        # Fallback to simple estimation
        return len(text) // 4


def validate_query(query: str, max_length: int = 1000) -> tuple[bool, str]:
    """
    Validate user query.
    
    Returns:
        (is_valid, error_message)
    """
    if not query or not query.strip():
        return False, "Query cannot be empty."
    
    if len(query) > max_length:
        return False, f"Query too long. Maximum length is {max_length} characters."
    
    # Check for potential injection attempts (basic)
    suspicious_patterns = [
        r'<script',
        r'javascript:',
        r'eval\(',
        r'__import__',
    ]
    
    for pattern in suspicious_patterns:
        if re.search(pattern, query, re.IGNORECASE):
            return False, "Query contains suspicious content."
    
    return True, ""


def generate_conversation_id() -> str:
    """Generate unique conversation ID."""
    import uuid
    return str(uuid.uuid4())


def format_timestamp(timestamp: Any) -> str:
    """Format timestamp for display."""
    from datetime import datetime
    
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.fromisoformat(timestamp)
        except ValueError:
            return timestamp
    
    if isinstance(timestamp, datetime):
        return timestamp.strftime("%Y-%m-%d %H:%M:%S")
    
    return str(timestamp)


def get_file_extension(filename: str) -> str:
    """Get file extension in lowercase."""
    return Path(filename).suffix.lower()


def is_supported_file(filename: str) -> bool:
    """Check if file type is supported."""
    supported_extensions = {'.pdf', '.docx', '.doc', '.txt', '.md'}
    return get_file_extension(filename) in supported_extensions
