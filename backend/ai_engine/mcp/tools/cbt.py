import json
import os
import logging
from typing import Optional, List
from django.conf import settings
from ..base import BaseTool, ToolResult

logger = logging.getLogger(__name__)

class CBTTool(BaseTool):
    name = "cbt_exercises"
    description = "Provides CBT techniques for stress and anxiety using a curated knowledge base."
    keywords = ["cbt", "stress", "anxiety", "worry", "panic", "grounding", "breathe", "breathing", "sad", "relax"]

    def __init__(self):
        # Load KB on init
        self.kb_path = os.path.join(settings.BASE_DIR, 'ai_engine/mcp/data/cbt_kb.json')
        self.kb = []
        try:
            if os.path.exists(self.kb_path):
                with open(self.kb_path, 'r') as f:
                    self.kb = json.load(f)
            else:
                logger.warning(f"CBT KB not found at {self.kb_path}")
        except Exception as e:
            logger.error(f"Error loading CBT KB: {e}")

    async def execute(self, query: str) -> Optional[ToolResult]:
        """
        Search local JSON Knowledge Base.
        """
        if not self.kb:
            return None

        query_lower = query.lower()
        best_match = None
        max_score = 0
        
        # Simple scoring mechanism
        for item in self.kb:
            score = 0
            # Check keywords
            for kw in item.get('keywords', []):
                if kw in query_lower:
                    score += 2
            # Check title
            if item.get('title', '').lower() in query_lower:
                score += 3
            
            if score > max_score:
                max_score = score
                best_match = item
        
        if max_score > 0 and best_match:
            # Structuring
            return ToolResult(
                content=f"Suggested Strategy: {best_match['title']}\n{best_match['content']}",
                sources=[{
                    "domain": "cbt_resources",
                    "reference": best_match['title'],
                    "text": best_match['content'],
                    "source_type": "static_kb",
                    "source": "cbt_kb",
                    "topic": best_match['title'],
                    "text_snippet": best_match['content'][:100] + "..."
                }],
                metadata={"match_score": max_score}
            )
            
        return None
