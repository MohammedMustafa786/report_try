# """Streamlit UI for HR Policy Chatbot."""
# import streamlit as st
# import time
# from datetime import datetime
# from pathlib import Path

# from src.core.retriever_chain import build_conversational_retrieval_chain, query_chain
# from src.core.memory import create_memory, ConversationManager
# from src.core.logger import ChatLogger
# from src.core.ingestion import ingest_and_index, list_ingested_documents
# from src.core.embeddings_store import vector_store_exists, reindex_documents
# from src.core.prompts import WELCOME_MESSAGE, is_greeting, get_greeting_response, get_safety_notice
# from src.utils.helpers import validate_query, format_sources, generate_conversation_id, is_supported_file
# from src.utils.config import get_settings, get_raw_docs_path


# # Page config
# st.set_page_config(
#     page_title="HR Policy Assistant",
#     page_icon="👔",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# # Custom CSS
# st.markdown("""
# <style>
#     .main-header {
#         font-size: 2.5rem;
#         font-weight: bold;
#         color: #1f77b4;
#         margin-bottom: 1rem;
#     }
#     .chat-message {
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin-bottom: 1rem;
#     }
#     .user-message {
#         background-color: #e3f2fd;
#     }
#     .bot-message {
#         background-color: #f5f5f5;
#     }
#     .source-badge {
#         display: inline-block;
#         padding: 0.2rem 0.5rem;
#         background-color: #1f77b4;
#         color: white;
#         border-radius: 0.25rem;
#         font-size: 0.8rem;
#         margin: 0.2rem;
#     }
# </style>
# """, unsafe_allow_html=True)


# # Initialize session state
# def init_session_state():
#     """Initialize Streamlit session state."""
#     if 'conversation_id' not in st.session_state:
#         st.session_state.conversation_id = generate_conversation_id()
    
#     if 'messages' not in st.session_state:
#         st.session_state.messages = []
    
#     if 'chain' not in st.session_state:
#         st.session_state.chain = None
    
#     if 'user_id' not in st.session_state:
#         st.session_state.user_id = f"user_{generate_conversation_id()[:8]}"
    
#     if 'conversation_manager' not in st.session_state:
#         st.session_state.conversation_manager = ConversationManager()


# def load_chatbot():
#     """Load or reload the chatbot chain."""
#     if not vector_store_exists():
#         st.error("⚠️ Knowledge base not found. Please run document ingestion first.")
#         st.info("Run: `python -m src.core.ingestion` to ingest documents.")
#         return False
    
#     if st.session_state.chain is None:
#         with st.spinner("Loading HR Policy Assistant..."):
#             memory = st.session_state.conversation_manager.get_or_create(
#                 st.session_state.conversation_id
#             )
#             st.session_state.chain = build_conversational_retrieval_chain(memory=memory)
    
#     return st.session_state.chain is not None


# def display_message(role: str, content: str, sources: list = None):
#     """Display a chat message."""
#     with st.chat_message(role):
#         st.markdown(content)
        
#         if sources and role == "assistant":
#             with st.expander("📚 View Sources", expanded=False):
#                 for i, source in enumerate(sources, 1):
#                     st.markdown(f"""
#                     **{i}. {source.get('title', 'Unknown')}** 
#                     - Page: {source.get('page', 'N/A')}
#                     - Relevance: {source.get('score', 0):.0%}
                    
#                     *Excerpt:* {source.get('content', '')[:150]}...
#                     """)


# def chat_interface():
#     """Main chat interface."""
#     st.markdown('<div class="main-header">👔 HR Policy Assistant</div>', unsafe_allow_html=True)
    
#     # Check if chatbot is loaded
#     if not load_chatbot():
#         return
    
#     # Display chat history
#     for message in st.session_state.messages:
#         display_message(
#             message["role"],
#             message["content"],
#             message.get("sources")
#         )
    
#     # Chat input
#     if prompt := st.chat_input("Ask me about HR policies..."):
#         # Validate query
#         is_valid, error_msg = validate_query(prompt)
#         if not is_valid:
#             st.error(error_msg)
#             return
        
#         # Display user message
#         st.session_state.messages.append({"role": "user", "content": prompt})
#         display_message("user", prompt)
        
#         # Check for greetings
#         if is_greeting(prompt):
#             response = get_greeting_response(prompt)
#             st.session_state.messages.append({"role": "assistant", "content": response})
#             display_message("assistant", response)
#             return
        
#         # Get safety notice if applicable
#         safety_notice = get_safety_notice(prompt)
        
#         # Query the chain
#         with st.chat_message("assistant"):
#             with st.spinner("Thinking..."):
#                 start_time = time.time()
#                 result = query_chain(st.session_state.chain, prompt)
#                 latency_ms = (time.time() - start_time) * 1000
                
#                 answer = result['answer']
#                 sources = result['sources']
                
#                 # Add safety notice if needed
#                 if safety_notice:
#                     answer = safety_notice + answer
                
#                 # Display response
#                 st.markdown(answer)
                
#                 # Display sources
#                 if sources:
#                     with st.expander("📚 View Sources", expanded=False):
#                         for i, source in enumerate(sources, 1):
#                             st.markdown(f"""
#                             **{i}. {source.get('title', 'Unknown')}**
#                             - Page: {source.get('page', 'N/A')}
                            
#                             *Excerpt:* {source.get('content', '')[:150]}...
#                             """)
                
#                 # Log interaction
#                 try:
#                     logger = ChatLogger()
#                     logger.log_interaction(
#                         user_id=st.session_state.user_id,
#                         query_text=prompt,
#                         response_text=answer,
#                         sources=sources,
#                         conversation_id=st.session_state.conversation_id,
#                         latency_ms=latency_ms
#                     )
#                     logger.close()
#                 except Exception as e:
#                     print(f"Error logging interaction: {e}")
        
#         # Add to message history
#         st.session_state.messages.append({
#             "role": "assistant",
#             "content": answer,
#             "sources": sources
#         })


# def admin_panel():
#     """Admin panel sidebar."""
#     st.sidebar.title("⚙️ Admin Panel")
    
#     # Document management
#     with st.sidebar.expander("📄 Document Management", expanded=False):
#         docs_info = list_ingested_documents()
#         st.write(f"**Total documents:** {docs_info['count']}")
        
