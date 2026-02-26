"""Query and response logging to database."""
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from src.db.models import User, Query, Response, Feedback
from src.db.init_db import get_session
from src.utils.helpers import hash_email, sanitize_pii
from src.utils.config import get_settings


class ChatLogger:
    """Logger for chat queries and responses."""
    
    def __init__(self, session: Session = None):
        self.session = session or get_session()
        self.settings = get_settings()
    
    def get_or_create_user(self, user_id: str, name: str = None, email: str = None) -> User:
        """Get existing user or create new one."""
        user = self.session.query(User).filter_by(user_id=user_id).first()
        
        if not user:
            email_hash = hash_email(email) if email and self.settings.enable_pii_hashing else None
            user = User(
                user_id=user_id,
                name=name,
                email_hash=email_hash
            )
            self.session.add(user)
            self.session.commit()
        else:
            # Update last active
            user.last_active = datetime.utcnow()
            self.session.commit()
        
        return user
    
    def log_query(
        self,
        user_id: str,
        query_text: str,
        conversation_id: str = None
    ) -> Query:
        """Log user query."""
        user = self.get_or_create_user(user_id)
        
        # Sanitize PII if enabled
        if self.settings.enable_pii_hashing:
            query_text = sanitize_pii(query_text)
        
        query = Query(
            user_id=user.id,
            conversation_id=conversation_id or "default",
            text=query_text,
            timestamp=datetime.utcnow()
        )
        
        self.session.add(query)
        self.session.commit()
        
        return query
    
    def log_response(
        self,
        query_id: int,
        response_text: str,
        sources: list = None,
        latency_ms: float = None
    ) -> Response:
        """Log chatbot response."""
        # Sanitize PII in response
        if self.settings.enable_pii_hashing:
            response_text = sanitize_pii(response_text)
        
        # Serialize sources to JSON
        sources_json = json.dumps(sources) if sources else None
        
        response = Response(
            query_id=query_id,
            text=response_text,
            sources=sources_json,
            latency_ms=latency_ms,
            timestamp=datetime.utcnow()
        )
        
        self.session.add(response)
        self.session.commit()
        
        return response
    
    def log_interaction(
        self,
        user_id: str,
        query_text: str,
        response_text: str,
        sources: list = None,
        conversation_id: str = None,
        latency_ms: float = None
    ) -> tuple[Query, Response]:
        """Log complete interaction (query + response)."""
        query = self.log_query(user_id, query_text, conversation_id)
        response = self.log_response(query.id, response_text, sources, latency_ms)
        
        return query, response
    
    def log_feedback(
        self,
        response_id: int,
        user_id: str,
        rating: int,
        comments: str = None
    ) -> Feedback:
        """Log user feedback on response."""
        user = self.get_or_create_user(user_id)
        
        feedback = Feedback(
            response_id=response_id,
            user_id=user.id,
            rating=rating,
            comments=comments,
            timestamp=datetime.utcnow()
        )
        
        self.session.add(feedback)
        self.session.commit()
        
        return feedback
    
    def get_conversation_history(
        self,
        conversation_id: str,
        limit: int = 50
    ) -> list[Dict[str, Any]]:
        """Get conversation history."""
        queries = (
            self.session.query(Query)
            .filter_by(conversation_id=conversation_id)
            .order_by(Query.timestamp.desc())
            .limit(limit)
            .all()
        )
        
        history = []
        for query in reversed(queries):
            item = {
                'query_id': query.id,
                'query_text': query.text,
                'timestamp': query.timestamp.isoformat(),
            }
            
            if query.response:
                item['response_text'] = query.response.text
                item['sources'] = json.loads(query.response.sources) if query.response.sources else []
                item['latency_ms'] = query.response.latency_ms
            
            history.append(item)
        
        return history
    
    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get statistics for a user."""
        user = self.session.query(User).filter_by(user_id=user_id).first()
        
        if not user:
            return {}
        
        query_count = self.session.query(Query).filter_by(user_id=user.id).count()
        feedback_count = self.session.query(Feedback).filter_by(user_id=user.id).count()
        
        return {
            'user_id': user_id,
            'name': user.name,
            'query_count': query_count,
            'feedback_count': feedback_count,
            'created_at': user.created_at.isoformat(),
            'last_active': user.last_active.isoformat()
        }
    
    def get_recent_queries(self, limit: int = 100) -> list[Dict[str, Any]]:
        """Get recent queries across all users."""
        queries = (
            self.session.query(Query)
            .order_by(Query.timestamp.desc())
            .limit(limit)
            .all()
        )
        
        result = []
        for query in queries:
            result.append({
                'id': query.id,
                'user_id': query.user.user_id,
                'conversation_id': query.conversation_id,
                'text': query.text,
                'timestamp': query.timestamp.isoformat(),
                'has_response': query.response is not None
            })
        
        return result
    
    def close(self):
        """Close database session."""
        self.session.close()


def log_interaction_simple(
    user_id: str,
    query: str,
    response: str,
    sources: list = None,
    conversation_id: str = None,
    latency_ms: float = None
):
    """Simple function to log an interaction."""
    logger = ChatLogger()
    try:
        logger.log_interaction(
            user_id=user_id,
            query_text=query,
            response_text=response,
            sources=sources,
            conversation_id=conversation_id,
            latency_ms=latency_ms
        )
    finally:
        logger.close()
