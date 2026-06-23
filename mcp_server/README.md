# MedMinder MCP Server

## Overview

This MCP (Model Context Protocol) server provides personal context tools for the MedMinder agent. It demonstrates Course Day 2 concepts — standardized tool interoperability where personal data stays local.

## Architecture

```
MedMinder Agent (MCP Client)
        │
        │ MCP Protocol (stdio transport)
        ▼
MedMinder MCP Server
        │
        │ Local file reads only
        ▼
data/user_preferences.json (on-device)
```

## Privacy Design

All personal data (meal schedules, preferences, health context) is:
- Stored locally in `data/user_preferences.json`
- Served ONLY via local MCP protocol
- Never transmitted to external APIs
- Never included in LLM prompts sent to cloud models

## Tools Provided

| Tool | Purpose |
|------|---------|
| `get_user_preferences` | Wake/sleep times, timezone, dietary restrictions |
| `get_meal_schedule` | Breakfast/lunch/dinner/snack times |
| `get_time_context` | Current date, time, day of week |

## Running the Server

```bash
# Standalone MCP server (for external MCP clients)
python -m mcp_server.server

# Or use the tools directly via the ADK agent (default mode)
# Tools are imported as regular Python functions in the agent
```

## Configuration

Edit `data/user_preferences.json` to customize your schedule:

```json
{
  "wake_time": "6:30 AM",
  "sleep_time": "10:30 PM",
  "breakfast_time": "7:30 AM",
  "lunch_time": "12:30 PM",
  "dinner_time": "6:30 PM"
}
```
