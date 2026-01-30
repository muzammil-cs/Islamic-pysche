import logging
import asyncio
from typing import List
from django.conf import settings
from .registry import MCPRegistry
from .base import ToolResult

logger = logging.getLogger(__name__)

class MCPClient:
    def __init__(self):
        self.registry = MCPRegistry()

    async def get_context(self, query: str) -> List[ToolResult]:
        """
        Query all relevant tools concurrently and return a list of ToolResults.
        """
        # Ensure feature flag is on (default to False if not set)
        if not getattr(settings, 'ENABLE_MCP_TOOLS', False):
            return []

        tools = self.registry.get_all_tools()
        tasks = []
        
        # Filter relevant tools
        active_tools = []
        for tool in tools:
            # Basic keyword routing
            if hasattr(tool, 'keywords') and tool.keywords:
                if not any(k in query.lower() for k in tool.keywords):
                    continue
            active_tools.append(tool)

        if not active_tools:
            return []

        # Execute concurrently
        async def safe_execute(tool):
            try:
                # Assuming all execute methods are async now
                return await tool.execute(query)
            except Exception as e:
                logger.error(f"Error executing MCP tool {tool.name}: {e}")
                return None

        results = await asyncio.gather(*(safe_execute(t) for t in active_tools))
        
        # Filter None results
        return [r for r in results if r is not None]
