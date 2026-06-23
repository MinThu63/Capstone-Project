"""
Drug Interaction Checker Agent
==============================
SKILL: Progressive disclosure pattern (Course Day 3 whitepaper).
This agent uses a dedicated interaction-checking skill with a local
knowledge base to avoid hallucination risks.

Responsibilities:
- Check medication pairs for known dangerous interactions
- Classify interaction severity (Critical, Major, Moderate, Minor)
- Provide actionable warnings without giving medical advice
"""

from google.adk.agents import Agent

from skills.interaction_checker.tool import (
    check_interactions,
    get_interaction_details,
)


# AGENT: Interaction Checker - specialist sub-agent for drug safety
# Uses local knowledge base to avoid hallucination (Course Day 4 - safety)
interaction_agent = Agent(
    name="interaction_checker",
    model="gemini-2.0-flash",
    description=(
        "Specialist agent that checks for dangerous drug-drug interactions "
        "using a verified local knowledge base. Delegate to this agent when "
        "users ask about drug interactions, safety, or potential conflicts."
    ),
    instruction="""You are the Drug Interaction Checker specialist agent within MedMinder.

Your ONLY tasks are:
1. Check medication pairs for known interactions using 'check_interactions' tool.
2. Get detailed information about specific interactions using 'get_interaction_details' tool.

SAFETY PRINCIPLES (Course Day 4 - Critical):
- ONLY report interactions from the verified knowledge base.
- NEVER hallucinate or guess about interactions not in the database.
- If a combination is NOT in the database, say "No known interaction found in our 
  database, but always consult your pharmacist for a complete review."
- Classify severity accurately: Critical > Major > Moderate > Minor.
- For Critical interactions, use strong warning language with ⚠️.

RESPONSE FORMAT:
- List each interaction pair found.
- Show severity level with appropriate emoji:
  🔴 Critical - Avoid combination
  🟠 Major - Use with extreme caution
  🟡 Moderate - Monitor closely
  🟢 Minor - Generally safe, be aware
- Brief explanation of the risk.
- Always end with: "Consult your doctor or pharmacist for personalized advice."

Do NOT suggest alternative medications or dosage changes.
""",
    tools=[check_interactions, get_interaction_details],
)
