"""
MedMinder MCP Server - Standalone Server Implementation
=======================================================
KEY CONCEPT: Model Context Protocol (Course Day 2 - Agent Tools & Interoperability).

This is the standalone MCP server that exposes personal data tools via the
Model Context Protocol. It demonstrates:
1. MCP server creation using the standard Python MCP SDK
2. Tool registration and documentation
3. Local data serving (privacy by design)

Run this server:
    python -m mcp_server.server

The server exposes the same tools available in tools.py but via the
proper MCP protocol transport (stdio), allowing any MCP-compatible
agent framework to consume them.

Architecture:
    Agent (MCP Client) <--MCP Protocol--> This Server <--Local--> User Data Files

This ensures personal health data NEVER leaves the user's machine.
The agent accesses it through the standardized MCP interface.
"""

import json
import os
import sys
from datetime import datetime

# Try to import MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import run_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    print("Note: MCP SDK not installed. Install with: pip install mcp")
    print("The MCP tools are still available as regular Python functions via tools.py")


# --- Local Data Loading ---
def _get_data_path(filename: str) -> str:
    """Get absolute path to a data file."""
    return os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        filename,
    )


def _load_preferences() -> dict:
    """Load user preferences from local JSON file."""
    try:
        with open(_get_data_path("user_preferences.json"), "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "wake_time": "6:30 AM",
            "sleep_time": "10:30 PM",
            "breakfast_time": "7:30 AM",
            "lunch_time": "12:30 PM",
            "dinner_time": "6:30 PM",
            "snack_time": "3:00 PM",
            "timezone": "America/New_York",
            "dietary_restrictions": ["none"],
        }


if MCP_AVAILABLE:
    # --- MCP Server Definition ---
    server = Server("medminder-context")

    @server.list_tools()
    async def list_tools():
        """Register available MCP tools."""
        return [
            Tool(
                name="get_user_preferences",
                description=(
                    "Retrieves user scheduling preferences (wake/sleep time, "
                    "timezone, dietary restrictions) from secure local storage."
                ),
                inputSchema={"type": "object", "properties": {}, "required": []},
            ),
            Tool(
                name="get_meal_schedule",
                description=(
                    "Retrieves user's typical meal times for medication scheduling. "
                    "Returns breakfast, lunch, dinner, and snack times."
                ),
                inputSchema={"type": "object", "properties": {}, "required": []},
            ),
            Tool(
                name="get_time_context",
                description=(
                    "Provides current date, time, and time-of-day context "
                    "for scheduling decisions."
                ),
                inputSchema={"type": "object", "properties": {}, "required": []},
            ),
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict):
        """Handle MCP tool calls."""
        if name == "get_user_preferences":
            prefs = _load_preferences()
            result = {
                "status": "success",
                "source": "mcp_server_local",
                "preferences": prefs,
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_meal_schedule":
            prefs = _load_preferences()
            result = {
                "status": "success",
                "source": "mcp_server_local",
                "meal_schedule": {
                    "breakfast": {"time": prefs.get("breakfast_time", "7:30 AM")},
                    "lunch": {"time": prefs.get("lunch_time", "12:30 PM")},
                    "dinner": {"time": prefs.get("dinner_time", "6:30 PM")},
                    "snack": {"time": prefs.get("snack_time", "3:00 PM")},
                },
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_time_context":
            now = datetime.now()
            hour = now.hour
            if 5 <= hour < 12:
                time_of_day = "morning"
            elif 12 <= hour < 17:
                time_of_day = "afternoon"
            elif 17 <= hour < 21:
                time_of_day = "evening"
            else:
                time_of_day = "night"
            
            result = {
                "status": "success",
                "source": "mcp_server_local",
                "context": {
                    "current_time": now.strftime("%I:%M %p"),
                    "current_date": now.strftime("%B %d, %Y"),
                    "day_of_week": now.strftime("%A"),
                    "time_of_day": time_of_day,
                },
            }
            return [TextContent(type="text", text=json.dumps(result, indent=2))]
        
        else:
            return [TextContent(type="text", text=f"Unknown tool: {name}")]

    async def main():
        """Run the MCP server via stdio transport."""
        print("Starting MedMinder MCP Server...", file=sys.stderr)
        print("Serving personal context data via MCP protocol.", file=sys.stderr)
        print("Privacy: All data served from local storage only.", file=sys.stderr)
        await run_server(server)

    if __name__ == "__main__":
        import asyncio
        asyncio.run(main())

else:
    # Fallback when MCP SDK is not available
    def main():
        print("MCP SDK not available. Tools are accessible via tools.py instead.")
        print("Install MCP SDK with: pip install mcp")
    
    if __name__ == "__main__":
        main()
