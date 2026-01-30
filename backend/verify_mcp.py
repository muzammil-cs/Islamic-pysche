import os
import django
import sys
import asyncio

# Setup Django environment
sys.path.append('/home/muzammil/IsalmicPsyche/backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from ai_engine.mcp import MCPClient
from chat.services import ChatService
from chat.models import Conversation, Message
from django.contrib.auth import get_user_model

User = get_user_model()

async def verify_mcp_async():
    print("--- Verifying MCP Client (Async) ---")
    client = MCPClient()
    
    # Test Quran Tool
    quran_query = "give me a verse about patience"
    print(f"Query: {quran_query}")
    results = await client.get_context(quran_query)
    if any(r.sources[0]['domain'] == 'quran' for r in results):
        print(f"✅ Quran Tool Success.")
    else:
        print("❌ Quran Tool Failed.")

    # Test CBT Tool
    cbt_query = "panic attack breathing"
    print(f"\nQuery: {cbt_query}")
    results = await client.get_context(cbt_query)
    if any(r.sources[0]['domain'] == 'cbt_resources' for r in results):
        print(f"✅ CBT Tool Success.")
    else:
        print("❌ CBT Tool Failed.")

    # Test Hadith Tool
    hadith_query = "hadith about anger"
    print(f"\nQuery: {hadith_query}")
    results = await client.get_context(hadith_query)
    if any(r.sources[0]['domain'] == 'hadith' for r in results):
        print(f"✅ Hadith Tool Success.")
    else:
        print("❌ Hadith Tool Failed.")

    # Test Wellness Tool
    wellness_query = "tips for better sleep"
    print(f"\nQuery: {wellness_query}")
    results = await client.get_context(wellness_query)
    if any(r.sources[0]['domain'] == 'wellness' for r in results):
        print(f"✅ Wellness Tool Success.")
    else:
        print("❌ Wellness Tool Failed.")

def verify_chat_integration():
    print("\n--- Verifying Chat Service Integration (Sync Wrapper) ---")
    try:
        user = User.objects.first()
        if not user:
            print("⚠️ No user found, creating dummy user.")
            user = User.objects.create_user(email='test@example.com', password='password')

        conv = Conversation.objects.create(user=user)
        # Note: ChatService handles the async_to_sync internally
        service = ChatService()
        
        msg = service.process_message(conv, "Find a quran verse about hope")
        print(f"Assistant Message: {msg.content[:100]}...")
        
        has_mcp_source = any(s.get('type') == 'MCP' for s in msg.sources)
        if has_mcp_source:
             print("✅ Chat Service successfully integrated Async MCP.")
        else:
             print("⚠️ Chat Service did NOT include MCP sources.")

    except Exception as e:
        print(f"❌ Chat Integration Error: {e}")

if __name__ == "__main__":
    asyncio.run(verify_mcp_async())
    verify_chat_integration()
