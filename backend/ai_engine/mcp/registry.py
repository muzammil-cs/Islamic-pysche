from typing import Dict, List, Type
from .base import BaseTool

class MCPRegistry:
    _instance = None
    _tools: Dict[str, BaseTool] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MCPRegistry, cls).__new__(cls)
            cls._tools = {}
        return cls._instance

    @classmethod
    def register(cls, tool: BaseTool):
        """Register a tool instance."""
        cls._tools[tool.name] = tool

    @classmethod
    def get_tool(cls, name: str) -> BaseTool:
        return cls._tools.get(name)

    @classmethod
    def get_all_tools(cls) -> List[BaseTool]:
        return list(cls._tools.values())
