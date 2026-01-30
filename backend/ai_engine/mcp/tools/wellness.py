import httpx
import logging
from typing import Optional, List
from ..base import BaseTool, ToolResult

logger = logging.getLogger(__name__)

class WellnessTool(BaseTool):
    name = "wellness_guide"
    description = "Provides general health and wellness tips from Health.gov."
    keywords = ["sleep", "diet", "food", "health", "exercise", "tired", "depression", "wellness", "activity", "nutrition"]

    async def execute(self, query: str) -> Optional[ToolResult]:
        """
        Fetch wellness tips from MyHealthfinder API (health.gov).
        """
        try:
            # Map query to Health.gov specific keywords
            # API supports: sleep, nutrition, physical activity, etc.
            # We map to 'sleep' or 'nutrition' or 'activity'
            
            target_keyword = None
            q_lower = query.lower()
            
            if "sleep" in q_lower: target_keyword = "sleep"
            elif any(x in q_lower for x in ["diet", "food", "eat", "nutrition"]): target_keyword = "nutrition"
            elif any(x in q_lower for x in ["exercise", "activity", "walk", "gym"]): target_keyword = "activity"
            elif "health" in q_lower: target_keyword = "health"
            
            # If we simply can't find a strong keyword, we might skip to avoid noise
            if not target_keyword:
                return None

            url = f"https://health.gov/myhealthfinder/api/v3/topicsearch.json"
            params = {"lang": "en", "keyword": target_keyword}
            
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
                response = await client.get(url, params=params)
            
            if response.status_code != 200:
                logger.warning(f"Wellness API status: {response.status_code}")
                return None
            
            data = response.json()
            # Health.gov API structure is deeply nested:
            # Result -> Resources -> Resource (List or Dict)
            
            result_node = data.get("Result", {})
            resources_node = result_node.get("Resources", {})
            resource_list = resources_node.get("Resource", [])
            
            # Normalize to list
            if isinstance(resource_list, dict):
                resource_list = [resource_list]
            
            if not resource_list:
                return None
            
            # Pick the most relevant looking one (usually the first is best match)
            # Or filter by Title
            
            item = resource_list[0]
            title = item.get("Title", "Wellness Tip")
            url_ref = item.get("AccessibleVersion", "https://health.gov")
            
            # Sometimes parsing the 'Content' is hard (HTML). Link is safer.
            
            content_text = f"Health Tip: {title}\nFor full guidance, visit: {url_ref}"
            
            source_obj = {
                "domain": "wellness",
                "reference": title,
                "text": content_text,
                "source_type": "api",
                "source": "health.gov",
                "topic": target_keyword,
                "text_snippet": content_text
            }
            
            return ToolResult(
                content=content_text,
                sources=[source_obj],
                metadata={"api": "health.gov"}
            )

        except Exception as e:
            logger.error(f"WellnessTool Error: {e}")
            return None
