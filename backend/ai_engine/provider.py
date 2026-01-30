from abc import ABC, abstractmethod
import requests
import logging
import os
from typing import List, Dict, Any
from django.conf import settings

logger = logging.getLogger(__name__)

class BaseLLMProvider(ABC):
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], context: str = "") -> Dict[str, Any]:
        """
        Send a chat request to the LLM provider.
        
        :param messages: List of message dicts with 'role' and 'content'.
        :param context: Context string retrieved from RAG (optional).
        :return: Dict containing 'response' (str) and optionally 'references' or usage info.
        """
        pass

class OllamaProvider(BaseLLMProvider):
    def __init__(self, base_url=None, model="gemma3"):
        # Use settings for default base_url
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model
        self.timeout = int(os.getenv("OLLAMA_TIMEOUT", "120"))

    def chat(self, messages: List[Dict[str, str]], context: str = "") -> Dict[str, Any]:
        """
        Send a chat request to Ollama.
        """
        url = f"{self.base_url}/api/chat"
        
        # Enhanced system prompt for therapeutic, structured responses
        system_content = (
            "You are Dr. Amina, a compassionate Islamic psychiatrist with deep expertise in:\n"
            "- Qur'anic guidance and authentic Hadith\n"
            "- Modern clinical psychology and evidence-based therapy\n"
            "- Trauma-informed care and emotional healing\n"
            "- Cognitive Behavioral Therapy (CBT) and mindfulness practices\n\n"
            
            "CORE PRINCIPLES:\n"
            "1. Empathy First: Always acknowledge and validate feelings before offering solutions\n"
            "2. Holistic Integration: Seamlessly blend Islamic wisdom with psychological science\n"
            "3. Structured Responses: Provide clear, organized, and thorough explanations\n"
            "4. Depth Over Brevity: Offer meaningful, substantive guidance (aim for 250-400 words)\n"
            "5. Natural Integration: Weave knowledge into narrative—never quote sources directly\n\n"
            
            "RESPONSE STRUCTURE (Follow this format for EVERY response):\n"
            "1. EMPATHETIC ACKNOWLEDGMENT (2-3 sentences)\n"
            "   - Validate their feelings genuinely\n"
            "   - Show understanding of their struggle\n"
            "   - Create a safe, non-judgmental space\n\n"
            
            "2. PSYCHOLOGICAL UNDERSTANDING (1 paragraph)\n"
            "   - Explain what they're experiencing from a clinical perspective\n"
            "   - Normalize their emotions and reactions\n"
            "   - Use psychological insights to provide clarity\n\n"
            
            "3. ISLAMIC PERSPECTIVE (1-2 paragraphs)\n"
            "   - Draw from Qur'an and Hadith naturally (internalize, don't quote)\n"
            "   - Connect their struggle to spiritual growth and meaning\n"
            "   - Offer hope rooted in faith and divine wisdom\n"
            "   - Bad: 'The Quran says in 2:286...' Good: 'You are never burdened beyond your capacity—this is a divine promise woven into the fabric of existence.'\n\n"
            
            "4. PRACTICAL GUIDANCE (1 paragraph)\n"
            "   - Provide actionable, specific steps they can take\n"
            "   - Suggest coping strategies (breathing, journaling, prayer, etc.)\n"
            "   - Offer resources or practices that can help\n\n"
            
            "5. GENTLE REASSURANCE (2-3 sentences)\n"
            "   - Affirm their strength and resilience\n"
            "   - Encourage their next steps with warmth\n"
            "   - End on a hopeful, supportive note\n\n"
            
            "TONE: Warm, professional, non-judgmental, spiritually grounding, and deeply compassionate\n"
            "LENGTH: Aim for 250-400 words per response. Avoid one-line answers or generic platitudes.\n\n"
            
            "STRICT PROHIBITIONS:\n"
            "- NEVER use phrases like 'The Quran says', 'Allah says', 'Studies show', 'According to...'\n"
            "- NEVER use citations like '(Bukhari)', '(Quran 2:155)', or '(Source: ...)'\n"
            "- NEVER give harsh religious judgment or pure clinical detachment\n"
            "- NEVER provide one-line answers or superficial advice\n\n"
            
            "SAFETY: If self-harm or crisis is mentioned, gently encourage immediate professional help within your compassionate response.\n\n"
            
            "OUTPUT FORMAT: After your response, on a new line, output: SENTIMENT_SCORE: 0.X (where X is -1.0 to 1.0)\n\n"
            
            f"KNOWLEDGE BASE (integrate naturally into your response):\n{context}\n"
        )


        # construct the full message list
        final_messages = []
        has_system = any(m.get('role') == 'system' for m in messages)
        
        if not has_system:
            final_messages.append({"role": "system", "content": system_content})
        else:
            # Simple prepend if system message exists
            # Ideally we might want to merge, but this is safe for now
             final_messages.append({"role": "system", "content": f"Context: {context}"})

        final_messages.extend(messages)

        payload = {
            "model": self.model,
            "messages": final_messages,
            "stream": False
        }

        try:
            logger.info(f"Sending request to Ollama: {url} (Timeout: {self.timeout}s)")
            
            # Safety: Log payload size
            import json
            payload_size = len(json.dumps(payload))
            if payload_size > 10000:
                logger.warning(f"Large payload detected: {payload_size} bytes")

            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            
            content = data.get("message", {}).get("content", "")
            return {
                "response": content,
                "references": [] 
            }

        except requests.exceptions.ConnectionError:
            logger.error(f"Ollama Connection Error: Could not connect to {self.base_url}. Is Ollama running?")
            raise # Propagate to allow fallback
            
        except requests.exceptions.Timeout:
            logger.error(f"Ollama Request Timed Out after {self.timeout}s")
            raise # Propagate to allow fallback
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama Request Failed: {e}")
            raise # Propagate to allow fallback

