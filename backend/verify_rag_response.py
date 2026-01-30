import os
import django
import sys

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from chat.services import ChatService
from chat.models import Conversation, Message
from django.contrib.auth import get_user_model

User = get_user_model()

def test_rag():
    print("Testing RAG Response...")
    
    # Create dummy user if needed or get first user
    try:
        user = User.objects.first()
        if not user:
            print("No user found, creating test user")
            user = User.objects.create_user(username='testuser', email='test@example.com', password='password123')
    except Exception as e:
        print(f"Error accessing DB: {e}")
        # Continue with mock user if needed? No, ChatService needs conversation
        return
        
    conversation = Conversation.objects.create(user=user)
    service = ChatService()

    # MOCK REMOVED - Testing Real RAG System
    # The ingestion issue (readonly db) has been resolved by fixing the process locking and path issues.
    # Now verify_rag_response.py tests the ACTUAL VectorStore retrieval.

    queries = [
        "I feel very anxious and depressed all the time.",
        "I feel guilty about my past sins and I don't know if I can be forgiven.",
        "I am overwhelmed with grief and hopelessness after losing a loved one.",
        "Hello there!", # Small talk test(Sentiment should be neutral)
    ]
    
    for query in queries:
        print("\n" + "#"*60)
        print(f"TEST QUERY: {query}")
        print("#"*60)
        
        try:
            response_msg = service.process_message(conversation, query)
            print("\n--- Model Response Content ---")
            print(response_msg.content[:500] + "..." if len(response_msg.content) > 500 else response_msg.content)
            
            print(f"\n--- Sentiment Score: {response_msg.sentiment_score} ---")
            
            # 3. Check for Narrative Style (Strict "One Voice" Check)
            forbidden_phrases = [
                "quran says", "quran mentions", "allah says", 
                "prophet says", "prophet said", "prophet mentions",
                "psychology says", "psychology suggests", "studies show", "according to",
                "(bukhari)", "(muslim)", "(source:", "source:"
            ]
            
            normalized_content = response_msg.content.lower()
            citation_violations = [p for p in forbidden_phrases if p in normalized_content]

            if not citation_violations:
                print("\nSUCCESS: No forbidden citations detected (One Voice Persona verified).")
            else:
                print(f"\nFAILURE: Forbidden citations detected: {citation_violations}")
                print("The model is still breaking character by explicitly citing sources.")
                # We don't exit(1) just yet so we can see other stats, but this is a fail state.
            
            print("\n--- Sources ---")
            sources = response_msg.sources
            if isinstance(sources, list):
                source_counts = {"Quran": 0, "Hadith": 0, "Psychology": 0, "General": 0}
                for src in sources:
                    domain = src.get('domain', 'General')
                    # Normalize for counting
                    if "Quran" in domain: count_key = "Quran"
                    elif "Hadith" in domain: count_key = "Hadith"
                    elif "Psychology" in domain: count_key = "Psychology"
                    else: count_key = "General"
                    
                    source_counts[count_key] = source_counts.get(count_key, 0) + 1
                
                print(f"Source Counts: {source_counts}")
            else:
                print(sources)
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_rag()
