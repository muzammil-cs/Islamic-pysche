from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class ToolResult:
    content: str
    sources: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # helper to easily create a source dict
    @staticmethod
    def create_source(domain: str, reference: str, text: str = "") -> Dict[str, Any]:
        return {
            "source": domain,
            "topic": reference,
            "text_snippet": text[:100] + "..." if len(text) > 100 else text
        }

class BaseTool(ABC):
    name: str = "base_tool"
    description: str = "Base tool description"
    keywords: List[str] = []

    @abstractmethod
    async def execute(self, query: str) -> Optional[ToolResult]:
        """
        Execute the tool with the given query asynchronously.
        Returns a ToolResult if successful, or None/Empty result if not applicable or failed.
        """
        pass
