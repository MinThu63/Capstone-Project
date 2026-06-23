"""
MedMinder Agent Skills
======================
SKILL: Progressive disclosure pattern (Course Day 3 whitepaper).

Skills are self-contained capability modules, each with:
- SKILL.md: Describes the skill's purpose, inputs, outputs (loaded first)
- tool.py: Implementation code (loaded on-demand when skill is activated)

This pattern keeps the agent's context window efficient by only loading
execution details and tools when they are actually needed.
"""
