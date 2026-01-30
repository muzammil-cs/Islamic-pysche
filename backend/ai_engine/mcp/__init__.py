from .base import BaseTool, ToolResult
from .registry import MCPRegistry
from .client import MCPClient
from .tools.quran import QuranTool
from .tools.cbt import CBTTool
from .tools.hadith import HadithTool
from .tools.wellness import WellnessTool

# Auto-register default tools on import
registry = MCPRegistry()
registry.register(QuranTool())
registry.register(CBTTool())
registry.register(HadithTool())
registry.register(WellnessTool())
