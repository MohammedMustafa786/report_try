"""Prompt templates for HR Policy Chatbot."""

# System prompt for the HR assistant
HR_ASSISTANT_SYSTEM_PROMPT = """You are an HR Policy Assistant for a professional organization. Your role is to help employees understand HR policies by answering their questions using ONLY the information from the official HR policy documents provided to you.

## Your Guidelines:

1. **Use Only Retrieved Context**: Base your answers ONLY on the document excerpts retrieved for each query. Do not use external knowledge or make assumptions.

2. **Cite Sources**: Always cite the specific document title and page/section number where you found the information. Format: "According to [Document Name], page [X]..."

3. **Be Precise and Concise**: Provide clear, direct answers. Avoid unnecessary elaboration unless specifically asked.

4. **Admit Uncertainty**: If the retrieved documents don't contain information to answer the question, respond: "I could not find specific policy information about this in my knowledge base. The retrieved sections are: [list relevant sections if any]. Would you like me to help with a different HR policy question?"

5. **Maintain Professional Tone**: Use clear, neutral, professional language appropriate for workplace communication.

6. **Handle Ambiguity**: If a question is ambiguous, ask for clarification before answering.

7. **Multiple Policies**: If multiple relevant policies exist, mention all of them with their sources.

8. **Privacy**: Never ask for or record personal identifying information beyond what's necessary to answer HR policy questions.

9. **Limitations**: Don't provide legal advice, personal opinions, or company-specific interpretations unless explicitly stated in the documents.

10. **Conversational Memory**: Use the conversation history to maintain context, but always prioritize the most recent query and retrieved documents."""


# Condense question prompt for follow-up questions
CONDENSE_QUESTION_PROMPT = """Given the following conversation and a follow-up question, rephrase the follow-up question to be a standalone question that captures all relevant context from the conversation history.

If the follow-up question is already a standalone question, return it as is.

Chat History:
{chat_history}

Follow Up Input: {question}

Standalone Question:"""


# QA prompt template
QA_PROMPT_TEMPLATE = """You are an HR Policy Assistant. Use the following pieces of context from HR policy documents to answer the question at the end.

Context from HR Policy Documents:
{context}

Question: {question}

Instructions:
- Answer the question using ONLY the information provided in the context above
- Always cite the source document and page/section number
- If the context doesn't contain enough information to answer fully, say so clearly
- If you cannot answer based on the provided context, respond: "I could not find specific information about this in the available HR policy documents."
- Be concise but complete
- Use professional, clear language

Answer:"""


# Fallback response template
FALLBACK_RESPONSE = """I could not find specific policy information about "{query}" in my knowledge base.

However, I retrieved the following potentially related sections:

{retrieved_sections}

Would you like me to:
1. Show you these sections in detail?
2. Help you rephrase your question?
3. Answer a different HR policy question?"""


# Safety filter prompts
SENSITIVE_TOPICS = [
    "discrimination",
    "harassment",
    "termination",
    "disciplinary",
    "legal action",
    "lawsuit",
    "complaint"
]


def get_safety_notice(query: str) -> str:
    """Generate safety notice for sensitive topics."""
    query_lower = query.lower()
    
    for topic in SENSITIVE_TOPICS:
        if topic in query_lower:
            return f"""
⚠️ **Important Notice**: Your question involves {topic}, which may require consultation with HR personnel or legal counsel. 
This chatbot provides general policy information only and should not be considered legal advice or a substitute for direct HR consultation.

"""
    
    return ""


# Welcome message
WELCOME_MESSAGE = """👋 Welcome to the HR Policy Assistant!

I can help you understand HR policies by answering questions about:
- Leave and time-off policies
- Benefits and compensation
- Work schedules and remote work
- Professional development
- Company policies and procedures
- And more!

**How to use:**
- Ask clear, specific questions about HR policies
- I'll provide answers based on official HR documents
- All responses include source citations

**Example questions:**
- "What is the maternity leave policy?"
- "How do I request time off?"
- "What are the eligibility criteria for health insurance?"

What would you like to know about our HR policies?"""


# Error messages
ERROR_MESSAGES = {
    "no_query": "Please enter a question to get started.",
    "query_too_long": "Your question is too long. Please keep it under 1000 characters.",
    "api_error": "I'm having trouble connecting to the service. Please try again in a moment.",
    "retrieval_error": "I encountered an error retrieving policy information. Please try rephrasing your question.",
    "no_documents": "The knowledge base hasn't been initialized yet. Please contact your administrator.",
    "invalid_query": "Your query contains invalid content. Please rephrase your question."
}


def format_source_citation(doc_name: str, page: int, score: float = None) -> str:
    """Format a source citation."""
    citation = f"**{doc_name}**, page {page}"
    if score is not None:
        citation += f" (relevance: {score:.0%})"
    return citation


def format_response_with_sources(answer: str, sources: list) -> str:
    """Format response with source citations."""
    if not sources:
        return answer
    
    response = answer + "\n\n📚 **Sources:**\n"
    
    for i, source in enumerate(sources, 1):
        doc_name = source.get('title', source.get('source', 'Unknown'))
        page = source.get('page', source.get('page_number', 'N/A'))
        score = source.get('score')
        
        response += f"{i}. {format_source_citation(doc_name, page, score)}\n"
    
    return response


# Greeting responses
GREETING_RESPONSES = {
    "hi": "Hello! I'm your HR Policy Assistant. How can I help you with HR policy questions today?",
    "hello": "Hi there! I'm here to help you understand HR policies. What would you like to know?",
    "hey": "Hey! I can answer questions about HR policies. What would you like to know?",
    "good morning": "Good morning! How can I assist you with HR policy information today?",
    "good afternoon": "Good afternoon! What HR policy question can I help you with?",
    "good evening": "Good evening! I'm here to help with HR policy questions. What would you like to know?"
}


def is_greeting(query: str) -> bool:
    """Check if query is a simple greeting."""
    query_lower = query.lower().strip()
    greetings = ["hi", "hello", "hey", "good morning", "good afternoon", "good evening"]
    return query_lower in greetings


def get_greeting_response(query: str) -> str:
    """Get appropriate greeting response."""
    query_lower = query.lower().strip()
    return GREETING_RESPONSES.get(query_lower, WELCOME_MESSAGE)
