"""
MedMinder Security Layer
========================
SECURITY: Multi-layer defense (Course Day 4 - "7-pillar architecture")

Layer 1: Input sanitization (blocks injection, strips dangerous patterns)
Layer 2: PII detection (health data never leaves the local environment)
Layer 3: Output verification (prevents hallucinated medical modifications)

This module implements security guardrails as ADK callbacks,
ensuring they run automatically on every agent interaction.
"""
