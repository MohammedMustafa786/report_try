"""Conversational memory management."""
from typing import List, Dict, Any
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage, HumanMessage, AIMessage


def create_memory() -> ConversationBufferMemory:
    """
    Create conversational memory instance.
    
    Returns:
        ConversationBufferMemory instance
    """
    return ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
        output_key="answer"
    )


def format_chat_history(messages: List[BaseMessage]) -> str:
    """Format chat history for display."""
    formatted = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            formatted.append(f"Human: {msg.content}")
        elif isinstance(msg, AIMessage):
            formatted.append(f"Assistant: {msg.content}")
    return "\n".join(formatted)


def get_conversation_summary(memory: ConversationBufferMemory, max_messages: int = 5) -> str:
    """Get a summary of recent conversation."""
    messages = memory.chat_memory.messages[-max_messages:]
    return format_chat_history(messages)


def clear_memory(memory: ConversationBufferMemory):
    """Clear conversation memory."""
    memory.clear()


class ConversationManager:
    """Manage multiple conversation threads."""
    
    def __init__(self):
        self.conversations: Dict[str, ConversationBufferMemory] = {}
    
    def get_or_create(self, conversation_id: str) -> ConversationBufferMemory:
        """Get existing or create new conversation memory."""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = create_memory()
        return self.conversations[conversation_id]
    
    def delete(self, conversation_id: str):
        """Delete a conversation."""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
    
    def clear_all(self):
        """Clear all conversations."""
        self.conversations.clear()
    
    def get_active_count(self) -> int:
        """Get number of active conversations."""
        return len(self.conversations)