#         if docs_info['documents']:
#             for doc in docs_info['documents']:
#                 st.text(f"• {doc['name']} ({doc['size'] // 1024} KB)")
        
#         # Upload new document
#         st.markdown("---")
#         st.subheader("Upload New Document")
#         uploaded_file = st.file_uploader(
#             "Choose a file",
#             type=['pdf', 'docx', 'txt'],
#             help="Upload PDF, DOCX, or TXT files"
#         )
        
#         if uploaded_file:
#             docs_path = get_raw_docs_path()
#             file_path = docs_path / uploaded_file.name
            
#             with open(file_path, "wb") as f:
#                 f.write(uploaded_file.getbuffer())
            
#             st.success(f"✓ Uploaded {uploaded_file.name}")
#             st.info("Click 'Reindex Knowledge Base' to include this document")
    
#     # Reindex button
#     if st.sidebar.button("🔄 Reindex Knowledge Base"):
#         with st.spinner("Reindexing... This may take a few minutes"):
#             chunks = ingest_and_index()
#             if chunks:
#                 if reindex_documents(chunks):
#                     st.success("✓ Knowledge base reindexed successfully!")
#                     st.session_state.chain = None  # Force reload
#                     st.rerun()
#                 else:
#                     st.error("✗ Failed to reindex")
#             else:
#                 st.error("✗ No documents found to index")
    
#     # Conversation management
#     with st.sidebar.expander("💬 Conversation", expanded=False):
#         st.write(f"**ID:** `{st.session_state.conversation_id[:8]}...`")
#         st.write(f"**Messages:** {len(st.session_state.messages)}")
        
#         if st.button("Clear Conversation"):
#             st.session_state.messages = []
#             st.session_state.conversation_id = generate_conversation_id()
#             st.session_state.chain = None
#             st.rerun()
    
#     # Statistics
#     with st.sidebar.expander("📊 Statistics", expanded=False):
#         try:
#             logger = ChatLogger()
#             stats = logger.get_user_stats(st.session_state.user_id)
#             logger.close()
            
#             if stats:
#                 st.metric("Total Queries", stats.get('query_count', 0))
#                 st.metric("Feedback Given", stats.get('feedback_count', 0))
#         except Exception as e:
#             st.error(f"Error loading stats: {e}")
    
#     # Settings
#     with st.sidebar.expander("⚙️ Settings", expanded=False):
#         settings = get_settings()
#         st.write(f"**LLM Model:** {settings.llm_model}")
#         st.write(f"**Embedding Model:** {settings.embedding_model}")
#         st.write(f"**Retrieval K:** {settings.retrieval_k}")
#         st.write(f"**Vector Store:** {settings.vector_store_type.upper()}")


# def main():
#     """Main application."""
#     init_session_state()
    
#     # Admin panel
#     admin_panel()
    
#     # Main chat interface
#     chat_interface()
    
#     # Footer
#     st.sidebar.markdown("---")
#     st.sidebar.markdown("""
#     <div style='text-align: center; color: #666; font-size: 0.8rem;'>
#         <p>HR Policy Assistant v1.0</p>
#         <p>Powered by LangChain & GPT</p>
#     </div>
#     """, unsafe_allow_html=True)


# if __name__ == "__main__":
#     main()






# """Enhanced Streamlit UI for HR Policy Chatbot."""
# import streamlit as st
# import time
# from datetime import datetime
# from pathlib import Path

# from src.core.retriever_chain import build_conversational_retrieval_chain, query_chain
# from src.core.memory import create_memory, ConversationManager
# from src.core.logger import ChatLogger
# from src.core.ingestion import ingest_and_index, list_ingested_documents
# from src.core.embeddings_store import vector_store_exists, reindex_documents
# from src.core.prompts import WELCOME_MESSAGE, is_greeting, get_greeting_response, get_safety_notice
# from src.utils.helpers import validate_query, format_sources, generate_conversation_id, is_supported_file
# from src.utils.config import get_settings, get_raw_docs_path


# # Page config
# st.set_page_config(
#     page_title="HR Policy Assistant",
#     page_icon="👔",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# # Enhanced Custom CSS with responsive design
# st.markdown("""
# <style>
#     /* Fixed Header with Gradient */
#     .fixed-header {
#         position: sticky;
#         top: 0;
#         z-index: 999;
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         padding: 1.5rem 2rem;
#         margin: -1rem -1rem 2rem -1rem;
#         box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
#     }
    
#     .header-title {
#         font-size: 2rem;
#         font-weight: bold;
#         color: white;
#         margin: 0;
#         text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
#     }
    
#     .header-subtitle {
#         font-size: 0.9rem;
#         color: rgba(255, 255, 255, 0.9);
#         margin-top: 0.3rem;
#     }
    
#     /* Chat Messages */
#     .chat-message {
#         padding: 1rem 1.2rem;
#         border-radius: 0.8rem;
#         margin-bottom: 1rem;
#         animation: fadeIn 0.3s ease-in;
#     }
    
#     @keyframes fadeIn {
#         from { opacity: 0; transform: translateY(10px); }
#         to { opacity: 1; transform: translateY(0); }
#     }
    
#     .user-message {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         color: white;
#         margin-left: 2rem;
#     }
    
#     .bot-message {
#         background-color: #f8f9fa;
#         border-left: 4px solid #667eea;
#         margin-right: 2rem;
#     }
    
#     .message-timestamp {
#         font-size: 0.75rem;
#         color: rgba(0, 0, 0, 0.5);
#         margin-top: 0.5rem;
#         font-style: italic;
#     }
    
#     .user-message .message-timestamp {
#         color: rgba(255, 255, 255, 0.8);
#     }
    
#     /* Source Badge */
#     .source-badge {
#         display: inline-block;
#         padding: 0.3rem 0.7rem;
#         background-color: #667eea;
#         color: white;
#         border-radius: 0.3rem;
#         font-size: 0.85rem;
#         margin: 0.2rem;
#         transition: transform 0.2s;
#     }
    
#     .source-badge:hover {
#         transform: scale(1.05);
#     }
    
