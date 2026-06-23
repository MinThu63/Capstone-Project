"""
MCP Server Tools - Local Personal Data Access
==============================================
KEY CONCEPT: MCP (Course Day 2) - Model Context Protocol.

These tools simulate an MCP server interface providing personal context
data that stays local. In a full deployment, these would be served via
a proper MCP server process (see server.py). For the ADK agent integration,
they are provided as standard Python tool functions.

Privacy Architecture:
- Personal data (meal times, wake schedule, preferences) stays on-device
- Accessed via standardized MCP tool interface
- No personal data leaves the user's environment
- Demonstrates the MCP "personal data stays local" pattern from Course Day 2
"""

import json
import os
from datetime import datetime
from typing import Optional


# --- Local User Data Store ---
# In production, this reads from a local encrypted file or secure vault.
# For demonstration, we use a JSON file in the data/ directory.
DEFAULT_USER_PREFERENCES = {
    "wake_time": "6:30 AM",
    "sleep_time": "10:30 PM",
    "breakfast_time": "7:30 AM",
    "lunch_time": "12:30 PM",
    "dinner_time": "6:30 PM",
    "snack_time": "3:00 PM",
    "timezone": "America/New_York",
    "dietary_restrictions": ["none"],
    "preferred_pharmacy": "Local pharmacy",
    "emergency_contact": "Not set",
    "doctor_name": "Not set",
}


def _load_user_preferences() -> dict:
    """Load user preferences from local data file."""
    prefs_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "data",
        "user_preferences.json",
    )
    try:
        with open(prefs_path, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_USER_PREFERENCES


def get_user_preferences() -> dict:
    """Retrieves user preferences from local storage via MCP interface.

    Provides access to personal scheduling preferences stored locally.
    This data NEVER leaves the user's device — it's served through
    the MCP protocol for on-device agent consumption only.

    Returns:
        dict: User preferences including:
            - wake_time: When user typically wakes up
            - sleep_time: When user typically goes to sleep
            - timezone: User's local timezone
            - dietary_restrictions: Any food restrictions
            - preferred_pharmacy: Local pharmacy info
    """
    print("  [MCP] get_user_preferences called - reading local data")
    
    preferences = _load_user_preferences()
    
    return {
        "status": "success",
        "source": "local_mcp_server",
        "privacy_note": "All data served from local storage. Nothing sent externally.",
        "preferences": {
            "wake_time": preferences.get("wake_time", "6:30 AM"),
            "sleep_time": preferences.get("sleep_time", "10:30 PM"),
            "timezone": preferences.get("timezone", "America/New_York"),
            "dietary_restrictions": preferences.get("dietary_restrictions", []),
            "preferred_pharmacy": preferences.get("preferred_pharmacy", "Not set"),
        },
    }


def get_meal_schedule() -> dict:
    """Retrieves user's typical meal schedule from local storage via MCP.

    Provides meal timing data for medication scheduling optimization.
    Medications that should be taken with food will be aligned to these times.
    
    Returns:
        dict: Meal schedule with times and notes:
            - breakfast: time and typical meal notes
            - lunch: time and typical meal notes
            - dinner: time and typical meal notes
            - snacks: time and notes
    """
    print("  [MCP] get_meal_schedule called - reading local data")
    
    preferences = _load_user_preferences()
    
    return {
        "status": "success",
        "source": "local_mcp_server",
        "privacy_note": "Meal data served from local storage only.",
        "meal_schedule": {
            "breakfast": {
                "time": preferences.get("breakfast_time", "7:30 AM"),
                "notes": "First meal of the day. Good time for 'take with food' medications.",
            },
            "lunch": {
                "time": preferences.get("lunch_time", "12:30 PM"),
                "notes": "Midday meal. Space medications 2+ hours from breakfast meds if needed.",
            },
            "dinner": {
                "time": preferences.get("dinner_time", "6:30 PM"),
                "notes": "Evening meal. Avoid heavy interactions with bedtime medications.",
            },
            "snack": {
                "time": preferences.get("snack_time", "3:00 PM"),
                "notes": "Optional. Can be used for afternoon medications that need food.",
            },
        },
        "fasting_windows": {
            "overnight": f"{preferences.get('dinner_time', '6:30 PM')} - {preferences.get('breakfast_time', '7:30 AM')}",
            "pre_breakfast": f"{preferences.get('wake_time', '6:30 AM')} - {preferences.get('breakfast_time', '7:30 AM')}",
        },
    }


def get_time_context() -> dict:
    """Provides current date/time context via MCP interface.

    Returns temporal context for the scheduling agent to make
    time-aware decisions (e.g., "next dose" calculations).

    Returns:
        dict: Current time context:
            - current_time: formatted current time
            - current_date: formatted current date
            - day_of_week: current day name
            - time_of_day: morning/afternoon/evening/night classification
    """
    print("  [MCP] get_time_context called")
    
    now = datetime.now()
    
    # Classify time of day
    hour = now.hour
    if 5 <= hour < 12:
        time_of_day = "morning"
    elif 12 <= hour < 17:
        time_of_day = "afternoon"
    elif 17 <= hour < 21:
        time_of_day = "evening"
    else:
        time_of_day = "night"
    
    return {
        "status": "success",
        "source": "local_mcp_server",
        "context": {
            "current_time": now.strftime("%I:%M %p"),
            "current_date": now.strftime("%B %d, %Y"),
            "day_of_week": now.strftime("%A"),
            "time_of_day": time_of_day,
            "hour_24": hour,
            "is_weekend": now.weekday() >= 5,
        },
    }
