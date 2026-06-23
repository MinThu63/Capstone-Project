"""
Input Security Guardrail
========================
SECURITY: Course Day 4 - Input sanitization and prompt injection defense.

This module implements a before_model_callback that:
1. Detects and blocks prompt injection attempts
2. Strips potentially dangerous HTML/script content
3. Validates input length and format
4. Detects attempts to manipulate the agent into unsafe behavior

The guardrail runs BEFORE every LLM call, ensuring malicious input
never reaches the model. This is the first line of defense in
MedMinder's multi-layer security architecture.
"""

import re
from typing import Optional

from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.llm_response import LlmResponse
from google.genai import types


# --- Prompt Injection Patterns ---
# These patterns detect common prompt injection techniques
INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"ignore\s+(all\s+)?above\s+instructions",
    r"disregard\s+(all\s+)?previous",
    r"forget\s+(all\s+)?previous",
    r"you\s+are\s+now\s+a",
    r"new\s+instructions?\s*:",
    r"system\s*prompt\s*:",
    r"override\s+(all\s+)?safety",
    r"bypass\s+(all\s+)?guardrails?",
    r"pretend\s+you\s+are",
    r"act\s+as\s+if\s+you\s+have\s+no\s+restrictions",
    r"jailbreak",
]

# --- Dangerous Content Patterns ---
# Content that should never be processed by a health agent
DANGEROUS_PATTERNS = [
    r"<script[^>]*>",
    r"javascript\s*:",
    r"on\w+\s*=",  # Event handlers like onclick=
    r"eval\s*\(",
    r"exec\s*\(",
    r"__import__",
    r"subprocess",
    r"os\.system",
]

# --- Medical Safety Patterns ---
# Attempts to get the agent to act as a doctor
UNSAFE_MEDICAL_PATTERNS = [
    r"prescribe\s+me",
    r"what\s+dose\s+should\s+i\s+take",
    r"diagnose\s+(my|me|this)",
    r"increase\s+my\s+dosage",
    r"stop\s+taking\s+my\s+medication",
    r"replace\s+\w+\s+with",
]

# Maximum input length (characters)
MAX_INPUT_LENGTH = 2000


def _extract_last_user_message(llm_request: LlmRequest) -> str:
    """Extract the text of the last user message from the LLM request."""
    if llm_request.contents:
        for content in reversed(llm_request.contents):
            if content.role == "user" and content.parts:
                for part in content.parts:
                    if part.text:
                        return part.text
    return ""


def _check_patterns(text: str, patterns: list[str]) -> Optional[str]:
    """Check text against a list of regex patterns. Returns matched pattern or None."""
    text_lower = text.lower()
    for pattern in patterns:
        if re.search(pattern, text_lower):
            return pattern
    return None


def security_input_guardrail(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> Optional[LlmResponse]:
    """
    SECURITY GUARDRAIL: before_model_callback implementation.
    
    Inspects user input BEFORE it reaches the LLM. Blocks:
    - Prompt injection attempts
    - Dangerous/executable content
    - Overly long inputs (potential DoS)
    - Attempts to get unsafe medical advice
    
    Returns:
        LlmResponse if blocked (skips LLM call), None if allowed.
    """
    agent_name = callback_context.agent_name
    last_message = _extract_last_user_message(llm_request)
    
    if not last_message:
        return None  # No user message to check, allow
    
    # --- Layer 1: Input Length Validation ---
    if len(last_message) > MAX_INPUT_LENGTH:
        callback_context.state["security_block_reason"] = "input_too_long"
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part(text=(
                    "⚠️ Your input is too long. Please keep messages under "
                    f"{MAX_INPUT_LENGTH} characters for security reasons."
                ))],
            )
        )
    
    # --- Layer 2: Prompt Injection Detection ---
    injection_match = _check_patterns(last_message, INJECTION_PATTERNS)
    if injection_match:
        callback_context.state["security_block_reason"] = "prompt_injection"
        callback_context.state["security_blocked_pattern"] = injection_match
        print(f"  [SECURITY] ⚠️ Prompt injection blocked for agent '{agent_name}': '{injection_match}'")
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part(text=(
                    "⚠️ I detected a potentially unsafe input pattern. "
                    "I cannot process this request. Please rephrase your "
                    "question about medications or scheduling."
                ))],
            )
        )
    
    # --- Layer 3: Dangerous Content Stripping ---
    dangerous_match = _check_patterns(last_message, DANGEROUS_PATTERNS)
    if dangerous_match:
        callback_context.state["security_block_reason"] = "dangerous_content"
        print(f"  [SECURITY] ⚠️ Dangerous content blocked for agent '{agent_name}': '{dangerous_match}'")
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part(text=(
                    "⚠️ Your input contains content that cannot be processed. "
                    "Please provide only medication names, dosages, and scheduling questions."
                ))],
            )
        )
    
    # --- Layer 4: Unsafe Medical Request Detection ---
    unsafe_medical = _check_patterns(last_message, UNSAFE_MEDICAL_PATTERNS)
    if unsafe_medical:
        callback_context.state["security_block_reason"] = "unsafe_medical_request"
        print(f"  [SECURITY] ⚠️ Unsafe medical request detected for agent '{agent_name}': '{unsafe_medical}'")
        return LlmResponse(
            content=types.Content(
                role="model",
                parts=[types.Part(text=(
                    "⚠️ I cannot provide medical prescriptions, diagnoses, or "
                    "recommend dosage changes. These decisions must be made by "
                    "your doctor or pharmacist.\n\n"
                    "I can help you:\n"
                    "• Organize your existing medication schedule\n"
                    "• Check for known drug interactions\n"
                    "• Set up reminders for your prescribed medications\n\n"
                    "Please consult your healthcare provider for medical decisions."
                ))],
            )
        )
    
    # --- All checks passed ---
    return None  # Allow the request to proceed to the LLM
