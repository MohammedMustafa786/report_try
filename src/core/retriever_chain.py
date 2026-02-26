"""Retrieval-Augmented Generation chain setup."""
from typing import Dict, Any, Optional
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate, ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.memory import ConversationBufferMemory

from src.utils.config import get_settings
from src.core.embeddings_store import load_vector_store
from src.core.prompts import (
    HR_ASSISTANT_SYSTEM_PROMPT,
    QA_PROMPT_TEMPLATE,
    CONDENSE_QUESTION_PROMPT
)


def create_llm(temperature: float = None):
    """Create LLM instance."""
    settings = get_settings()
    return ChatOpenAI(
        model=settings.llm_model,
        temperature=temperature or settings.temperature,
        openai_api_key=settings.openai_api_key
    )


def build_conversational_retrieval_chain(
    vector_store=None,
    memory: ConversationBufferMemory = None,
    retrieval_k: int = None
) -> Optional[ConversationalRetrievalChain]:
    """
    Build ConversationalRetrievalChain for RAG.
    
    Args:
        vector_store: Vector store instance. Loads default if None.
        memory: Conversation memory. Creates new if None.
        retrieval_k: Number of documents to retrieve
        
    Returns:
        ConversationalRetrievalChain instance
    """
    settings = get_settings()
    
    # Load vector store if not provided
    if vector_store is None:
        vector_store = load_vector_store()
        if vector_store is None:
            print("Error: Vector store not found. Run ingestion first.")
            return None
    
    # Create retriever
    k = retrieval_k or settings.retrieval_k
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )
    
    # Create LLM
    llm = create_llm()
    
    # Create memory if not provided
    if memory is None:
        from src.core.memory import create_memory
        memory = create_memory()
    
    # Create prompts
    system_prompt = SystemMessagePromptTemplate.from_template(HR_ASSISTANT_SYSTEM_PROMPT)
    human_prompt = HumanMessagePromptTemplate.from_template(QA_PROMPT_TEMPLATE)
    
    qa_prompt = ChatPromptTemplate.from_messages([
        system_prompt,
        human_prompt
    ])
    
    condense_prompt = PromptTemplate.from_template(CONDENSE_QUESTION_PROMPT)
    
    # Build chain
    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        verbose=False,
        combine_docs_chain_kwargs={"prompt": qa_prompt},
        condense_question_prompt=condense_prompt
    )
    
    return chain


def query_chain(
    chain: ConversationalRetrievalChain,
    query: str
) -> Dict[str, Any]:
    """
    Query the RAG chain and return formatted result.
    
    Args:
        chain: Conversational retrieval chain
        query: User query
        
    Returns:
        Dictionary with answer, sources, and metadata
    """
    try:
        result = chain({"question": query})
        
        # Extract source information
        sources = []
        if 'source_documents' in result:
            for doc in result['source_documents']:
                sources.append({
                    'content': doc.page_content[:200],  # First 200 chars
                    'title': doc.metadata.get('source_file', 'Unknown'),
                    'page': doc.metadata.get('page', 0),
                    'score': doc.metadata.get('score', 0.0)
                })
        
        return {
            'answer': result['answer'],
            'sources': sources,
            'chat_history': result.get('chat_history', [])
        }
    
    except Exception as e:
        print(f"Error querying chain: {e}")
        return {
            'answer': f"I encountered an error processing your query: {str(e)}",
            'sources': [],
            'chat_history': []
        }


def get_retriever(vector_store=None, k: int = None):
    """Get retriever from vector store."""
    settings = get_settings()
    
    if vector_store is None:
        vector_store = load_vector_store()
    
    if vector_store is None:
        return None
    
    k = k or settings.retrieval_k
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": k}
    )
