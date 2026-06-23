"""
Medication Scheduler Skill - Tool Implementation
=================================================
SKILL: Course Day 3 - Agent Skills with progressive disclosure.
SKILL.md describes capabilities; this implementation is loaded on demand.

Tools:
- parse_medications: Extracts structured medication data from text
- create_medication_schedule: Creates optimized daily schedule
"""

import json
import re
from typing import Optional


# --- Known Medication Properties Database ---
# This simulates a knowledge base of medication timing requirements.
# In production, this would be a proper database or API.
MEDICATION_PROPERTIES = {
    "metformin": {
        "category": "diabetes",
        "take_with_food": True,
        "common_doses": ["500mg", "850mg", "1000mg"],
        "max_daily_doses": 3,
        "notes": "Take with meals to reduce GI side effects",
    },
    "lisinopril": {
        "category": "blood_pressure",
        "take_with_food": False,
        "common_doses": ["5mg", "10mg", "20mg", "40mg"],
        "max_daily_doses": 1,
        "notes": "Best taken at the same time each day, morning preferred",
    },
    "warfarin": {
        "category": "blood_thinner",
        "take_with_food": False,
        "common_doses": ["1mg", "2mg", "2.5mg", "5mg", "7.5mg", "10mg"],
        "max_daily_doses": 1,
        "notes": "Take at the same time daily, evening preferred. Maintain consistent vitamin K intake.",
    },
    "omeprazole": {
        "category": "acid_reflux",
        "take_with_food": False,
        "common_doses": ["20mg", "40mg"],
        "max_daily_doses": 2,
        "notes": "Take 30-60 minutes before meals on empty stomach",
        "timing": "before_meals",
    },
    "atorvastatin": {
        "category": "cholesterol",
        "take_with_food": False,
        "common_doses": ["10mg", "20mg", "40mg", "80mg"],
        "max_daily_doses": 1,
        "notes": "Can be taken any time of day, with or without food",
    },
    "amlodipine": {
        "category": "blood_pressure",
        "take_with_food": False,
        "common_doses": ["2.5mg", "5mg", "10mg"],
        "max_daily_doses": 1,
        "notes": "Take at the same time each day",
    },
    "levothyroxine": {
        "category": "thyroid",
        "take_with_food": False,
        "common_doses": ["25mcg", "50mcg", "75mcg", "100mcg", "125mcg"],
        "max_daily_doses": 1,
        "notes": "Take on empty stomach, 30-60 min before breakfast. Avoid calcium/iron within 4 hours.",
        "timing": "early_morning",
    },
    "aspirin": {
        "category": "blood_thinner",
        "take_with_food": True,
        "common_doses": ["81mg", "325mg"],
        "max_daily_doses": 1,
        "notes": "Take with food to protect stomach",
    },
    "ibuprofen": {
        "category": "pain_relief",
        "take_with_food": True,
        "common_doses": ["200mg", "400mg", "600mg"],
        "max_daily_doses": 3,
        "notes": "Take with food or milk to reduce stomach irritation",
    },
    "sertraline": {
        "category": "antidepressant",
        "take_with_food": True,
        "common_doses": ["25mg", "50mg", "100mg"],
        "max_daily_doses": 1,
        "notes": "Take consistently at the same time. Morning preferred to avoid insomnia.",
    },
}


