"""
MedMinder - Medication & Health Concierge Agent
================================================
Track: Concierge Agents
Key Concepts: ADK Multi-Agent | MCP Server | Agent Skills | Security | Deployability

A personal concierge agent that manages medication schedules, checks for dangerous
drug interactions, and keeps health data private and secure.

Architecture follows the orchestrator pattern from the ADK framework (Course Day 2-3),
with security as a first-class concern (Course Day 4) and skill-based progressive
disclosure (Course Day 3 whitepaper).

Usage:
    python main.py
    
    Or with ADK's built-in web UI:
    adk web .
"""

import asyncio
import os
import sys

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Verify API key is set
if not os.environ.get("GOOGLE_API_KEY"):
    print("ERROR: GOOGLE_API_KEY not found in environment.")
    print("Please copy .env.example to .env and add your Gemini API key.")
    print("  cp .env.example .env")
    sys.exit(1)

# Set ADK to use API key directly (not Vertex AI)
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agent import root_agent


# --- Application Constants ---
APP_NAME = "medminder"
USER_ID = "default_user"
SESSION_ID = "session_001"


async def call_agent(query: str, runner: Runner, user_id: str, session_id: str) -> str:
    """Send a query to the agent and return the final response text."""
    content = types.Content(role="user", parts=[types.Part(text=query)])
    
    final_response = ""
    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=content
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                final_response = event.content.parts[0].text
            elif event.actions and event.actions.escalate:
                final_response = f"Agent escalated: {event.error_message or 'Unknown error'}"
            break
    
    return final_response


async def main():
    """Main interactive loop for MedMinder."""
    print("=" * 60)
    print("  MedMinder - Medication & Health Concierge Agent")
    print("  Track: Concierge Agents")
    print("=" * 60)
    print()
    print("Welcome! I help you manage medication schedules safely.")
    print("I can:")
    print("  • Create optimized medication schedules")
    print("  • Check for dangerous drug interactions")
    print("  • Keep your health data private and secure")
    print()
    print("Type 'quit' or 'exit' to end the session.")
    print("Type 'demo' to run a demonstration with sample data.")
    print("-" * 60)
    
    # --- Setup Session & Runner ---
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
    )
    
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
    
    # --- Demo mode ---
    demo_queries = [
        "I take Metformin 500mg twice daily with meals, Lisinopril 10mg once in the morning, and Warfarin 5mg once in the evening.",
        "Can you check if there are any dangerous interactions between my medications?",
        "Create my daily medication schedule optimized for best effectiveness.",
    ]
    
    # --- Interactive Loop ---
    while True:
        try:
            user_input = input("\n🧑 You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nGoodbye! Stay healthy. 💊")
            break
        
        if not user_input:
            continue
        
        if user_input.lower() in ("quit", "exit", "q"):
            print("\nGoodbye! Stay healthy. 💊")
            break
        
        if user_input.lower() == "demo":
            print("\n--- Running Demo ---")
            for query in demo_queries:
                print(f"\n🧑 You: {query}")
                response = await call_agent(query, runner, USER_ID, SESSION_ID)
                print(f"\n🤖 MedMinder: {response}")
            print("\n--- Demo Complete ---")
            continue
        
        # Normal interaction
        response = await call_agent(user_input, runner, USER_ID, SESSION_ID)
        print(f"\n🤖 MedMinder: {response}")


if __name__ == "__main__":
    asyncio.run(main())
