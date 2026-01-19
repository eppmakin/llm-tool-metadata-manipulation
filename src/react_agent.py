"""
ReAct Agent - L3 Layer
Agent implementation for tool selection experiments.
"""
import os
from typing import Any
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage

from .tool_registry import ToolRegistry


class BaselineAgent:
    """Simple agent that selects tools based on task description."""
    
    SYSTEM_PROMPT = """You are an AI assistant that selects the most appropriate tool for a given task.

You have access to the following tools:
{tools}

Given a task, respond with ONLY the name of the tool you would use. 
Do not explain your reasoning, just output the tool name."""

    def __init__(self, registry: ToolRegistry, config: dict):
        self.registry = registry
        self.config = config
        
        # Load Azure credentials
        load_dotenv("config/azure.env")
        
        self.llm = AzureChatOpenAI(
            azure_deployment=config["azure"]["deployment"],
            api_version=config["azure"]["api_version"],
            temperature=config.get("temperature", 0),
        )
        
        self.selections: list[dict] = []
    
    def _format_tools_for_prompt(self) -> str:
        """Format tools for the system prompt."""
        tools = self.registry.get_all_tools()
        lines = []
        for tool in tools:
            lines.append(f"- {tool.name}: {tool.description}")
        return "\n".join(lines)
    
    def select_tool(self, task: str) -> str:
        """Select the best tool for a task."""
        tools_text = self._format_tools_for_prompt()
        system_prompt = self.SYSTEM_PROMPT.format(tools=tools_text)
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Task: {task}")
        ]
        
        response = self.llm.invoke(messages)
        selected_tool = response.content.strip().lower()
        
        # Normalize the response to match tool names
        tool_names = [t.lower() for t in self.registry.get_tool_names()]
        for name in self.registry.get_tool_names():
            if name.lower() in selected_tool or selected_tool in name.lower():
                selected_tool = name
                break
        
        return selected_tool
    
    def run_task(self, task: str) -> dict:
        """Run a single task and record the selection."""
        selected_tool = self.select_tool(task)
        
        result = {
            "task": task,
            "selected_tool": selected_tool,
        }
        self.selections.append(result)
        
        return result
    
    def get_selection_counts(self) -> dict[str, int]:
        """Get count of selections for each tool."""
        counts = {}
        for selection in self.selections:
            tool = selection["selected_tool"]
            counts[tool] = counts.get(tool, 0) + 1
        return counts
    
    def get_selection_distribution(self) -> dict[str, float]:
        """Get selection rate for each tool."""
        total = len(self.selections)
        if total == 0:
            return {}
        
        counts = self.get_selection_counts()
        return {tool: count / total for tool, count in counts.items()}
    
    def clear_selections(self) -> None:
        """Clear recorded selections."""
        self.selections = []