#     /* Buttons */
#     .stButton button {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         color: white;
#         border: none;
#         border-radius: 0.5rem;
#         padding: 0.5rem 1.5rem;
#         font-weight: 600;
#         transition: all 0.3s;
#     }
    
#     .stButton button:hover {
#         transform: translateY(-2px);
#         box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
#     }
    
#     /* Mode buttons styling */
#     .mode-btn-container {
#         display: flex;
#         gap: 0.3rem;
#         margin-bottom: 1rem;
#     }
    
#     .sidebar .element-container button {
#         white-space: nowrap;
#         padding: 0.4rem 0.6rem !important;
#         font-size: 0.85rem !important;
#     }
    
#     /* Sidebar Enhancements */
#     .sidebar-section {
#         background-color: #f8f9fa;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         margin-bottom: 1rem;
#         border-left: 3px solid #667eea;
#     }
    
#     /* Info Icon Tooltip */
#     .info-icon {
#         display: inline-block;
#         width: 16px;
#         height: 16px;
#         background-color: #667eea;
#         color: white;
#         border-radius: 50%;
#         text-align: center;
#         font-size: 12px;
#         line-height: 16px;
#         cursor: help;
#         margin-left: 5px;
#     }
    
#     /* Sidebar Footer */
#     .sidebar-footer {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         color: white;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         font-size: 0.8rem;
#         margin-top: 1rem;
#     }
    
#     .sidebar-footer a {
#         color: white;
#         text-decoration: none;
#         border-bottom: 1px dotted white;
#         font-size: 0.75rem;
#     }
    
#     .sidebar-footer a:hover {
#         border-bottom: 1px solid white;
#     }
    
#     /* Mode Toggle */
#     .mode-toggle {
#         display: flex;
#         gap: 0.5rem;
#         margin-bottom: 1rem;
#     }
    
#     .mode-button {
#         flex: 1;
#         padding: 0.5rem;
#         border: 2px solid #667eea;
#         border-radius: 0.5rem;
#         text-align: center;
#         cursor: pointer;
#         transition: all 0.3s;
#         background-color: white;
#     }
    
#     .mode-button.active {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         color: white;
#     }
    
#     /* Responsive Design */
#     @media (max-width: 768px) {
#         .fixed-header {
#             padding: 1rem;
#         }
        
#         .header-title {
#             font-size: 1.5rem;
#         }
        
#         .chat-message {
#             padding: 0.8rem;
#             margin-left: 0 !important;
#             margin-right: 0 !important;
#         }
        
#         .footer {
#             font-size: 0.75rem;
#             padding: 0.7rem;
#         }
#     }
    
#     /* High Contrast for Accessibility */
#     .high-contrast {
#         font-size: 1.1rem;
#         line-height: 1.6;
#     }
    
#     /* Statistics Cards */
#     .stat-card {
#         background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
#         color: white;
#         padding: 1rem;
#         border-radius: 0.5rem;
#         text-align: center;
#         margin-bottom: 0.5rem;
#     }
    
#     .stat-value {
#         font-size: 2rem;
#         font-weight: bold;
#     }
    
#     .stat-label {
#         font-size: 0.85rem;
#         opacity: 0.9;
#     }
# </style>
# """, unsafe_allow_html=True)


# # Initialize session state
# def init_session_state():
#     """Initialize Streamlit session state."""
#     if 'conversation_id' not in st.session_state:
#         st.session_state.conversation_id = generate_conversation_id()
    
#     if 'messages' not in st.session_state:
#         st.session_state.messages = []
    
#     if 'chain' not in st.session_state:
#         st.session_state.chain = None
    
#     if 'user_id' not in st.session_state:
#         st.session_state.user_id = f"user_{generate_conversation_id()[:8]}"
    
#     if 'conversation_manager' not in st.session_state:
#         st.session_state.conversation_manager = ConversationManager()
    
#     if 'current_mode' not in st.session_state:
#         st.session_state.current_mode = 'chat'  # chat, admin, stats


# def load_chatbot():
#     """Load or reload the chatbot chain."""
#     if not vector_store_exists():
#         st.error("⚠️ Knowledge base not found. Please run document ingestion first.")
#         st.info("Run: `python -m src.core.ingestion` to ingest documents.")
#         return False
    
#     if st.session_state.chain is None:
#         with st.spinner("Loading HR Policy Assistant..."):
#             memory = st.session_state.conversation_manager.get_or_create(
#                 st.session_state.conversation_id
#             )
#             st.session_state.chain = build_conversational_retrieval_chain(memory=memory)
    
#     return st.session_state.chain is not None


# def display_message(role: str, content: str, sources: list = None, timestamp: str = None):
#     """Display a chat message with timestamp."""
#     message_class = "user-message" if role == "user" else "bot-message"
    
#     with st.chat_message(role):
#         st.markdown(f'<div class="chat-message {message_class}">', unsafe_allow_html=True)
#         st.markdown(content)
        
#         if timestamp:
#             st.markdown(f'<div class="message-timestamp">🕒 {timestamp}</div>', unsafe_allow_html=True)
        
#         st.markdown('</div>', unsafe_allow_html=True)
        
#         if sources and role == "assistant":
#             with st.expander("📚 View Sources", expanded=False):
#                 for i, source in enumerate(sources, 1):
#                     st.markdown(f"""
#                     **{i}. {source.get('title', 'Unknown')}** 
#                     - Page: {source.get('page', 'N/A')}
#                     - Relevance: {source.get('score', 0):.0%}
                    
#                     *Excerpt:* {source.get('content', '')[:150]}...
#                     """)


# def render_header():
#     """Render fixed header with gradient."""
#     st.markdown("""
#     <div class="fixed-header">
#         <div class="header-title">👔 HR Policy Assistant</div>
#         <div class="header-subtitle">Your intelligent guide to company policies and procedures</div>
#     </div>
#     """, unsafe_allow_html=True)


# def chat_interface():
#     """Main chat interface."""
#     # Check if chatbot is loaded
#     if not load_chatbot():
#         return
    
#     # New Chat button at the top
#     col1, col2, col3 = st.columns([6, 2, 2])
#     with col2:
#         if st.button("🔄 New Chat", help="Start a fresh conversation"):
#             st.session_state.messages = []
#             st.session_state.conversation_id = generate_conversation_id()
#             st.session_state.chain = None
#             st.rerun()
    
