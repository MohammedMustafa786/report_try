"""Database models for HR Chatbot."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """User model."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(200))
    email_hash = Column(String(64))  # Hashed for privacy
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    queries = relationship("Query", back_populates="user")
    feedbacks = relationship("Feedback", back_populates="user")
    
    def __repr__(self):
        return f"<User(user_id='{self.user_id}', name='{self.name}')>"


class Query(Base):
    """Query model."""
    __tablename__ = 'queries'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    conversation_id = Column(String(100), index=True)
    text = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    user = relationship("User", back_populates="queries")
    response = relationship("Response", back_populates="query", uselist=False)
    
    def __repr__(self):
        return f"<Query(id={self.id}, text='{self.text[:50]}...')>"


class Response(Base):
    """Response model."""
    __tablename__ = 'responses'
    
    id = Column(Integer, primary_key=True)
    query_id = Column(Integer, ForeignKey('queries.id'), nullable=False, unique=True)
    text = Column(Text, nullable=False)
    sources = Column(Text)  # JSON string of source documents
    latency_ms = Column(Float)  # Response time in milliseconds
    timestamp = Column(DateTime, default=datetime.utcnow)
    accuracy_score = Column(Float)  # Optional: human-rated accuracy
    
    # Relationships
    query = relationship("Query", back_populates="response")
    feedbacks = relationship("Feedback", back_populates="response")
    
    def __repr__(self):
        return f"<Response(id={self.id}, query_id={self.query_id})>"


class Feedback(Base):
    """Feedback model."""
    __tablename__ = 'feedbacks'
    
    id = Column(Integer, primary_key=True)
    response_id = Column(Integer, ForeignKey('responses.id'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    rating = Column(Integer)  # 1 (thumbs down) or 5 (thumbs up), or 1-5 scale
    comments = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    response = relationship("Response", back_populates="feedbacks")
    user = relationship("User", back_populates="feedbacks")
    
    def __repr__(self):
        return f"<Feedback(id={self.id}, response_id={self.response_id}, rating={self.rating})>"


class DocumentMetadata(Base):
    """Track ingested documents."""
    __tablename__ = 'document_metadata'
    
    id = Column(Integer, primary_key=True)
    filename = Column(String(500), nullable=False)
    file_type = Column(String(50))
    file_size = Column(Integer)
    chunk_count = Column(Integer)
    ingestion_date = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<DocumentMetadata(filename='{self.filename}', chunk_count={self.chunk_count})>"
