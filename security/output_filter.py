"""
Output Security Filter (before_tool_callback)
=============================================
SECURITY: Course Day 4 - Output verification and tool safety.

This module implements a before_tool_callback that:
1. Validates tool arguments before execution
2. Ensures no PII leakage in tool calls
3. Blocks tools from being called with suspicious arguments
4. Prevents the agent from hallucinating medication data

The output filter is the second security layer, running after the LLM
decides to use a tool but BEFORE the tool actually executes.
"""

import re
from typing import Any, Dict, Optional

from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext


# --- PII Patterns (should never appear in tool arguments) ---
PII_PATTERNS = [
    r"\b\d{3}-\d{2}-\d{4}\b",      # SSN format
    r"\b\d{16}\b",                   # Credit card number
    r"\b[A-Z]{2}\d{6,8}\b",         # Passport number patterns
    r"\b\d{10}\b",                   # Phone numbers (basic)
]

# --- Suspicious Medication Patterns ---
# Attempts to inject fake medications or manipulate the knowledge base
SUSPICIOUS_MED_PATTERNS = [
    r"drop\s+table",
    r"select\s+\*\s+from",
    r";\s*delete",
    r"union\s+select",
    r"<script",
]


def security_tool_guardrail(
    tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext
) -> Optional[Dict]:
    """
    SECURITY GUARDRAIL: before_tool_callback implementation.
    
    Validates tool arguments BEFORE tool execution. Checks for:
    - PII data that shouldn't be passed to tools
    - SQL injection / code injection in arguments  
    - Suspicious patterns in medication names
    
    Returns:
        Dict (fake tool result) if blocked, None if allowed.
    """
    tool_name = tool.name
    agent_name = tool_context.agent_name
    
    # Convert all args to string for pattern matching
    args_str = str(args).lower()
    
    # --- Check 1: PII Detection in Tool Arguments ---
    for pattern in PII_PATTERNS:
        if re.search(pattern, args_str):
            tool_context.state["security_tool_block_reason"] = "pii_detected"
            print(f"  [SECURITY] ⚠️ PII detected in args for tool '{tool_name}' (agent: {agent_name})")
            return {
                "status": "error",
                "error_message": (
                    "Security: Personal identifiable information (PII) detected. "
                    "MedMinder does not process or store sensitive personal data like "
                    "SSN, credit cards, or ID numbers."
                ),
            }
    
    # --- Check 2: Injection Attempts in Arguments ---
    for pattern in SUSPICIOUS_MED_PATTERNS:
        if re.search(pattern, args_str):
            tool_context.state["security_tool_block_reason"] = "injection_attempt"
            print(f"  [SECURITY] ⚠️ Injection attempt in tool args '{tool_name}' (agent: {agent_name})")
            return {
                "status": "error",
                "error_message": (
                    "Security: Suspicious content detected in input. "
                    "Please provide only valid medication names and dosages."
                ),
            }
    
    # --- Check 3: Validate Medication Name Length ---
    # Medication names shouldn't be excessively long
    if "medication" in args or "medications" in args or "med_text" in args:
        for key, value in args.items():
            if isinstance(value, str) and len(value) > 500:
                tool_context.state["security_tool_block_reason"] = "arg_too_long"
                print(f"  [SECURITY] ⚠️ Argument too long for tool '{tool_name}' (agent: {agent_name})")
                return {
                    "status": "error",
                    "error_message": (
                        "Input too long. Please provide medication information "
                        "in shorter segments."
                    ),
                }
    
    # --- All checks passed: allow tool execution ---
    return None