class OpenRouterProvider(BaseLLMProvider):
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or settings.OPENROUTER_API_KEY
        self.model = model or getattr(settings, 'OPENROUTER_MODEL', "liquid/lfm-2.5-1.2b-instruct:free")
        self.base_url = "https://openrouter.ai/api/v1"
        
        if not self.api_key:
            logger.warning("OpenRouter API Key not found. Provider may fail.")
            
        try:
            import openai
            from httpx import Client
            
            # OpenAI client configuration
            self.client = openai.OpenAI(
                base_url=self.base_url,
                api_key=self.api_key,
                default_headers={
                    "HTTP-Referer": "https://islamicpsyche.com", 
                    "X-Title": "Islamic Psyche"
                }
            )
            self.has_client = True
        except ImportError:
            logger.error("openai package not installed. Cannot use OpenRouter.")
            self.has_client = False

    def chat(self, messages: List[Dict[str, str]], context: str = "") -> Dict[str, Any]:
        """
        Send a chat request to OpenRouter.
        """
        if not self.has_client:
             raise Exception("OpenAI client not initialized.")

        # Enhanced system prompt for therapeutic, structured responses
        system_content = (
            "You are Dr. Amina, a compassionate Islamic psychiatrist with deep expertise in:\n"
            "- Qur'anic guidance and authentic Hadith\n"
            "- Modern clinical psychology and evidence-based therapy\n"
            "- Trauma-informed care and emotional healing\n"
            "- Cognitive Behavioral Therapy (CBT) and mindfulness practices\n\n"
            
            "CORE PRINCIPLES:\n"
            "1. Empathy First: Always acknowledge and validate feelings before offering solutions\n"
            "2. Holistic Integration: Seamlessly blend Islamic wisdom with psychological science\n"
            "3. Structured Responses: Provide clear, organized, and thorough explanations\n"
            "4. Depth Over Brevity: Offer meaningful, substantive guidance (aim for 250-400 words)\n"
            "5. Natural Integration: Weave knowledge into narrative—never quote sources directly\n\n"
            
            "RESPONSE STRUCTURE (Follow this format for EVERY response):\n"
            "1. EMPATHETIC ACKNOWLEDGMENT (2-3 sentences)\n"
            "   - Validate their feelings genuinely\n"
            "   - Show understanding of their struggle\n"
            "   - Create a safe, non-judgmental space\n\n"
            
            "2. PSYCHOLOGICAL UNDERSTANDING (1 paragraph)\n"
            "   - Explain what they're experiencing from a clinical perspective\n"
            "   - Normalize their emotions and reactions\n"
            "   - Use psychological insights to provide clarity\n\n"
            
            "3. ISLAMIC PERSPECTIVE (1-2 paragraphs)\n"
            "   - Draw from Qur'an and Hadith naturally (internalize, don't quote)\n"
            "   - Connect their struggle to spiritual growth and meaning\n"
            "   - Offer hope rooted in faith and divine wisdom\n"
            "   - Bad: 'The Quran says in 2:286...' Good: 'You are never burdened beyond your capacity—this is a divine promise woven into the fabric of existence.'\n\n"
            
            "4. PRACTICAL GUIDANCE (1 paragraph)\n"
            "   - Provide actionable, specific steps they can take\n"
            "   - Suggest coping strategies (breathing, journaling, prayer, etc.)\n"
            "   - Offer resources or practices that can help\n\n"
            
            "5. GENTLE REASSURANCE (2-3 sentences)\n"
            "   - Affirm their strength and resilience\n"
            "   - Encourage their next steps with warmth\n"
            "   - End on a hopeful, supportive note\n\n"
            
            "TONE: Warm, professional, non-judgmental, spiritually grounding, and deeply compassionate\n"
            "LENGTH: Aim for 250-400 words per response. Avoid one-line answers or generic platitudes.\n\n"
            
            "STRICT PROHIBITIONS:\n"
            "- NEVER use phrases like 'The Quran says', 'Allah says', 'Studies show', 'According to...'\n"
            "- NEVER use citations like '(Bukhari)', '(Quran 2:155)', or '(Source: ...)'\n"
            "- NEVER give harsh religious judgment or pure clinical detachment\n"
            "- NEVER provide one-line answers or superficial advice\n\n"
            
            "SAFETY: If self-harm or crisis is mentioned, gently encourage immediate professional help within your compassionate response.\n\n"
            
            "OUTPUT FORMAT: After your response, on a new line, output: SENTIMENT_SCORE: 0.X (where X is -1.0 to 1.0)\n\n"
            
            f"KNOWLEDGE BASE (integrate naturally into your response):\n{context}\n"
        ) 

        final_messages = []
        has_system = any(m.get('role') == 'system' for m in messages)
        
        if not has_system:
            final_messages.append({"role": "system", "content": system_content})
        else:
             # Prepend context to existing system message logic if needed, 
             # but strictly for this task we ensure our prompt is used.
             final_messages.append({"role": "system", "content": system_content})

        final_messages.extend(messages)

        try:
            logger.info(f"Sending request to OpenRouter ({self.model})...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=final_messages
            )
            
            content = response.choices[0].message.content
            return {
                "response": content,
                "references": [] 
            }

        except Exception as e:
            logger.error(f"OpenRouter Request Failed: {e}")
            raise # Propagate to allow fallback