def parse_medications(med_text: str) -> dict:
    """Parses unstructured text to extract medication information.

    Extracts medication names, dosages, and frequencies from natural language
    input. Matches against known medication database for property lookup.

    Args:
        med_text (str): Free-text description of medications. Example:
            "I take Metformin 500mg twice daily, Lisinopril 10mg each morning"

    Returns:
        dict: Structured medication data with format:
            {
                "status": "success" | "error",
                "medications": [
                    {
                        "name": str,
                        "dose": str,
                        "frequency": str,
                        "take_with_food": bool,
                        "notes": str,
                        "recognized": bool
                    }
                ],
                "unrecognized_count": int,
                "message": str
            }
    """
    print(f"  [SKILL] parse_medications called with: '{med_text[:80]}...'")
    
    if not med_text or len(med_text.strip()) < 3:
        return {
            "status": "error",
            "error_message": "Please provide your medication information (names, doses, frequency).",
        }
    
    # Patterns to extract medication info
    # Matches: "Metformin 500mg twice daily" or "Lisinopril 10mg once in the morning"
    med_pattern = re.compile(
        r"(\b[A-Za-z]+(?:[-][A-Za-z]+)?)\s+"  # Medication name
        r"(\d+\s*(?:mg|mcg|ml|g|iu))\s*"       # Dose
        r"((?:once|twice|three\s+times|[1-4]\s*(?:x|times?))?"  # Frequency
        r"(?:\s*(?:daily|a\s+day|per\s+day|each\s+(?:morning|evening|night)|"
        r"in\s+the\s+(?:morning|evening|afternoon)|"
        r"with\s+(?:breakfast|lunch|dinner|meals?)|at\s+bedtime))?)",
        re.IGNORECASE,
    )
    
    medications = []
    matches = med_pattern.findall(med_text)
    
    # Also try simple name matching for medications not caught by pattern
    text_lower = med_text.lower()
    found_names = set()
    
    for match in matches:
        name = match[0].strip().lower()
        dose = match[1].strip()
        frequency = match[2].strip() if match[2] else "as prescribed"
        found_names.add(name)
        
        # Look up properties
        properties = MEDICATION_PROPERTIES.get(name, {})
        
        medications.append({
            "name": name.capitalize(),
            "dose": dose,
            "frequency": frequency or "as prescribed",
            "take_with_food": properties.get("take_with_food", None),
            "notes": properties.get("notes", ""),
            "timing": properties.get("timing", ""),
            "category": properties.get("category", "unknown"),
            "recognized": name in MEDICATION_PROPERTIES,
        })
    
    # Check for known medications mentioned but not matched by the full pattern
    for med_name in MEDICATION_PROPERTIES:
        if med_name in text_lower and med_name not in found_names:
            properties = MEDICATION_PROPERTIES[med_name]
            medications.append({
                "name": med_name.capitalize(),
                "dose": "as prescribed",
                "frequency": "as prescribed",
                "take_with_food": properties.get("take_with_food", None),
                "notes": properties.get("notes", ""),
                "timing": properties.get("timing", ""),
                "category": properties.get("category", "unknown"),
                "recognized": True,
            })
    
    if not medications:
        return {
            "status": "partial",
            "medications": [],
            "message": (
                "I couldn't parse specific medications from your input. "
                "Please list them in format: 'MedicationName Dose Frequency' "
                "(e.g., 'Metformin 500mg twice daily')"
            ),
        }
    
    unrecognized = [m for m in medications if not m["recognized"]]
    
    return {
        "status": "success",
        "medications": medications,
        "unrecognized_count": len(unrecognized),
        "message": (
            f"Successfully parsed {len(medications)} medication(s). "
            f"{len(unrecognized)} not found in our database (properties may be limited)."
        ),
    }


