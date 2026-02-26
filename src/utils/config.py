"""Configuration management for HR Chatbot."""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # OpenAI Configuration
    openai_api_key: str
    embedding_model: str = "text-embedding-3-small"
    llm_model: str = "gpt-4o-mini"
    temperature: float = 0.0
    
    # Document Processing
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Vector Store
    vector_store_type: str = "faiss"
    vector_store_path: str = "data/vector_store"
    retrieval_k: int = 6
    
    # Database
    database_url: str = "sqlite:///data/hr_chatbot.db"
    
    # API Configuration
    flask_host: str = "0.0.0.0"
    flask_port: int = 5000
    flask_debug: bool = False
    
    # Streamlit
    streamlit_server_port: int = 8501
    streamlit_server_address: str = "localhost"
    
    # Logging
    log_level: str = "INFO"
    log_file: str = "logs/app.log"
    
    # Document Sources
    iima_hr_policy_url: str = "https://www.iima.ac.in/sites/default/files/2022-12/HR%20Policy%20Manual%202023.pdf"
    public_counsel_handbook_url: str = "https://publiccounsel.org/wp-content/uploads/2021/12/Employee-Handbook-for-Nonprofits-and-Small-Businesses.pdf"
    
    # Security
    enable_pii_hashing: bool = True
    max_query_length: int = 1000
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


# Get project root directory
def get_project_root() -> Path:
    """Return the project root directory."""
    return Path(__file__).parent.parent.parent


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings instance."""
    global _settings
    if _settings is None:
        # Load .env from project root
        env_path = get_project_root() / ".env"
        if env_path.exists():
            _settings = Settings(_env_file=str(env_path))
        else:
            _settings = Settings()
    return _settings


def get_data_path() -> Path:
    """Get path to data directory."""
    path = get_project_root() / "data"
    path.mkdir(exist_ok=True)
    return path


def get_raw_docs_path() -> Path:
    """Get path to raw documents directory."""
    path = get_data_path() / "raw_docs"
    path.mkdir(exist_ok=True)
    return path


def get_vector_store_path() -> Path:
    """Get path to vector store directory."""
    settings = get_settings()
    path = get_project_root() / settings.vector_store_path
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_logs_path() -> Path:
    """Get path to logs directory."""
    path = get_project_root() / "logs"
    path.mkdir(exist_ok=True)
    return path


def get_database_path() -> str:
    """Get database connection string."""
    settings = get_settings()
    if settings.database_url.startswith("sqlite:///"):
        # Convert relative path to absolute for SQLite
        db_file = settings.database_url.replace("sqlite:///", "")
        abs_path = get_project_root() / db_file
        abs_path.parent.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{abs_path}"
    return settings.database_url


# Default document sources
DEFAULT_DOCUMENT_SOURCES = [
    {
        "name": "IIMA_HR_Policy_Manual_2023.pdf",
        "url": None,  # Set from settings
        "type": "pdf",
        "description": "IIMA HR Policy Manual 2023"
    },
    {
        "name": "PublicCounsel_Employee_Handbook.pdf",
        "url": None,  # Set from settings
        "type": "pdf",
        "description": "Public Counsel Employee Handbook for Nonprofits"
    }
]


def get_default_sources():
    """Get default document sources with URLs from settings."""
    settings = get_settings()
    sources = DEFAULT_DOCUMENT_SOURCES.copy()
    sources[0]["url"] = settings.iima_hr_policy_url
    sources[1]["url"] = settings.public_counsel_handbook_url
    return sources
