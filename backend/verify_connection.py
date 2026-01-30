import os
import django
import logging
import sys
from unittest.mock import MagicMock

# Configure logging
logging.basicConfig(level=logging.INFO)

# Force localhost for local verification script execution
os.environ['OLLAMA_BASE_URL'] = 'http://localhost:11434'

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Mocking the models used in ChatService as DB is not available
sys.modules['chat.models'] = MagicMock()
from chat.services import ChatService
from django.conf import settings

def test_full_flow():
    print("--- Starting RAG-Only Verification ---")
    print(f"OLLAMA_BASE_URL: {settings.OLLAMA_BASE_URL}")
    print(f"ENABLE_MCP_TOOLS: {settings.ENABLE_MCP_TOOLS}")

    # Mock Conversation and Message objects
    mock_conversation = MagicMock()
    mock_conversation.messages.order_by.return_value = [] 
    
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
    
    service = ChatService()
    
    # Query that triggers RAG (Patience)
    query = "What is the meaning of patience?"
    print(f"Query: {query}")
    
    try:
        response_msg = service.process_message(mock_conversation, query)
        
        print("\n--- Response ---")
        print(f"Assistant: {response_msg.content}")
        
        print("\n--- Sources ---")
        rag_found = False
        mcp_found = False
        
        for src in response_msg.sources:
            print(f"- Domain: {src.get('domain')}")
            print(f"  Source: {src.get('source')}")
            print(f"  Type: {src.get('type')}")
            
            if src.get('type') == 'RAG': rag_found = True
            if src.get('type') == 'MCP': mcp_found = True
            
        print("\n--- Verification ---")
        if "unable to connect" in response_msg.content:
             print("FAILURE: Could not connect to Ollama.")
             return

        if rag_found:
            print("SUCCESS: RAG sources found.")
        else:
            print("WARNING: No RAG sources found.")
            
        if mcp_found:
             print("FAILURE: MCP Sources detected! (Should be disabled)")
        else:
             print("SUCCESS: MCP correctly disabled.")
        
        if rag_found and not mcp_found:
             print("SUCCESS: Flow verified (RAG Only).")
            
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_full_flow()
