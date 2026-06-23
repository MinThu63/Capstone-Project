"""
Context Agent (MCP Client)
==========================
KEY CONCEPT: MCP Server integration (Course Day 2).
This agent connects to the MedMinder MCP server to retrieve user
preferences and contextual data. Demonstrates the Model Context Protocol
as an interoperability layer for personal data that stays local.

The MCP server provides tools for:
- Getting user preferences (meal times, wake/sleep schedule)
- Getting current time context
- Getting dietary restrictions

This keeps personal data on-device, accessed via standardized protocol.
"""

from google.adk.agents import Agent

from mcp_server.tools import (
    get_user_preferences,
    get_meal_schedule,
    get_time_context,
)


# AGENT: Context Agent - MCP client for personal data access
# KEY CONCEPT: MCP (Course Day 2) - personal data stays local,
# accessed via standardized Model Context Protocol interface
context_agent = Agent(
    name="context_agent",
    model="gemini-2.0-flash",
    description=(
        "Retrieves user preferences and contextual information via MCP tools. "
        "Provides meal schedules, time context, and user preferences to other agents. "
        "Delegate to this agent when personal context is needed for scheduling."
    ),
    instruction="""You are the Context Agent within MedMinder.

Your ONLY tasks are to retrieve user context information using MCP tools:
1. 'get_user_preferences' - Get user's general preferences (wake time, sleep time, etc.)
2. 'get_meal_schedule' - Get the user's typical meal times
3. 'get_time_context' - Get current date, time, and relevant context

When called, gather the relevant context and return it in a structured format
that other agents can use for scheduling decisions.

You do NOT make scheduling decisions yourself - you only provide data.
""",
    tools=[get_user_preferences, get_meal_schedule, get_time_context],
)
