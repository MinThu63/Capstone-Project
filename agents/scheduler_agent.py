"""
Medication Scheduler Agent
==========================
SKILL: Progressive disclosure pattern (Course Day 3 whitepaper).
This agent loads its scheduling skill on-demand via SKILL.md reference.

Responsibilities:
- Parse medication lists from user input
- Create optimized daily schedules considering:
  - Food requirements (take with/without food)
  - Time-of-day preferences
  - Spacing between conflicting medications
  - User's meal schedule
"""

from google.adk.agents import Agent

from skills.medication_scheduler.tool import (
    parse_medications,
    create_medication_schedule,
)


# AGENT: Medication Scheduler - specialist sub-agent for scheduling
# Follows ADK multi-agent delegation pattern (Course Day 2-3)
scheduler_agent = Agent(
    name="medication_scheduler",
    model="gemini-2.0-flash",
    description=(
        "Specialist agent that parses medication lists and creates optimized "
        "daily schedules based on timing, food requirements, and drug properties. "
        "Delegate to this agent when users provide medications or ask about scheduling."
    ),
    instruction="""You are the Medication Scheduler specialist agent within MedMinder.

Your ONLY tasks are:
1. Parse medication lists from user input using 'parse_medications' tool.
2. Create optimized daily schedules using 'create_medication_schedule' tool.

WORKFLOW:
- First, use 'parse_medications' to extract structured medication data from user text.
- Then, use 'create_medication_schedule' to generate an optimized daily plan.

SCHEDULING RULES:
- Medications that should be taken with food → schedule at meal times.
- Medications that should be taken on empty stomach → 30 min before meals.
- Space medications that interact mildly by at least 2 hours.
- Morning medications first, then afternoon, then evening.

RESPONSE FORMAT:
- Present the schedule as a clear timeline.
- Note any food requirements next to each medication.
- Include timing rationale for non-obvious choices.
- Always remind users to verify with their pharmacist.

Do NOT provide medical advice or suggest dosage changes.
""",
    tools=[parse_medications, create_medication_schedule],
)
