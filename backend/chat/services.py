import logging
from typing import List, Dict, Any, Optional
from django.conf import settings
from asgiref.sync import async_to_sync
from .models import Conversation, Message
from ai_engine.provider import BaseLLMProvider, OllamaProvider, OpenRouterProvider, GeminiProvider
from ai_engine.vector_store import VectorStore
from ai_engine.safety import SafetyGuard
# from ai_engine.mcp import MCPClient

logger = logging.getLogger(__name__)

class ChatService:
    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        # Allow dependency injection, default to GeminiProvider
        self.provider = provider or GeminiProvider()
        self.vector_store = VectorStore()
        self.safety = SafetyGuard()
        self.vector_store = VectorStore()
        self.safety = SafetyGuard()
        # self.mcp_client = MCPClient()

    def detect_intent_and_skip_rag(self, content: str) -> bool:
        """
        Simple heuristic to detect greetings or meta questions to skip RAG.
        Returns True if RAG should be skipped.
        """
        content_lower = content.lower().strip()
        greetings = ["hi", "hello", "salam", "assalamu alaikum", "slm", "hey", "good morning", "good evening"]
        meta_questions = ["who are you", "what are you", "what can you do", "help"]
        
        # Check start explicitly for greetings
        if len(content_lower) < 20:
             if any(content_lower.startswith(g) for g in greetings):
                 return True
             if any(q in content_lower for q in meta_questions):
                 return True
        
        return False

    def process_message(self, conversation: Conversation, content: str) -> Message:
        """
        Process a user message in a conversation.
        Ordered flow:
        1. Safety Check (Input)
        2. Save User Message
        3. Retrieve Context (Multi-Source RAG)
        4. Generate Response (LLM)
        5. Safety Check (Output)
        6. Save Assistant Message
        """
        
        # 1. Safety Check Input
        is_safe, refusal = self.safety.check_input(content)
        if not is_safe:
            # Record user message anyway to keep history integrity
            Message.objects.create(
                conversation=conversation, 
                role=Message.Role.USER, 
                content=content
            )
            # Create refusal message
            return Message.objects.create(
                conversation=conversation,
                role=Message.Role.ASSISTANT,
                content=refusal,
                sources=[]
            )

        # 2. Save User Message
        user_message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.USER,
            content=content
        )

        ai_text = ""
        ai_sources = []
        rag_docs = []

        try:
            # 3. Retrieve Context
            context_text = ""
            
            # Step 1: Query Understanding (Skip RAG for small talk)
            skip_rag = self.detect_intent_and_skip_rag(content)
            
            if not skip_rag:
                # Step 2: Multi-Source Retrieval (Mandatory)
                # Retrieve K chunks from each source: Quran, Hadith, Psychology
                # Using explicit 'source' filter as per new ingestion logic
                
                k_chunks = 2
                
                quran_docs = self.vector_store.similarity_search(content, k=k_chunks, filter={"source": "quran"})
                hadith_docs = self.vector_store.similarity_search(content, k=k_chunks, filter={"source": "hadith"})
                psych_docs = self.vector_store.similarity_search(content, k=k_chunks, filter={"source": "psychology"})
                
                rag_docs = quran_docs + hadith_docs + psych_docs
                
                # Step 3: Context Structuring
                # Group retrieved content into clearly separated sections
                context_parts = []
                
                if quran_docs:
                    section_text = "\n".join([f"- {d['text']}" for d in quran_docs])
                    context_parts.append(f"=== Quran Context ===\n{section_text}")
                
                if hadith_docs:
                    section_text = "\n".join([f"- {d['text']}" for d in hadith_docs])
                    context_parts.append(f"=== Hadith Context ===\n{section_text}")
                    
                if psych_docs:
                    section_text = "\n".join([f"- {d['text']}" for d in psych_docs])
                    context_parts.append(f"=== Psychology / CBT Context ===\n{section_text}")
                
                context_text = "\n\n".join(context_parts)
                
                # --- DEBUG: Print RAG Results ---
                print("\n" + "="*50)
                print(f"MULTI-SOURCE RAG RETRIEVAL: '{content}'")
                print("="*50)
                print(f"Quran: {len(quran_docs)} | Hadith: {len(hadith_docs)} | Psych: {len(psych_docs)}")
                print("-" * 30)
                # --------------------------------
            else:
                print(f"Skipping RAG for query: '{content}' (Detected as small talk/greeting)")

            # 4. Generate Response
            try:
                # 2. Get History (Limit to last 10 to prevent context bloat)
                past_messages_query = conversation.messages.order_by('-created_at')[:10]
                past_messages = list(reversed(past_messages_query))
                
                # Deduplication Logic: Filter out consecutive identical messages
                deduped_messages = []
                for msg in past_messages:
                    if deduped_messages and deduped_messages[-1].content == msg.content and deduped_messages[-1].role == msg.role:
                        continue
                    deduped_messages.append(msg)
                    
                formatted_msgs = [{"role": m.role, "content": m.content} for m in deduped_messages]
                
                # --- DEBUG: Print LLM Input ---
                print("\n" + "="*50)
                print(f"LLM INPUT GENERATED:")
                print("="*50)
                print(f"CONTEXT PASSED:\n{context_text[:2000]}...\n")
                print(f"MESSAGES PASSED: {formatted_msgs}")
                print("="*50 + "\n")
                # ------------------------------

                response_data = self.provider.chat(list(formatted_msgs), context=context_text)
                
                # --- DEBUG: Print LLM Response ---
                print("\n" + "="*50)
                print(f"LLM RESPONSE RECEIVED:")
                print("="*50)
                print(f"RAW DATA: {response_data}")
                print("="*50 + "\n")
                # -------------------------------

                raw_response = response_data.get("response", "")
                
                # Parse Sentiment Footer
                import re
                ai_text = raw_response
                sentiment_score = 0.0 # Default
                
                # Regex to find SENTIMENT_SCORE: <number> at the end
                # Look for the pattern, case insensitive, allow space or underscore
                score_match = re.search(r'SENTIMENT[_\s]+SCORE:\s*([-+]?\d*\.?\d+)', raw_response, re.IGNORECASE)
                
                if score_match:
                    try:
                        sentiment_score = float(score_match.group(1))
                        # Remove the footer from the AI text so the user doesn't see it
                        # We split by the match and take the first part
                        ai_text = raw_response[:score_match.start()].strip()
                    except ValueError:
                        logger.warning(f"Could not parse sentiment score value: {score_match.group(1)}")
                else:
                    logger.warning("No SENTIMENT_SCORE found in response.")
            
            except Exception as llm_error:
                logger.error(f"LLM Generation Failed: {llm_error}. Fallback to RAG.")
                # RAG Fallback
                if rag_docs:
                    ai_text = "I am currently unable to connect to the AI engine clearly. However, here is some relevant information:\n\n" + context_text
                else:
                    ai_text = "I am currently unable to connect to the AI engine and could not find specific references for your query."
                sentiment_score = -0.5 # Default negative on error

            
            # 5. Safety Check Output
            if "I am currently unable" not in ai_text:
                 is_safe_out, refusal_out = self.safety.check_output(ai_text)
                 if not is_safe_out:
                     ai_text = refusal_out
                     ai_sources = [] # Clear sources if unsafe
                     rag_docs = []
                     sentiment_score = 0.0

            # 6. Format Sources for Persistence
            ai_sources = []
            for doc in rag_docs:
                # doc has 'metadata' which contains 'original_source' or 'source'
                meta = doc.get("metadata", {})
                
                # Determine display source
                # Use 'original_source' if available (filename/book), else fallback to 'source' (quran/hadith/psychology)
                display_source = meta.get("original_source") or meta.get("source", "Unknown")
                if display_source == "Unknown":
                     display_source = doc.get("source", "Unknown")
                
                domain_tag = meta.get("source", "General").title() # quran -> Quran
                
                ai_sources.append({
                    "source": display_source,
                    "reference": display_source,
                    "domain": domain_tag,
                    "topic": meta.get("topic", "General"),
                    "text_snippet": doc['text'][:150] + "...",
                    "type": "RAG"
                })

        except Exception as e:
            logger.error(f"Error in ChatService: {str(e)}", exc_info=True)
            ai_text = "I am currently unable to process your request. Please try again later."
            ai_sources = []
            sentiment_score = 0.0

        # 7. Save Assistant Message
        assistant_message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content=ai_text,
            sources=ai_sources,
            sentiment_score=sentiment_score
        )

        return assistant_message
