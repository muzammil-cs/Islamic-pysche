import httpx
import logging
from typing import Optional, List
from ..base import BaseTool, ToolResult

logger = logging.getLogger(__name__)

class QuranTool(BaseTool):
    name = "quran_lookup"
    description = "Search for Quranic verses based on keywords."
    keywords = ["quran", "allah", "verse", "ayah", "islam", "god", "meaning", "patience", "sabr", "sadness", "anxiety", "hope"]

    async def execute(self, query: str) -> Optional[ToolResult]:
        """
        Search for Quranic verses using live API.
        Primary: api.alquran.cloud (Search Endpoint)
        Secondary/Variant: User mentioned alquran-api.pages.dev, but that is a CDN. 
        We stick to api.alquran.cloud as it has a true 'search' endpoint: /v1/search/{keyword}/all/en.sahih
        """
        try:
            # Cleanup Query
            search_query = query.split()
            stop_words = ["search", "find", "get", "me", "verse", "about", "show", "give", "quran", "the", "in", "a", "an"]
            clean_terms = [w for w in search_query if w.lower() not in stop_words and len(w) > 3]
            
            if not clean_terms:
                return None
            term = clean_terms[0]
            
            url = f"http://api.alquran.cloud/v1/search/{term}/all/en.sahih"
            
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
            
            if response.status_code != 200:
                logger.warning(f"Quran API returned {response.status_code}")
                return None
                
            data = response.json()
            if data["code"] != 200 or not data["data"]["matches"]:
                return None
            
            # Take top 2 results
            matches = data["data"]["matches"][:2]
            
            sources = []
            content_parts = []
            
            for match in matches:
                surah = match["surah"]["englishName"]
                ayah_num = match["numberInSurah"]
                text = match["text"]
                ref = f"Quran {match['surah']['number']}:{ayah_num}"
                
                content_parts.append(f"\"{text}\" - {ref} ({surah})")
                
                sources.append({
                    "domain": "quran",
                    "reference": ref,
                    "text": text,
                    "source_type": "api",
                    "source": "alquran.cloud",
                    "topic": term,
                    "text_snippet": text[:100] + "..."
                })
            
            full_content = "Relevant Quranic Verses:\n" + "\n".join(content_parts)
            
            return ToolResult(
                content=full_content,
                sources=sources,
                metadata={"api": "alquran.cloud", "query": term}
            )

        except Exception as e:
            logger.error(f"QuranTool Error: {e}")
            return None
