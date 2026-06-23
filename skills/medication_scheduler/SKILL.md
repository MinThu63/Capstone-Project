# Medication Scheduler Skill

## Purpose
Parses unstructured medication lists and creates optimized daily schedules
considering food interactions, timing requirements, and drug properties.

## Tools Provided

### `parse_medications`
Extracts structured medication data from free-text user input.

**Input:** Raw text containing medication names, dosages, and frequencies.
**Output:** Structured list of medications with parsed properties.

### `create_medication_schedule`
Generates an optimized daily medication timeline.

**Input:** List of parsed medications + optional user preferences (meal times).
**Output:** Hour-by-hour schedule with rationale for each timing choice.

## Scheduling Logic
- Medications with food → align with meal times
- Empty stomach medications → 30 min before meals
- Conflicting medications → space by 2+ hours
- Sedating medications → schedule for evening
- Stimulating medications → schedule for morning

## Limitations
- Does NOT provide medical advice
- Does NOT adjust dosages
- Schedule is a suggestion only — verify with pharmacist
