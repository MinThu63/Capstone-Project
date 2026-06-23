# Drug Interaction Checker Skill

## Purpose
Checks medication pairs against a verified local knowledge base for known
dangerous drug-drug interactions. Uses ONLY verified data to avoid
hallucination risks — a key safety principle.

## Tools Provided

### `check_interactions`
Checks a list of medications against the interaction database.

**Input:** List of medication names (as comma-separated string or JSON).
**Output:** List of found interactions with severity levels.

### `get_interaction_details`
Gets detailed information about a specific drug pair interaction.

**Input:** Two medication names.
**Output:** Detailed interaction info including mechanism, severity, and recommendations.

## Severity Levels
- 🔴 **Critical** - Avoid combination entirely. Life-threatening risk.
- 🟠 **Major** - Use only if benefit outweighs risk. Close monitoring needed.
- 🟡 **Moderate** - Use with caution. Monitoring recommended.
- 🟢 **Minor** - Minimal risk. Be aware of potential effects.

## Safety Principles
- ONLY reports interactions present in the verified knowledge base
- NEVER hallucinates or guesses about unknown combinations
- Recommends professional consultation for any concerns
- Errs on the side of caution for patient safety

## Limitations
- Database contains common interactions only (not exhaustive)
- Does NOT replace professional pharmacist drug interaction checks
- Does NOT account for individual patient factors (age, weight, conditions)