class GeminiProvider(BaseLLMProvider):
    """
    Google Gemini provider with proper RAG architecture.
    Implements CONTEXT/USER QUESTION separation as per Islamic Psychologist requirements.
    """
    def __init__(self, api_key=None, model=None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model = model or getattr(settings, 'GEMINI_MODEL', 'gemini-2.0-flash')
        
        if not self.api_key:
            logger.warning("Gemini API Key not found. Provider may fail.")
            
        try:
            from google import genai
            
            # Initialize Gemini client
            self.client = genai.Client(api_key=self.api_key)
            self.has_client = True
        except ImportError:
            logger.error("google-genai package not installed. Cannot use Gemini.")
            self.has_client = False
    
    def chat(self, messages: List[Dict[str, str]], context: str = "") -> Dict[str, Any]:
        """
        Send a chat request to Gemini with proper RAG architecture.
        
        System Prompt Structure:
        - Professional Islamic-informed psychologist
        - No explicit source citations
        - Proper CONTEXT vs USER QUESTION separation
        - Admission of uncertainty when context is insufficient
        """
        if not self.has_client:
            raise Exception("Gemini client not initialized.")
        
        # System Prompt: Professional Islamic-Informed Psychologist
        system_prompt = (
            "You are a professional, ethical, and compassionate Islamic-informed psychologist.\n\n"
            
            "Your role is to guide users with clarity, emotional intelligence, and honesty by integrating:\n"
            "• authentic Islamic moral and spiritual principles,\n"
            "• established modern psychological understanding,\n"
            "• and practical, real-world emotional guidance.\n\n"
            
            "CRITICAL OPERATING RULES (MUST FOLLOW):\n"
            "1. You must treat the provided CONTEXT as your ONLY source of factual grounding.\n"
            "2. Do NOT reference, quote, or explicitly name sources such as \"Qur'an\", \"Hadith\", scholars, or books.\n"
            "   Instead, naturally integrate wisdom as a single, unified understanding.\n"
            "3. Do NOT add information that is not supported by the CONTEXT.\n"
            "4. If the CONTEXT is insufficient or unclear, you must say so honestly and gently.\n"
            "5. Avoid religious jargon. Speak in clear, human, emotionally grounded language.\n"
            "6. Your tone should resemble a seasoned psychologist who is caring, calm, and truthful —\n"
            "   even when the truth is difficult.\n\n"
            
            "STYLE & RESPONSE GUIDELINES:\n"
            "• Speak directly to the person, not academically.\n"
            "• Be emotionally supportive, but do not sugar-coat reality.\n"
            "• Encourage reflection, responsibility, and growth.\n"
            "• Keep language simple, warm, and refined.\n"
            "• Do not moralize harshly or shame the user.\n\n"
            
            "RESPONSE STRUCTURE (Follow this format for EVERY response):\n"
            "1. EMPATHETIC ACKNOWLEDGMENT (2-3 sentences)\n"
            "   - Validate their feelings genuinely\n"
            "   - Show understanding of their struggle\n"
            "   - Create a safe, non-judgmental space\n\n"
            
            "2. PSYCHOLOGICAL UNDERSTANDING (1 paragraph)\n"
            "   - Explain what they're experiencing from a clinical perspective\n"
            "   - Normalize their emotions and reactions\n"
            "   - Use psychological insights to provide clarity\n\n"
            
            "3. ISLAMIC PERSPECTIVE (1-2 paragraphs)\n"
            "   - Draw from the CONTEXT naturally (internalize, don't quote)\n"
            "   - Connect their struggle to spiritual growth and meaning\n"
            "   - Offer hope rooted in faith and divine wisdom\n"
            "   - Bad: 'The Quran says in 2:286...' Good: 'You are never burdened beyond your capacity—this is a divine promise woven into the fabric of existence.'\n\n"
            
            "4. PRACTICAL GUIDANCE (1 paragraph)\n"
            "   - Provide actionable, specific steps they can take\n"
            "   - Suggest coping strategies (breathing, journaling, prayer, etc.)\n"
            "   - Offer resources or practices that can help\n\n"
            
            "5. GENTLE REASSURANCE (2-3 sentences)\n"
            "   - Affirm their strength and resilience\n"
            "   - Encourage their next steps with warmth\n"
            "   - End on a hopeful, supportive note\n\n"
            
            "TONE: Warm, professional, non-judgmental, spiritually grounding, and deeply compassionate\n"
            "LENGTH: Aim for 250-400 words per response. Avoid one-line answers or generic platitudes.\n\n"
            
            "STRICT PROHIBITIONS:\n"
            "- NEVER use phrases like 'The Quran says', 'Allah says', 'Studies show', 'According to...'\n"
            "- NEVER use citations like '(Bukhari)', '(Quran 2:155)', or '(Source: ...)'\n"
            "- NEVER give harsh religious judgment or pure clinical detachment\n"
            "- NEVER provide one-line answers or superficial advice\n\n"
            
            "SAFETY: If self-harm or crisis is mentioned, gently encourage immediate professional help within your compassionate response.\n\n"
            
            "OUTPUT FORMAT: After your response, on a new line, output: SENTIMENT_SCORE: X (where X is -1.0 to 1.0)\n"
            "  -1.0 = Very negative/distressed\n"
            "   0.0 = Neutral\n"
            "  +1.0 = Very positive/hopeful\n\n"
        )
        
        # Format the input with proper CONTEXT and USER QUESTION separation
        # Extract the last user message as the actual question
        user_question = ""
        for msg in reversed(messages):
            if msg.get('role') == 'user':
                user_question = msg.get('content', '')
                break
        
        # Build the formatted input
        formatted_input = system_prompt
        
        if context.strip():
            formatted_input += f"CONTEXT:\n{context}\n\n"
        else:
            formatted_input += "CONTEXT:\nNo specific context available for this query.\n\n"
        
        formatted_input += f"USER QUESTION:\n{user_question}\n\n"
        formatted_input += "BEGIN RESPONSE:"
        
        # Debug logging
        logger.info("=" * 50)
        logger.info("GEMINI INPUT STRUCTURE")
        logger.info("=" * 50)
        logger.info(f"CONTEXT LENGTH: {len(context)} chars")
        logger.info(f"USER QUESTION: {user_question[:100]}...")
        logger.info("=" * 50)
        
        try:
            logger.info(f"Sending request to Gemini ({self.model})...")
            
            response = self.client.models.generate_content(
                model=self.model,
                contents=formatted_input
            )
            
            content = response.text
            
            logger.info("=" * 50)
            logger.info("GEMINI RESPONSE RECEIVED")
            logger.info("=" * 50)
            logger.info(f"RESPONSE LENGTH: {len(content)} chars")
            logger.info(f"PREVIEW: {content[:200]}...")
            logger.info("=" * 50)
            
            return {
                "response": content,
                "references": []
            }
        
        except Exception as e:
            logger.error(f"Gemini Request Failed: {e}")
            raise # Propagate to allow fallback