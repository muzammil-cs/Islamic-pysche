import os
import django
import logging
import sys
from unittest.mock import MagicMock, patch

# Configure logging
logging.basicConfig(level=logging.INFO)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Mock models
sys.modules['chat.models'] = MagicMock()
from chat.services import ChatService
from ai_engine.provider import OllamaProvider
import requests

def test_rag_fallback():
    print("\n=== TEST 1: RAG Fallback on LLM Failure ===")
    
    # Mock Conversation
    mock_conversation = MagicMock()
    mock_conversation.messages.order_by.return_value = []
    
    # Mock Message creation
    mock_message_class = sys.modules['chat.models'].Message
    
    def create_side_effect(**kwargs):
        m = MagicMock()
        m.content = kwargs.get('content')
        m.role = kwargs.get('role')
        m.sources = kwargs.get('sources', [])
        return m
    mock_message_class.objects.create.side_effect = create_side_effect
    mock_message_class.Role.USER = 'user'
    mock_message_class.Role.ASSISTANT = 'assistant'

    # Initialize Service
    service = ChatService()
    
    # Mock VectorStore to return dummy data ("Quran" domain)
    mock_docs = [
        {"text": "Verily, with hardship comes ease.", "source": "Quran 94:6", "metadata": {"domain": "Quran"}},
        {"text": "Seek help through patience and prayer.", "source": "Quran 2:45", "metadata": {"domain": "Quran"}}
    ]
    service.vector_store.similarity_search = MagicMock(return_value=mock_docs)
    
    # Mock Provider to RAISE ConnectionError (Simulating Docker/Network issue)
    service.provider.chat = MagicMock(side_effect=requests.exceptions.ConnectionError("Connection Refused"))
    
    # Action
    query = "What about hardship in Quran?"
    response = service.process_message(mock_conversation, query)
    
    # Assertions
    print(f"Query: {query}")
    print(f"Response Content: {response.content[:100]}...")
    
    if "unable to connect" in response.content and "Verily, with hardship comes ease" in response.content:
        print("✅ SUCCESS: Fallback logic triggered and RAG content included.")
    else:
        print("❌ FAILURE: Fallback logic or content missing.")
        print(f"Full Response: {response.content}")

def test_domain_filtering():
    print("\n=== TEST 2: Domain Filtering Logic ===")
    
    service = ChatService()
    
    # Mock dependencies
    service.vector_store.similarity_search = MagicMock(return_value=[])
    service.provider.chat = MagicMock(return_value={"response": "Mock LLM Response"})
    
    # Case A: Quran Query
    query_quran = "Tell me about patience in Quran"
    service.process_message(MagicMock(), query_quran)
    
    # Check if domain="Quran" was passed
    call_args = service.vector_store.similarity_search.call_args
    print(f"Query: {query_quran}")
    print(f"Call Args: {call_args}")
    
    if call_args.kwargs.get('domain') == 'Quran':
         print("✅ SUCCESS: Domain 'Quran' detected.")
    else:
         print(f"❌ FAILURE: Domain detection failed. Got: {call_args.kwargs.get('domain')}")

    # Case B: General Query
    query_general = "How to be happy?"
    service.process_message(MagicMock(), query_general)
    call_args = service.vector_store.similarity_search.call_args
    
    if call_args.kwargs.get('domain') is None:
         print("✅ SUCCESS: General query (No domain) detected.")
    else:
         print(f"❌ FAILURE: General query failed. Got: {call_args.kwargs.get('domain')}")

if __name__ == "__main__":
    test_rag_fallback()
    test_domain_filtering()