def create_medication_schedule(medications_json: str) -> dict:
    """Creates an optimized daily medication schedule.

    Takes parsed medication data and generates a timeline optimized for
    effectiveness, safety, and user convenience.

    Args:
        medications_json (str): JSON string of parsed medications list from
            parse_medications output, or comma-separated medication names.

    Returns:
        dict: Optimized schedule with format:
            {
                "status": "success" | "error",
                "schedule": [
                    {"time": str, "medications": list, "instructions": str}
                ],
                "warnings": list[str],
                "notes": str
            }
    """
    print(f"  [SKILL] create_medication_schedule called")
    
    # Parse the input - could be JSON from previous tool or text
    medications = []
    try:
        data = json.loads(medications_json)
        if isinstance(data, list):
            medications = data
        elif isinstance(data, dict) and "medications" in data:
            medications = data["medications"]
    except (json.JSONDecodeError, TypeError):
        # Try to work with it as-is if it's not valid JSON
        # This handles cases where the LLM passes a description instead
        return {
            "status": "error",
            "error_message": (
                "Could not parse medication data. Please first use 'parse_medications' "
                "to extract structured data, then pass the result here."
            ),
        }
    
    if not medications:
        return {
            "status": "error",
            "error_message": "No medications provided. Please provide a list of medications first.",
        }
    
    # --- Build the schedule ---
    # Default meal times (would normally come from MCP context agent)
    meal_times = {
        "breakfast": "7:30 AM",
        "lunch": "12:30 PM",
        "dinner": "6:30 PM",
    }
    
    schedule = []
    warnings = []
    
    # Categorize medications by timing
    early_morning = []   # Before breakfast (empty stomach)
    with_breakfast = []  # With breakfast
    midmorning = []      # Between meals
    with_lunch = []      # With lunch
    afternoon = []       # Between meals
    with_dinner = []     # With dinner
    bedtime = []         # Before bed
    
    for med in medications:
        name = med.get("name", "Unknown")
        dose = med.get("dose", "")
        timing = med.get("timing", "")
        take_with_food = med.get("take_with_food", None)
        frequency = med.get("frequency", "once daily").lower()
        
        med_entry = f"{name} {dose}".strip()
        
        # Route based on known timing requirements
        if timing == "early_morning":
            early_morning.append(med_entry)
        elif timing == "before_meals":
            early_morning.append(med_entry)
        elif take_with_food is True:
            # Multi-dose with food → spread across meals
            if "twice" in frequency or "2" in frequency:
                with_breakfast.append(med_entry)
                with_dinner.append(med_entry)
            elif "three" in frequency or "3" in frequency:
                with_breakfast.append(med_entry)
                with_lunch.append(med_entry)
                with_dinner.append(med_entry)
            else:
                with_breakfast.append(med_entry)
        elif take_with_food is False:
            # Doesn't need food - check if it's evening/morning preferred
            notes = med.get("notes", "").lower()
            if "evening" in notes or "bedtime" in notes:
                bedtime.append(med_entry)
            elif "morning" in notes:
                midmorning.append(med_entry)
            else:
                midmorning.append(med_entry)
        else:
            # Unknown properties - default to morning
            with_breakfast.append(med_entry)
            if not med.get("recognized", False):
                warnings.append(
                    f"⚠️ {name}: Not in our database. Timing is estimated. "
                    "Please verify with your pharmacist."
                )
    
    # Build timeline
    if early_morning:
        schedule.append({
            "time": "6:30 AM",
            "medications": early_morning,
            "instructions": "Take on EMPTY stomach, 30-60 min before breakfast",
        })
    
    if with_breakfast:
        schedule.append({
            "time": meal_times["breakfast"],
            "medications": with_breakfast,
            "instructions": "Take WITH breakfast",
        })
    
    if midmorning:
        schedule.append({
            "time": "9:00 AM",
            "medications": midmorning,
            "instructions": "Take with a glass of water",
        })
    
    if with_lunch:
        schedule.append({
            "time": meal_times["lunch"],
            "medications": with_lunch,
            "instructions": "Take WITH lunch",
        })
    
    if afternoon:
        schedule.append({
            "time": "3:00 PM",
            "medications": afternoon,
            "instructions": "Take with a glass of water",
        })
    
    if with_dinner:
        schedule.append({
            "time": meal_times["dinner"],
            "medications": with_dinner,
            "instructions": "Take WITH dinner",
        })
    
    if bedtime:
        schedule.append({
            "time": "9:30 PM",
            "medications": bedtime,
            "instructions": "Take before bed",
        })
    
    return {
        "status": "success",
        "schedule": schedule,
        "warnings": warnings,
        "total_medications": len(medications),
        "schedule_slots": len(schedule),
        "notes": (
            "This schedule is optimized based on known medication properties. "
            "Always verify timing with your pharmacist, especially for new medications."
        ),
        "disclaimer": (
            "⚕️ This schedule is a suggestion based on general medication guidelines. "
            "It is NOT medical advice. Consult your healthcare provider."
        ),
    }