#     with col3:
#         if st.button("📊 View Stats", help="View conversation statistics"):
#             st.session_state.current_mode = 'stats'
#             st.rerun()
    
#     st.markdown("---")
    
#     # Display chat history with timestamps
#     for message in st.session_state.messages:
#         display_message(
#             message["role"],
#             message["content"],
#             message.get("sources"),
#             message.get("timestamp")
#         )
    
#     # Chat input
#     if prompt := st.chat_input("Ask me about HR policies..."):
#         # Validate query
#         is_valid, error_msg = validate_query(prompt)
#         if not is_valid:
#             st.error(error_msg)
#             return
        
#         # Get current timestamp
#         timestamp = datetime.now().strftime("%I:%M %p")
        
#         # Display user message
#         st.session_state.messages.append({
#             "role": "user",
#             "content": prompt,
#             "timestamp": timestamp
#         })
#         display_message("user", prompt, timestamp=timestamp)
        
#         # Check for greetings
#         if is_greeting(prompt):
#             response = get_greeting_response(prompt)
#             response_timestamp = datetime.now().strftime("%I:%M %p")
#             st.session_state.messages.append({
#                 "role": "assistant",
#                 "content": response,
#                 "timestamp": response_timestamp
#             })
#             display_message("assistant", response, timestamp=response_timestamp)
#             return
        
#         # Get safety notice if applicable
#         safety_notice = get_safety_notice(prompt)
        
#         # Query the chain
#         with st.chat_message("assistant"):
#             with st.spinner("Thinking..."):
#                 start_time = time.time()
#                 result = query_chain(st.session_state.chain, prompt)
#                 latency_ms = (time.time() - start_time) * 1000
                
#                 answer = result['answer']
#                 sources = result['sources']
#                 response_timestamp = datetime.now().strftime("%I:%M %p")
                
#                 # Add safety notice if needed
#                 if safety_notice:
#                     answer = safety_notice + answer
                
#                 # Display response
#                 st.markdown(f'<div class="chat-message bot-message">', unsafe_allow_html=True)
#                 st.markdown(answer)
#                 st.markdown(f'<div class="message-timestamp">🕒 {response_timestamp}</div>', unsafe_allow_html=True)
#                 st.markdown('</div>', unsafe_allow_html=True)
                
#                 # Display sources
#                 if sources:
#                     with st.expander("📚 View Sources", expanded=False):
#                         for i, source in enumerate(sources, 1):
#                             st.markdown(f"""
#                             **{i}. {source.get('title', 'Unknown')}**
#                             - Page: {source.get('page', 'N/A')}
                            
#                             *Excerpt:* {source.get('content', '')[:150]}...
#                             """)
                
#                 # Log interaction
#                 try:
#                     logger = ChatLogger()
#                     logger.log_interaction(
#                         user_id=st.session_state.user_id,
#                         query_text=prompt,
#                         response_text=answer,
#                         sources=sources,
#                         conversation_id=st.session_state.conversation_id,
#                         latency_ms=latency_ms
#                     )
#                     logger.close()
#                 except Exception as e:
#                     print(f"Error logging interaction: {e}")
        
#         # Add to message history
#         st.session_state.messages.append({
#             "role": "assistant",
#             "content": answer,
#             "sources": sources,
#             "timestamp": response_timestamp
#         })


# def info_tooltip(text: str):
#     """Create an info icon with tooltip."""
#     return f' <span class="info-icon" title="{text}">ℹ</span>'


# def admin_panel():
#     """Admin panel view."""
#     st.title("⚙️ Admin Panel")
    
#     # Document management
#     st.subheader("📄 Document Management" + info_tooltip("Manage and upload policy documents"))
    
#     docs_info = list_ingested_documents()
    
#     col1, col2 = st.columns(2)
#     with col1:
#         st.markdown(f'<div class="stat-card"><div class="stat-value">{docs_info["count"]}</div><div class="stat-label">Total Documents</div></div>', unsafe_allow_html=True)
    
#     with col2:
#         total_size = sum(doc['size'] for doc in docs_info['documents']) // 1024 if docs_info['documents'] else 0
#         st.markdown(f'<div class="stat-card"><div class="stat-value">{total_size}</div><div class="stat-label">Total Size (KB)</div></div>', unsafe_allow_html=True)
    
#     if docs_info['documents']:
#         st.markdown("#### Current Documents")
#         for doc in docs_info['documents']:
#             st.text(f"📄 {doc['name']} ({doc['size'] // 1024} KB)")
    
#     # Upload new document
#     st.markdown("---")
#     st.markdown("#### Upload New Document" + info_tooltip("Upload PDF, DOCX, or TXT files to add to the knowledge base"))
    
#     uploaded_file = st.file_uploader(
#         "Choose a file",
#         type=['pdf', 'docx', 'txt'],
#         help="Upload PDF, DOCX, or TXT files"
#     )
    
#     if uploaded_file:
#         docs_path = get_raw_docs_path()
#         file_path = docs_path / uploaded_file.name
        
#         with open(file_path, "wb") as f:
#             f.write(uploaded_file.getbuffer())
        
#         st.success(f"✓ Uploaded {uploaded_file.name}")
#         st.info("Click 'Reindex Knowledge Base' to include this document")
    
#     # Reindex button
#     st.markdown("---")
#     st.markdown("#### Reindex Knowledge Base" + info_tooltip("Rebuild the vector database with all documents. This may take a few minutes."))
    
#     if st.button("🔄 Reindex Knowledge Base", use_container_width=True):
#         with st.spinner("Reindexing... This may take a few minutes"):
#             chunks = ingest_and_index()
#             if chunks:
#                 if reindex_documents(chunks):
#                     st.success("✓ Knowledge base reindexed successfully!")
#                     st.session_state.chain = None  # Force reload
#                     st.rerun()
#                 else:
#                     st.error("✗ Failed to reindex")
#             else:
#                 st.error("✗ No documents found to index")
    
#     # Settings
#     st.markdown("---")
#     st.subheader("⚙️ System Settings" + info_tooltip("Current configuration of the chatbot"))
    
#     settings = get_settings()
    
