import os
import django
import logging
import sys
from unittest.mock import MagicMock, patch

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Mock models
sys.modules['chat.models'] = MagicMock()
from chat.services import ChatService, Message
from ai_engine.vector_store import VectorStore
# from ai_engine.provider import OllamaProvider # use actual

def test_full_pipeline():
    print("\n=== TEST: Pure RAG + LLM Pipeline ===")
    
    # Check Vector Store Count
    vs = VectorStore()
    if vs.collection:
        count = vs.collection.count()
        print(f"Vector Store Count: {count}")
        if count == 0:
            print("❌ FAILURE: Vector Store is empty!")
            return
        else:
            print(f"✅ SUCCESS: Vector Store has {count} documents.")
            
    # Test Chat Service
    print("\n--- Sending Query ---")
    service = ChatService()
    
    # Mock conversation/models
    mock_conversation = MagicMock()
    mock_conversation.messages.order_by.return_value = []
    
    # We need to mock Message creation to inspect it, but allow it to pass through
    def create_message(**kwargs):
        m = MagicMock()
        m.content = kwargs.get('content')
        m.role = kwargs.get('role')
        m.sources = kwargs.get('sources', [])
        return m
        
    # Patch Message.objects.create
    with patch('chat.models.Message.objects.create', side_effect=create_message):
        query = "What does the Quran say about patience?"
        print(f"Query: {query}")
        
        try:
            response = service.process_message(mock_conversation, query)
            print(f"\nResponse: {response.content}")
            print("\nSources:")
            for s in response.sources:
                print(f"- {s.get('source')} (Domain: {s.get('domain')})")
                
            # validations
            has_quran_source = any(s.get('domain') == 'Quran' for s in response.sources)
            has_mcp = any(s.get('type') == 'MCP' for s in response.sources)
            
            if has_quran_source:
                print("\n✅ SUCCESS: Quran sources retrieved.")
            else:
                 print("\n⚠️ WARNING: No Quran sources? Check retrieval.")

            if has_mcp:
                 print("❌ FAILURE: MCP sources detected!")
            else:
                 print("✅ SUCCESS: No MCP sources.")

            if "empathetic" in response.content.lower() or "allah" in response.content.lower():
                 print("✅ SUCCESS: Response seems appropriate (System Prompt Check difficult via output only, but tone helps).")

        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_full_pipeline()
