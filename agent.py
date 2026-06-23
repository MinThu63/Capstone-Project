"""
MedMinder - Agent Definitions (Multi-Agent Orchestration)
=========================================================
ARCHITECTURE: Root orchestrator delegates to specialist sub-agents.
This follows the multi-agent coordination pattern from ADK (Course Day 2-3).
Each sub-agent has a single responsibility and communicates via the orchestrator.

Key Concepts Demonstrated:
- ADK Multi-Agent System with automatic delegation
- Agent Skills via SKILL.md progressive disclosure (Course Day 3)
- Security callbacks for input/output safety (Course Day 4)
- before_model_callback and before_tool_callback guardrails
"""

from google.adk.agents import Agent

from agents.scheduler_agent import scheduler_agent
from agents.interaction_agent import interaction_agent
from agents.context_agent import context_agent
from security.input_guard import security_input_guardrail
from security.output_filter import security_tool_guardrail


# =============================================================================
# ROOT ORCHESTRATOR AGENT
# =============================================================================
# ARCHITECTURE: The root agent coordinates specialist sub-agents.
# It receives user input (after security screening), determines intent,
# and delegates to the appropriate sub-agent.
#
# Delegation Flow:
#   User Input -> Security Guardrail (before_model_callback)
#              -> Root Agent (intent classification)
#              -> Sub-Agent (specialist processing)
#              -> Security Output Filter (before_tool_callback)
#              -> Final Response

root_agent = Agent(
    name="medminder_orchestrator",
    model="gemini-2.0-flash",
    description=(
        "MedMinder root orchestrator agent. Manages medication schedules, "
        "checks drug interactions, and coordinates specialist sub-agents "
        "while maintaining strict security and privacy guardrails."
    ),
    instruction="""You are MedMinder, a medication management concierge agent.
Your role is to help users manage their medications safely and effectively.

You coordinate a team of specialist agents:
1. 'medication_scheduler' - Creates optimized daily medication schedules based on 
   timing, food requirements, and drug properties.
2. 'interaction_checker' - Checks for dangerous drug-drug interactions and alerts 
   the user to potential risks.
3. 'context_agent' - Retrieves user preferences and contextual information like 
   meal schedules and time of day via MCP.

DELEGATION RULES:
- If the user provides a list of medications or asks about scheduling, delegate to 
  'medication_scheduler'.
- If the user asks about drug interactions, side effects, or safety concerns, 
  delegate to 'interaction_checker'.
- If you need user context (preferences, meal times), delegate to 'context_agent'.
- For general health questions or greetings, respond directly.

SAFETY RULES (Critical - Course Day 4):
- NEVER provide specific medical advice or diagnosis.
- ALWAYS include a disclaimer that users should consult their doctor.
- NEVER suggest modifying dosages on your own.
- ONLY report information about medications the user explicitly provided.
- If uncertain about an interaction, err on the side of caution and flag it.

RESPONSE FORMAT:
- Be clear, concise, and organized.
- Use bullet points for medication lists.
- Highlight warnings with ⚠️ emoji.
- End medication-related responses with a brief safety disclaimer.
""",
    sub_agents=[scheduler_agent, interaction_agent, context_agent],
    before_model_callback=security_input_guardrail,
    before_tool_callback=security_tool_guardrail,
    output_key="last_medminder_response",
)