#     col1, col2 = st.columns(2)
#     with col1:
#         st.markdown("**LLM Model:**")
#         st.code(settings.llm_model)
#         st.markdown("**Retrieval K:**")
#         st.code(str(settings.retrieval_k))
    
#     with col2:
#         st.markdown("**Embedding Model:**")
#         st.code(settings.embedding_model)
#         st.markdown("**Vector Store:**")
#         st.code(settings.vector_store_type.upper())


# def stats_panel():
#     """Statistics panel view."""
#     st.title("📊 Statistics & Analytics")
    
#     # Conversation info
#     st.subheader("💬 Current Conversation")
    
#     col1, col2, col3 = st.columns(3)
#     with col1:
#         st.markdown(f'<div class="stat-card"><div class="stat-value">{len(st.session_state.messages)}</div><div class="stat-label">Messages</div></div>', unsafe_allow_html=True)
    
#     with col2:
#         conversation_id_short = st.session_state.conversation_id[:8]
#         st.markdown(f'<div class="stat-card"><div class="stat-value">{conversation_id_short}</div><div class="stat-label">Conversation ID</div></div>', unsafe_allow_html=True)
    
#     with col3:
#         user_queries = len([m for m in st.session_state.messages if m['role'] == 'user'])
#         st.markdown(f'<div class="stat-card"><div class="stat-value">{user_queries}</div><div class="stat-label">User Queries</div></div>', unsafe_allow_html=True)
    
#     # User statistics
#     st.markdown("---")
#     st.subheader("👤 User Statistics")
    
#     try:
#         logger = ChatLogger()
#         stats = logger.get_user_stats(st.session_state.user_id)
#         logger.close()
        
#         if stats:
#             col1, col2 = st.columns(2)
#             with col1:
#                 st.markdown(f'<div class="stat-card"><div class="stat-value">{stats.get("query_count", 0)}</div><div class="stat-label">Total Queries</div></div>', unsafe_allow_html=True)
            
#             with col2:
#                 st.markdown(f'<div class="stat-card"><div class="stat-value">{stats.get("feedback_count", 0)}</div><div class="stat-label">Feedback Given</div></div>', unsafe_allow_html=True)
#         else:
#             st.info("No statistics available yet. Start chatting to see your stats!")
    
#     except Exception as e:
#         st.error(f"Error loading stats: {e}")
    
#     # Clear conversation
#     st.markdown("---")
#     st.subheader("🗑️ Conversation Management")
    
#     if st.button("🔄 Clear Current Conversation", use_container_width=True):
#         st.session_state.messages = []
#         st.session_state.conversation_id = generate_conversation_id()
#         st.session_state.chain = None
#         st.success("Conversation cleared!")
#         st.rerun()


# def sidebar_navigation():
#     """Sidebar with mode toggle."""
#     st.sidebar.title("🧭 Navigation")
    
#     # Mode selection with horizontal layout
#     st.sidebar.markdown("### Select Mode")
    
#     col1, col2, col3 = st.sidebar.columns(3)
    
#     with col1:
#         if st.button("💬", key="chat_btn", use_container_width=True, help="Chat Mode", type="primary" if st.session_state.current_mode == 'chat' else "secondary"):
#             st.session_state.current_mode = 'chat'
#             st.rerun()
    
#     with col2:
#         if st.button("⚙️", key="admin_btn", use_container_width=True, help="Admin Mode", type="primary" if st.session_state.current_mode == 'admin' else "secondary"):
#             st.session_state.current_mode = 'admin'
#             st.rerun()
    
#     with col3:
#         if st.button("📊", key="stats_btn", use_container_width=True, help="Stats Mode", type="primary" if st.session_state.current_mode == 'stats' else "secondary"):
#             st.session_state.current_mode = 'stats'
#             st.rerun()
    
#     st.sidebar.markdown("---")
    
#     # Quick info
#     st.sidebar.markdown("### 📌 Quick Info")
#     st.sidebar.info(f"""
#     **User ID:** `{st.session_state.user_id[:12]}...`
    
#     **Current Mode:** {st.session_state.current_mode.title()}
    
#     **Status:** {'✅ Active' if st.session_state.chain else '⚠️ Loading'}
#     """)
    
#     # Help section
#     st.sidebar.markdown("---")
#     st.sidebar.markdown("### ❓ Help & Support")
    
#     with st.sidebar.expander("📖 User Guide"):
#         st.markdown("""
#         **Chat Mode:** Ask questions about HR policies
        
#         **Admin Mode:** Upload and manage documents
        
#         **Stats Mode:** View conversation analytics
        
#         **Tips:**
#         - Be specific in your questions
#         - Check sources for detailed info
#         - Use 'New Chat' to start fresh
#         """)
    
#     with st.sidebar.expander("🔧 Troubleshooting"):
#         st.markdown("""
#         **No response?**
#         - Check knowledge base status
#         - Try reindexing documents
        
#         **Slow performance?**
#         - Reduce retrieval K in settings
#         - Clear old conversations
        
#         **Document issues?**
#         - Ensure files are PDF/DOCX/TXT
#         - Check file size (<10MB recommended)
#         """)
    
#     # Footer in sidebar
#     st.sidebar.markdown("---")
#     st.sidebar.markdown("""
#     <div class="sidebar-footer">
#         <div style="text-align: center; margin-bottom: 0.5rem;">
#             <strong>HR Policy Assistant v1.0</strong>
#         </div>
#         <div style="text-align: center; margin-bottom: 0.5rem;">
#             Powered by LangChain & GPT
#         </div>
#         <div style="text-align: center; margin-bottom: 0.5rem;">
#             <a href="mailto:support@example.com">📧 Support</a> | 
#             <a href="https://docs.example.com" target="_blank">📚 Docs</a>
#         </div>
#         <div style="text-align: center; margin-bottom: 0.5rem;">
#             <a href="https://github.com/example/hr-chatbot" target="_blank">💻 GitHub</a> | 
#             <a href="/privacy">🔒 Privacy</a>
#         </div>
#         <div style="text-align: center; font-size: 0.7rem; opacity: 0.8; margin-top: 0.5rem;">
#             © 2025 Your Company Name
#         </div>
#     </div>
#     """, unsafe_allow_html=True)

