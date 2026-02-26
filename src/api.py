"""Flask REST API for HR Chatbot."""
from flask import Flask, request, jsonify
from flask_cors import CORS
import time
from typing import Dict, Any

from src.core.retriever_chain import build_conversational_retrieval_chain, query_chain
from src.core.memory import ConversationManager
from src.core.logger import ChatLogger
from src.utils.helpers import validate_query, generate_conversation_id
from src.utils.config import get_settings

app = Flask(__name__)
CORS(app)




# @app.route('/', methods=['GET'])
# def home():
#     """Root route for browser access."""
#     return '✅ HR Chatbot API is running. Use POST /ask to query.', 200




# Global conversation manager
conversation_manager = ConversationManager()

# Global chain (lazy loaded)
_chain = None


def get_chain():
    """Get or create chatbot chain."""
    global _chain
    if _chain is None:
        _chain = build_conversational_retrieval_chain()
    return _chain


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'hr-chatbot-api',
        'version': '1.0.0'
    }), 200


@app.route('/ask', methods=['POST'])
def ask_question():
    """
    Main endpoint to ask HR policy questions.
    
    Request body:
    {
        "user_id": "user123",
        "message": "What is the maternity leave policy?",
        "conversation_id": "optional-conv-id"
    }
    
    Response:
    {
        "response": "According to...",
        "sources": [...],
        "conversation_id": "conv-id",
        "latency_ms": 1234.56
    }
    """
    try:
        data = request.get_json()
        
        # Validate request
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        user_id = data.get('user_id')
        message = data.get('message')
        conversation_id = data.get('conversation_id')
        
        if not user_id:
            return jsonify({'error': 'user_id is required'}), 400
        
        if not message:
            return jsonify({'error': 'message is required'}), 400
        
        # Validate message
        is_valid, error_msg = validate_query(message)
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Get or create conversation
        if not conversation_id:
            conversation_id = generate_conversation_id()
        
        memory = conversation_manager.get_or_create(conversation_id)
        
        # Build chain with conversation memory
        chain = build_conversational_retrieval_chain(memory=memory)
        
        # Query the chain
        start_time = time.time()
        result = query_chain(chain, message)
        latency_ms = (time.time() - start_time) * 1000
        
        # Log interaction
        try:
            logger = ChatLogger()
            logger.log_interaction(
                user_id=user_id,
                query_text=message,
                response_text=result['answer'],
                sources=result['sources'],
                conversation_id=conversation_id,
                latency_ms=latency_ms
            )
            logger.close()
        except Exception as e:
            print(f"Error logging interaction: {e}")
        
        # Format response
        return jsonify({
            'response': result['answer'],
            'sources': result['sources'],
            'conversation_id': conversation_id,
            'latency_ms': round(latency_ms, 2)
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500


@app.route('/conversations/<conversation_id>', methods=['GET'])
def get_conversation(conversation_id: str):
    """Get conversation history."""
    try:
        logger = ChatLogger()
        history = logger.get_conversation_history(conversation_id, limit=50)
        logger.close()
        
        return jsonify({
            'conversation_id': conversation_id,
            'history': history
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Error retrieving conversation: {str(e)}'
        }), 500


@app.route('/conversations/<conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    try:
        conversation_manager.delete(conversation_id)
        return jsonify({
            'message': f'Conversation {conversation_id} deleted'
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Error deleting conversation: {str(e)}'
        }), 500


@app.route('/feedback', methods=['POST'])
def submit_feedback():
    """
    Submit feedback for a response.
    
    Request body:
    {
        "response_id": 123,
        "user_id": "user123",
        "rating": 5,
        "comments": "Very helpful!"
    }
    """
    try:
        data = request.get_json()
        
        response_id = data.get('response_id')
        user_id = data.get('user_id')
        rating = data.get('rating')
        comments = data.get('comments', '')
        
        if not all([response_id, user_id, rating]):
            return jsonify({
                'error': 'response_id, user_id, and rating are required'
            }), 400
        
        logger = ChatLogger()
        feedback = logger.log_feedback(response_id, user_id, rating, comments)
        logger.close()
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'feedback_id': feedback.id
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Error submitting feedback: {str(e)}'
        }), 500


@app.route('/stats', methods=['GET'])
def get_stats():
    """Get system statistics."""
    try:
        logger = ChatLogger()
        recent_queries = logger.get_recent_queries(limit=10)
        logger.close()
        
        return jsonify({
            'active_conversations': conversation_manager.get_active_count(),
            'recent_queries': recent_queries
        }), 200
    
    except Exception as e:
        return jsonify({
            'error': f'Error retrieving stats: {str(e)}'
        }), 500


if __name__ == '__main__':
    settings = get_settings()
    app.run(
        host=settings.flask_host,
        port=settings.flask_port,
        debug=settings.flask_debug
    )
