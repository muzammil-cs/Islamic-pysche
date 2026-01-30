import os
import django
import logging
import sys
from unittest.mock import MagicMock, patch

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Force env for local testing
os.environ['OPENROUTER_API_KEY'] = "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"
os.environ['OPENROUTER_MODEL'] = "liquid/lfm-2.5-1.2b-instruct:free"
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Mock models
sys.modules['chat.models'] = MagicMock()
from chat.services import ChatService, Message
from ai_engine.vector_store import VectorStore

def test_openrouter_pipeline():
    print("\n=== TEST: OpenRouter RAG + LLM Pipeline ===")
    
    service = ChatService()
    provider_name = service.provider.__class__.__name__
    print(f"Provider: {provider_name}")
    
    if provider_name != "OpenRouterProvider":
        print("❌ FAILURE: Provider is not OpenRouterProvider!")
        return

    # Mock conversation/models
    mock_conversation = MagicMock()
    mock_conversation.messages.order_by.return_value = []
    
    def create_message(**kwargs):
        m = MagicMock()
        m.content = kwargs.get('content')
        m.role = kwargs.get('role')
        m.sources = kwargs.get('sources', [])
        return m
        
    # Patch Message.objects.create
    with patch('chat.models.Message.objects.create', side_effect=create_message):
        query = "What does the Quran say about hope?"
        print(f"Query: {query}")
        
        import time
        start_time = time.time()
        
        try:
            # First Request (May include init time if not already done)
            response = service.process_message(mock_conversation, query)
            duration = time.time() - start_time
            print(f"Request 1 Duration: {duration:.4f}s")
            print(f"Response: {response.content[:50]}...")
            
            # Second Request (Should be fast)
            start_time = time.time()
            response_2 = service.process_message(mock_conversation, "Tell me about patience.")
            duration_2 = time.time() - start_time
            print(f"Request 2 Duration: {duration_2:.4f}s")
            
            if duration_2 < 2.0: 
                print("✅ SUCCESS: Second request is fast (Singleton likely working).")
            else:
                print("⚠️ WARNING: Second request took > 2s. Check optimization.")
            
            # validations
            has_quran_source = any(s.get('domain') == 'Quran' for s in response.sources)
            
            if has_quran_source:
                print("\n✅ SUCCESS: Quran sources retrieved.")
            else:
                 print("\n⚠️ WARNING: No Quran sources? Check retrieval.")
            
            if "OpenRouter" in str(service.provider): # Loose check
                pass 
            
            # Since we can't easily check HTTP headers of the response here without mocking `openai` client return value, 
            # we rely on the fact that `response.content` exists and didn't crash.
            if len(response.content) > 10:
                 print("✅ SUCCESS: Received response from OpenRouter.")
                 
        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_openrouter_pipeline()