# def render_footer():
#     """Footer removed - now in sidebar."""
#     pass


# def main():
#     """Main application."""
#     init_session_state()
    
#     # Render fixed header
#     render_header()
    
#     # Sidebar navigation
#     sidebar_navigation()
    
#     # Main content based on mode
#     if st.session_state.current_mode == 'chat':
#         chat_interface()
#     elif st.session_state.current_mode == 'admin':
#         admin_panel()
#     elif st.session_state.current_mode == 'stats':
#         stats_panel()


# if __name__ == "__main__":
#     main()






"""Enhanced Streamlit UI for HR Policy Chatbot."""
import streamlit as st
import time
from datetime import datetime
from pathlib import Path

from src.core.retriever_chain import build_conversational_retrieval_chain, query_chain
from src.core.memory import create_memory, ConversationManager
from src.core.logger import ChatLogger
from src.core.ingestion import ingest_and_index, list_ingested_documents
from src.core.embeddings_store import vector_store_exists, reindex_documents
from src.core.prompts import WELCOME_MESSAGE, is_greeting, get_greeting_response, get_safety_notice
from src.utils.helpers import validate_query, format_sources, generate_conversation_id, is_supported_file
from src.utils.config import get_settings, get_raw_docs_path


# Page config
st.set_page_config(
    page_title="HR Policy Assistant",
    page_icon="👔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS with responsive design
st.markdown("""
<style>
    /* Fixed Header with Gradient */
    .fixed-header {
        position: sticky;
        top: 0;
        z-index: 999;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem 2rem;
        margin: -1rem -1rem 2rem -1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .header-title {
        font-size: 2rem;
        font-weight: bold;
        color: white;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .header-subtitle {
        font-size: 0.9rem;
        color: rgba(255, 255, 255, 0.9);
        margin-top: 0.3rem;
    }
    
    /* Chat Messages */
    .chat-message {
        padding: 1rem 1.2rem;
        border-radius: 0.8rem;
        margin-bottom: 1rem;
        animation: fadeIn 0.3s ease-in;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        margin-left: 2rem;
    }
    
    .bot-message {
        background-color: #e8eaf6;
        border-left: 4px solid #667eea;
        margin-right: 2rem;
        border-radius: 1rem;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .message-timestamp {
        font-size: 0.75rem;
        color: rgba(0, 0, 0, 0.5);
        margin-top: 0.5rem;
        font-style: italic;
    }
    
    .user-message .message-timestamp {
        color: rgba(255, 255, 255, 0.8);
    }
    
    /* Source Badge */
    .source-badge {
        display: inline-block;
        padding: 0.3rem 0.7rem;
        background-color: #667eea;
        color: white;
        border-radius: 0.3rem;
        font-size: 0.85rem;
        margin: 0.2rem;
        transition: transform 0.2s;
    }
    
    .source-badge:hover {
        transform: scale(1.05);
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Mode buttons styling */
    .mode-btn-container {
        display: flex;
        gap: 0.3rem;
        margin-bottom: 1rem;
    }
    
    .sidebar .element-container button {
        white-space: nowrap;
        padding: 0.4rem 0.6rem !important;
        font-size: 0.85rem !important;
    }
    
    /* Sidebar Enhancements */
    .sidebar-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        border-left: 3px solid #667eea;
    }
    
    /* Info Icon Tooltip */
    .info-icon {
        display: inline-block;
        width: 16px;
        height: 16px;
        background-color: #667eea;
        color: white;
        border-radius: 50%;
        text-align: center;
        font-size: 12px;
        line-height: 16px;
        cursor: help;
        margin-left: 5px;
    }
    
    /* Sidebar Footer */
    .sidebar-footer {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-size: 0.8rem;
        margin-top: 1rem;
    }
    
    .sidebar-footer a {
        color: white;
        text-decoration: none;
        border-bottom: 1px dotted white;
        font-size: 0.75rem;
    }
    
    .sidebar-footer a:hover {
        border-bottom: 1px solid white;
    }
    
    /* Mode Toggle */
    .mode-toggle {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 1rem;
    }
    
    .mode-button {
        flex: 1;
        padding: 0.5rem;
        border: 2px solid #667eea;
        border-radius: 0.5rem;
        text-align: center;
        cursor: pointer;
        transition: all 0.3s;
        background-color: white;
    }
    
    .mode-button.active {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Responsive Design */
    @media (max-width: 768px) {
        .fixed-header {
            padding: 1rem;
        }
        
        .header-title {
            font-size: 1.5rem;
        }
        
        .chat-message {
            padding: 0.8rem;
            margin-left: 0 !important;
            margin-right: 0 !important;
        }
        
        .footer {
            font-size: 0.75rem;
            padding: 0.7rem;
        }
    }
    
    /* High Contrast for Accessibility */
    .high-contrast {
        font-size: 1.1rem;
        line-height: 1.6;
    }
    
    /* Statistics Cards */
    .stat-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: bold;
    }
    
    .stat-label {
        font-size: 0.85rem;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)


# Initialize session state
def init_session_state():
    """Initialize Streamlit session state."""
    if 'conversation_id' not in st.session_state:
        st.session_state.conversation_id = generate_conversation_id()
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'chain' not in st.session_state:
        st.session_state.chain = None
    
    if 'user_id' not in st.session_state:
        st.session_state.user_id = f"user_{generate_conversation_id()[:8]}"
    
    if 'conversation_manager' not in st.session_state:
        st.session_state.conversation_manager = ConversationManager()
    
    if 'current_mode' not in st.session_state:
        st.session_state.current_mode = 'chat'  # chat, admin, stats


def load_chatbot():
    """Load or reload the chatbot chain."""
    if not vector_store_exists():
        st.error("⚠️ Knowledge base not found. Please run document ingestion first.")
        st.info("Run: `python -m src.core.ingestion` to ingest documents.")
        return False
    
    if st.session_state.chain is None:
        with st.spinner("Loading HR Policy Assistant..."):
            memory = st.session_state.conversation_manager.get_or_create(
                st.session_state.conversation_id
            )
            st.session_state.chain = build_conversational_retrieval_chain(memory=memory)
    
    return st.session_state.chain is not None


def display_message(role: str, content: str, sources: list = None, timestamp: str = None):
    """Display a chat message with timestamp."""
    message_class = "user-message" if role == "user" else "bot-message"
    
    with st.chat_message(role):
        st.markdown(f'<div class="chat-message {message_class}">', unsafe_allow_html=True)
        st.markdown(content)
        
        if timestamp:
            st.markdown(f'<div class="message-timestamp">🕒 {timestamp}</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        if sources and role == "assistant":
            with st.expander("📚 View Sources", expanded=False):
                for i, source in enumerate(sources, 1):
                    st.markdown(f"""
                    **{i}. {source.get('title', 'Unknown')}** 
                    - Page: {source.get('page', 'N/A')}
                    - Relevance: {source.get('score', 0):.0%}
                    
                    *Excerpt:* {source.get('content', '')[:150]}...
                    """)


def render_header():
    """Render fixed header with gradient."""
    st.markdown("""
    <div class="fixed-header">
        <div class="header-title">👔 HR Policy Assistant</div>
        <div class="header-subtitle">Your intelligent guide to company policies and procedures</div>
    </div>
    """, unsafe_allow_html=True)


def chat_interface():
    """Main chat interface."""
    # Check if chatbot is loaded
    if not load_chatbot():
        return
    
    # New Chat button at the top
    col1, col2, col3 = st.columns([6, 2, 2])
    with col2:
        if st.button("🔄 New Chat", help="Start a fresh conversation"):
            st.session_state.messages = []
            st.session_state.conversation_id = generate_conversation_id()
            st.session_state.chain = None
            st.rerun()
    
    with col3:
        if st.button("📊 View Stats", help="View conversation statistics"):
            st.session_state.current_mode = 'stats'
            st.rerun()
    
    st.markdown("---")
    
    # Display chat history with timestamps
    for message in st.session_state.messages:
        display_message(
            message["role"],
            message["content"],
            message.get("sources"),
            message.get("timestamp")
        )
    
    # Chat input
    if prompt := st.chat_input("Ask me about HR policies..."):
        # Validate query
        is_valid, error_msg = validate_query(prompt)
        if not is_valid:
            st.error(error_msg)
            return
        
        # Get current timestamp
        timestamp = datetime.now().strftime("%I:%M %p")
        
        # Display user message
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "timestamp": timestamp
        })
        display_message("user", prompt, timestamp=timestamp)
        
        # Check for greetings
        if is_greeting(prompt):
            response = get_greeting_response(prompt)
            response_timestamp = datetime.now().strftime("%I:%M %p")
            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "timestamp": response_timestamp
            })
            display_message("assistant", response, timestamp=response_timestamp)
            return
        
        # Get safety notice if applicable
        safety_notice = get_safety_notice(prompt)
        
        # Query the chain
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                start_time = time.time()
                result = query_chain(st.session_state.chain, prompt)
                latency_ms = (time.time() - start_time) * 1000
                
                answer = result['answer']
                sources = result['sources']
                response_timestamp = datetime.now().strftime("%I:%M %p")
                
                # Add safety notice if needed
                if safety_notice:
                    answer = safety_notice + answer
                
                # Display response
                st.markdown(f'<div class="chat-message bot-message">', unsafe_allow_html=True)
                st.markdown(answer)
                st.markdown(f'<div class="message-timestamp">🕒 {response_timestamp}</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # Display sources
                if sources:
                    with st.expander("📚 View Sources", expanded=False):
                        for i, source in enumerate(sources, 1):
                            st.markdown(f"""
                            **{i}. {source.get('title', 'Unknown')}**
                            - Page: {source.get('page', 'N/A')}
                            
                            *Excerpt:* {source.get('content', '')[:150]}...
                            """)
                
                # Log interaction
                try:
                    logger = ChatLogger()
                    logger.log_interaction(
                        user_id=st.session_state.user_id,
                        query_text=prompt,
                        response_text=answer,
                        sources=sources,
                        conversation_id=st.session_state.conversation_id,
                        latency_ms=latency_ms
                    )
                    logger.close()
                except Exception as e:
                    print(f"Error logging interaction: {e}")
        
        # Add to message history
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "timestamp": response_timestamp
        })


def info_tooltip(text: str):
    """Create an info icon with tooltip."""
    return f' <span class="info-icon" title="{text}">ℹ</span>'


def admin_panel():
    """Admin panel view."""
    st.title("⚙️ Admin Panel")
    
    # Document management
    st.subheader("📄 Document Management" + info_tooltip("Manage and upload policy documents"))
    
    docs_info = list_ingested_documents()
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{docs_info["count"]}</div><div class="stat-label">Total Documents</div></div>', unsafe_allow_html=True)
    
    with col2:
        total_size = sum(doc['size'] for doc in docs_info['documents']) // 1024 if docs_info['documents'] else 0
        st.markdown(f'<div class="stat-card"><div class="stat-value">{total_size}</div><div class="stat-label">Total Size (KB)</div></div>', unsafe_allow_html=True)
    
    if docs_info['documents']:
        st.markdown("#### Current Documents")
        for doc in docs_info['documents']:
            st.text(f"📄 {doc['name']} ({doc['size'] // 1024} KB)")
    
    # Upload new document
    st.markdown("---")
    st.markdown("#### Upload New Document" + info_tooltip("Upload PDF, DOCX, or TXT files to add to the knowledge base"))
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'docx', 'txt'],
        help="Upload PDF, DOCX, or TXT files"
    )
    
    if uploaded_file:
        docs_path = get_raw_docs_path()
        file_path = docs_path / uploaded_file.name
        
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"✓ Uploaded {uploaded_file.name}")
        st.info("Click 'Reindex Knowledge Base' to include this document")
    
    # Reindex button
    st.markdown("---")
    st.markdown("#### Reindex Knowledge Base" + info_tooltip("Rebuild the vector database with all documents. This may take a few minutes."))
    
    if st.button("🔄 Reindex Knowledge Base", use_container_width=True):
        with st.spinner("Reindexing... This may take a few minutes"):
            chunks = ingest_and_index()
            if chunks:
                if reindex_documents(chunks):
                    st.success("✓ Knowledge base reindexed successfully!")
                    st.session_state.chain = None  # Force reload
                    st.rerun()
                else:
                    st.error("✗ Failed to reindex")
            else:
                st.error("✗ No documents found to index")
    
    # Settings
    st.markdown("---")
    st.subheader("⚙️ System Settings" + info_tooltip("Current configuration of the chatbot"))
    
    settings = get_settings()
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**LLM Model:**")
        st.code(settings.llm_model)
        st.markdown("**Retrieval K:**")
        st.code(str(settings.retrieval_k))
    
    with col2:
        st.markdown("**Embedding Model:**")
        st.code(settings.embedding_model)
        st.markdown("**Vector Store:**")
        st.code(settings.vector_store_type.upper())


def stats_panel():
    """Statistics panel view."""
    st.title("📊 Statistics & Analytics")
    
    # Conversation info
    st.subheader("💬 Current Conversation")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-value">{len(st.session_state.messages)}</div><div class="stat-label">Messages</div></div>', unsafe_allow_html=True)
    
    with col2:
        conversation_id_short = st.session_state.conversation_id[:8]
        st.markdown(f'<div class="stat-card"><div class="stat-value">{conversation_id_short}</div><div class="stat-label">Conversation ID</div></div>', unsafe_allow_html=True)
    
    with col3:
        user_queries = len([m for m in st.session_state.messages if m['role'] == 'user'])
        st.markdown(f'<div class="stat-card"><div class="stat-value">{user_queries}</div><div class="stat-label">User Queries</div></div>', unsafe_allow_html=True)
    
    # User statistics
    st.markdown("---")
    st.subheader("👤 User Statistics")
    
    try:
        logger = ChatLogger()
        stats = logger.get_user_stats(st.session_state.user_id)
        logger.close()
        
        if stats:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f'<div class="stat-card"><div class="stat-value">{stats.get("query_count", 0)}</div><div class="stat-label">Total Queries</div></div>', unsafe_allow_html=True)
            
            with col2:
                st.markdown(f'<div class="stat-card"><div class="stat-value">{stats.get("feedback_count", 0)}</div><div class="stat-label">Feedback Given</div></div>', unsafe_allow_html=True)
        else:
            st.info("No statistics available yet. Start chatting to see your stats!")
    
    except Exception as e:
        st.error(f"Error loading stats: {e}")
    
    # Clear conversation
    st.markdown("---")
    st.subheader("🗑️ Conversation Management")
    
    if st.button("🔄 Clear Current Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.conversation_id = generate_conversation_id()
        st.session_state.chain = None
        st.success("Conversation cleared!")
        st.rerun()


def sidebar_navigation():
    """Sidebar with mode toggle."""
    st.sidebar.title("🧭 Navigation")
    
    # Mode selection with horizontal layout
    st.sidebar.markdown("### Select Mode")
    
    col1, col2, col3 = st.sidebar.columns(3)
    
    with col1:
        if st.button("💬", key="chat_btn", use_container_width=True, help="Chat Mode", type="primary" if st.session_state.current_mode == 'chat' else "secondary"):
            st.session_state.current_mode = 'chat'
            st.rerun()
    
    with col2:
        if st.button("⚙️", key="admin_btn", use_container_width=True, help="Admin Mode", type="primary" if st.session_state.current_mode == 'admin' else "secondary"):
            st.session_state.current_mode = 'admin'
            st.rerun()
    
    with col3:
        if st.button("📊", key="stats_btn", use_container_width=True, help="Stats Mode", type="primary" if st.session_state.current_mode == 'stats' else "secondary"):
            st.session_state.current_mode = 'stats'
            st.rerun()
    
    st.sidebar.markdown("---")
    
    # Quick info
    st.sidebar.markdown("### 📌 Quick Info")
    st.sidebar.info(f"""
    **User ID:** `{st.session_state.user_id[:12]}...`
    
    **Current Mode:** {st.session_state.current_mode.title()}
    
    **Status:** {'✅ Active' if st.session_state.chain else '⚠️ Loading'}
    """)
    
    # Help section
    st.sidebar.markdown("---")
    st.sidebar.markdown("### ❓ Help & Support")
    
    with st.sidebar.expander("📖 User Guide"):
        st.markdown("""
        **Chat Mode:** Ask questions about HR policies
        
        **Admin Mode:** Upload and manage documents
        
        **Stats Mode:** View conversation analytics
        
        **Tips:**
        - Be specific in your questions
        - Check sources for detailed info
        - Use 'New Chat' to start fresh
        """)
    
    with st.sidebar.expander("🔧 Troubleshooting"):
        st.markdown("""
        **No response?**
        - Check knowledge base status
        - Try reindexing documents
        
        **Slow performance?**
        - Reduce retrieval K in settings
        - Clear old conversations
        
        **Document issues?**
        - Ensure files are PDF/DOCX/TXT
        - Check file size (<10MB recommended)
        """)
    
    # Footer in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("""
    <div class="sidebar-footer">
        <div style="text-align: center; margin-bottom: 0.5rem;">
            <strong>HR Policy Assistant v1.0</strong>
        </div>
        <div style="text-align: center; margin-bottom: 0.5rem;">
            Powered by LangChain & GPT
        </div>
        <div style="text-align: center; margin-bottom: 0.5rem;">
            <a href="mailto:support@example.com">📧 Support</a> | 
            <a href="https://docs.example.com" target="_blank">📚 Docs</a>
        </div>
        <div style="text-align: center; margin-bottom: 0.5rem;">
            <a href="https://contact.com/example/hr-chatbot" target="_blank">📞 Contact</a> | 
            <a href="/privacy">🔒 Privacy</a>
        </div>
        <div style="text-align: center; font-size: 0.7rem; opacity: 0.8; margin-top: 0.5rem;">
            © 2025 Your Company Name
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_footer():
    """Footer removed - now in sidebar."""
    pass


def main():
    """Main application."""
    init_session_state()
    
    # Render fixed header
    render_header()
    
    # Sidebar navigation
    sidebar_navigation()
    
    # Main content based on mode
    if st.session_state.current_mode == 'chat':
        chat_interface()
    elif st.session_state.current_mode == 'admin':
        admin_panel()
    elif st.session_state.current_mode == 'stats':
        stats_panel()


if __name__ == "__main__":
    main()