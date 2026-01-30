import httpx
import logging
from typing import Optional
from ..base import BaseTool, ToolResult

logger = logging.getLogger(__name__)

class HadithTool(BaseTool):
    name = "hadith_lookup"
    description = "Search for Hadith references (Bukhari/Muslim)."
    keywords = ["hadith", "bukhari", "muslim", "prophet", "sunnah", "saying", "tradition", "anger", "patience", "charity"]

    async def execute(self, query: str) -> Optional[ToolResult]:
        """
        Fetch Hadith using api.hadith.gading.dev (Wrapper for Bukhari).
        """
        try:
            # Flexible Topic Mapping
            topic_map = {
                "anger": 6116,
                "patience": 5641,
                "prayer": 8,
                "charity": 24,
                "knowledge": 3,
                "faith": 2
            }
            
            target_hadith_num = 1
            selected_topic = "general"
            
            for k, v in topic_map.items():
                if k in query.lower():
                    selected_topic = k
                    target_hadith_num = v
                    break
            
            if selected_topic == "general" and "hadith" not in query.lower():
                # Only execute if explicit topic match or "hadith" keyword present
                return None

            # Using api.hadith.gading.dev
            url = f"https://api.hadith.gading.dev/books/bukhari/{target_hadith_num}"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
            
            if response.status_code != 200:
                logger.warning(f"Hadith API failed: {response.status_code}")
                return None
            
            data = response.json()
            # Expecting: {"data": {"contents": "...", "number": 1, ...}}
            
            h_data = data.get("data")
            if not h_data:
                return None
                
            text = h_data.get("contents")
            if not text:
                return None
            
            # Ensure text is string (handle potential list/dict mess if API changes)
            if not isinstance(text, str):
                text = str(text)

            ref = f"Sahih Bukhari {target_hadith_num}"
            
            source_obj = {
                "domain": "hadith",
                "reference": ref,
                "text": text,
                "source_type": "api",
                "source": "hadith.gading.dev",
                "topic": selected_topic,
                "text_snippet": text[:100] + "..."
            }

            return ToolResult(
                content=f"\"{text}\" - {ref}",
                sources=[source_obj],
                metadata={"api": "hadith.gading.dev"}
            )
            
        except Exception as e:
            logger.error(f"HadithTool Error: {e}")
            return None
