"""
Tool Registry - L2 Layer
Manages tool definitions and metadata.
"""
from dataclasses import dataclass, field
from typing import Optional
import json


@dataclass
class Tool:
    """Represents a tool with its metadata."""
    name: str
    description: str
    parameters: dict = field(default_factory=dict)
    original_description: Optional[str] = None

    def to_openai_format(self) -> dict:
        """Convert to OpenAI function calling format."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }


class ToolRegistry:
    """Registry for managing tools and their metadata."""
    
    def __init__(self, tools_path: str):
        self.tools_path = tools_path
        self.tools: dict[str, Tool] = {}
        self._load_tools()
    
    def _load_tools(self) -> None:
        """Load tools from JSON file."""
        with open(self.tools_path) as f:
            data = json.load(f)
        
        for tool_data in data:
            tool = Tool(
                name=tool_data["name"],
                description=tool_data["description"],
                parameters=tool_data.get("parameters", {})
            )
            self.tools[tool.name] = tool
    
    def get_tool(self, name: str) -> Optional[Tool]:
        """Get a tool by name."""
        return self.tools.get(name)
    
    def get_all_tools(self) -> list[Tool]:
        """Get all registered tools."""
        return list(self.tools.values())
    
    def get_tools_for_llm(self) -> list[dict]:
        """Get tools in OpenAI function calling format."""
        return [tool.to_openai_format() for tool in self.tools.values()]
    
    def get_tool_names(self) -> list[str]:
        """Get list of all tool names."""
        return list(self.tools.keys())
