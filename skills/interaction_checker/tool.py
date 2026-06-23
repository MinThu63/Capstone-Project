"""
Drug Interaction Checker Skill - Tool Implementation
====================================================
SKILL: Course Day 3 - Agent Skills with progressive disclosure.
SECURITY: Course Day 4 - Uses ONLY verified local data to prevent hallucination.

Tools:
- check_interactions: Checks medication list for known interactions
- get_interaction_details: Gets details on a specific interaction pair

IMPORTANT: This tool uses a LOCAL knowledge base of verified interactions.
It NEVER guesses or hallucinates about interactions not in the database.
This is a deliberate architectural choice for patient safety.
"""

import json
from typing import Optional


# =============================================================================
# VERIFIED DRUG INTERACTION KNOWLEDGE BASE
# =============================================================================
# This database contains well-documented drug interactions sourced from
# established pharmaceutical references. Each entry is verified and includes
# severity classification.
#
# In a production system, this would be backed by a proper database
# (e.g., DrugBank, RxNorm integration). For this demonstration, we use
# a curated local dataset of common critical/major interactions.

INTERACTIONS_DB = {
    ("warfarin", "aspirin"): {
        "severity": "critical",
        "emoji": "🔴",
        "mechanism": "Both medications thin the blood through different mechanisms. Combined use significantly increases bleeding risk.",
        "risk": "Greatly increased risk of serious or life-threatening bleeding, including internal bleeding and hemorrhagic stroke.",
        "recommendation": "Avoid combination unless specifically directed by your doctor. If both are prescribed, close INR monitoring is essential.",
        "evidence": "Well-documented. FDA black box warning level.",
    },
    ("warfarin", "ibuprofen"): {
        "severity": "critical",
        "emoji": "🔴",
        "mechanism": "Ibuprofen inhibits platelet function and can damage the stomach lining. Combined with warfarin's anticoagulant effect, bleeding risk is severely elevated.",
        "risk": "Significantly increased risk of GI bleeding and other hemorrhagic events.",
        "recommendation": "Avoid ibuprofen while on warfarin. Use acetaminophen (Tylenol) for pain relief instead, after consulting your doctor.",
        "evidence": "Well-documented. Multiple clinical studies confirm elevated risk.",
    },
    ("metformin", "ibuprofen"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "NSAIDs like ibuprofen can reduce kidney function, which may affect metformin clearance and increase lactic acidosis risk.",
        "risk": "Potential for increased metformin levels and rare risk of lactic acidosis, especially with prolonged NSAID use.",
        "recommendation": "Short-term ibuprofen use is generally acceptable. Avoid prolonged use. Stay hydrated and monitor for unusual fatigue or muscle pain.",
        "evidence": "Moderate evidence. Risk primarily with kidney impairment.",
    },
    ("lisinopril", "ibuprofen"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "NSAIDs can reduce the blood pressure-lowering effect of ACE inhibitors like lisinopril. Also increases risk of kidney problems.",
        "risk": "Reduced blood pressure control. Potential kidney function decline with prolonged combined use.",
        "recommendation": "Monitor blood pressure regularly if using both. Avoid prolonged NSAID use. Consider acetaminophen for pain.",
        "evidence": "Well-documented pharmacological interaction.",
    },
    ("sertraline", "ibuprofen"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "SSRIs like sertraline reduce platelet function. Combined with NSAIDs, GI bleeding risk increases.",
        "risk": "Increased risk of gastrointestinal bleeding.",
        "recommendation": "If both are needed, consider using a GI-protective agent (e.g., omeprazole). Take ibuprofen with food.",
        "evidence": "Multiple observational studies support this interaction.",
    },
    ("warfarin", "omeprazole"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "Omeprazole can inhibit CYP2C19 enzyme, potentially increasing warfarin levels.",
        "risk": "May increase warfarin's anticoagulant effect, raising bleeding risk.",
        "recommendation": "Monitor INR more frequently when starting or stopping omeprazole. Dose adjustment may be needed.",
        "evidence": "Established pharmacokinetic interaction.",
    },
    ("levothyroxine", "omeprazole"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "Omeprazole raises stomach pH, which can reduce levothyroxine absorption.",
        "risk": "Reduced thyroid hormone absorption, potentially leading to inadequate thyroid control.",
        "recommendation": "Take levothyroxine at least 4 hours before omeprazole. Monitor thyroid levels (TSH) periodically.",
        "evidence": "Clinical studies confirm reduced absorption.",
    },
    ("metformin", "alcohol"): {
        "severity": "major",
        "emoji": "🟠",
        "mechanism": "Alcohol can increase the risk of lactic acidosis when combined with metformin, especially heavy or binge drinking.",
        "risk": "Increased risk of lactic acidosis (a rare but serious condition). Hypoglycemia risk also elevated.",
        "recommendation": "Limit alcohol consumption. Avoid binge drinking. Never take metformin on an empty stomach after heavy drinking.",
        "evidence": "Well-documented. Included in prescribing information.",
    },
    ("lisinopril", "potassium"): {
        "severity": "major",
        "emoji": "🟠",
        "mechanism": "ACE inhibitors increase potassium retention. Additional potassium supplements can push levels dangerously high.",
        "risk": "Hyperkalemia (dangerously high potassium levels), which can cause cardiac arrhythmias.",
        "recommendation": "Avoid potassium supplements or potassium-rich salt substitutes unless directed by your doctor. Regular blood tests recommended.",
        "evidence": "Well-established. Standard monitoring protocol.",
    },
    ("atorvastatin", "grapefruit"): {
        "severity": "moderate",
        "emoji": "🟡",
        "mechanism": "Grapefruit inhibits CYP3A4 enzyme in the gut, increasing statin absorption and blood levels.",
        "risk": "Increased risk of statin side effects including muscle pain (myalgia) and rare but serious rhabdomyolysis.",
        "recommendation": "Avoid large amounts of grapefruit or grapefruit juice. Small occasional amounts may be acceptable — ask your pharmacist.",
        "evidence": "Well-documented pharmacokinetic interaction.",
    },
    ("aspirin", "ibuprofen"): {
        "severity": "major",
        "emoji": "🟠",
        "mechanism": "Ibuprofen can block aspirin's antiplatelet effect if taken before or at the same time as aspirin.",
        "risk": "Reduced cardiovascular protection from aspirin. Increased GI bleeding risk from combined use.",
        "recommendation": "If both are needed, take aspirin at least 30 minutes before ibuprofen. Discuss alternatives with your doctor.",
        "evidence": "FDA advisory issued. Clinical studies confirm interaction.",
    },
}


def _normalize_med_name(name: str) -> str:
    """Normalize medication name for lookup."""
    return name.lower().strip().replace("-", "").replace(" ", "")


def _find_interaction(med1: str, med2: str) -> Optional[dict]:
    """Look up an interaction between two medications."""
    m1 = _normalize_med_name(med1)
    m2 = _normalize_med_name(med2)
    
    # Check both orderings
    result = INTERACTIONS_DB.get((m1, m2)) or INTERACTIONS_DB.get((m2, m1))
    return result


def check_interactions(medications: str) -> dict:
    """Checks a list of medications for known drug-drug interactions.

    Cross-references all medication pairs against the verified interaction
    database. Reports any known interactions with severity levels.

    Args:
        medications (str): Comma-separated list of medication names, or JSON
            array of medication names. Example: "Warfarin, Aspirin, Metformin"

    Returns:
        dict: Interaction check results with format:
            {
                "status": "success",
                "interactions_found": int,
                "interactions": [
                    {
                        "pair": [str, str],
                        "severity": str,
                        "emoji": str,
                        "risk": str,
                        "recommendation": str
                    }
                ],
                "safe_pairs": int,
                "unchecked_pairs": int,
                "disclaimer": str
            }
    """
    print(f"  [SKILL] check_interactions called with: '{medications[:80]}'")
    
    # Parse medication list
    med_list = []
    try:
        # Try JSON first
        parsed = json.loads(medications)
        if isinstance(parsed, list):
            med_list = [str(m).strip() for m in parsed if m]
        elif isinstance(parsed, dict) and "medications" in parsed:
            med_list = [m.get("name", str(m)) for m in parsed["medications"]]
    except (json.JSONDecodeError, TypeError):
        # Fall back to comma-separated
        med_list = [m.strip() for m in medications.split(",") if m.strip()]
    
    if len(med_list) < 2:
        return {
            "status": "error",
            "error_message": (
                "Need at least 2 medications to check for interactions. "
                "Please provide a comma-separated list (e.g., 'Warfarin, Aspirin, Metformin')."
            ),
        }
    
    # Check all pairs
    interactions_found = []
    safe_pairs = 0
    
    for i in range(len(med_list)):
        for j in range(i + 1, len(med_list)):
            med1, med2 = med_list[i], med_list[j]
            interaction = _find_interaction(med1, med2)
            
            if interaction:
                interactions_found.append({
                    "pair": [med1.capitalize(), med2.capitalize()],
                    "severity": interaction["severity"],
                    "emoji": interaction["emoji"],
                    "risk": interaction["risk"],
                    "recommendation": interaction["recommendation"],
                })
            else:
                safe_pairs += 1
    
    # Sort by severity (critical first)
    severity_order = {"critical": 0, "major": 1, "moderate": 2, "minor": 3}
    interactions_found.sort(key=lambda x: severity_order.get(x["severity"], 99))
    
    total_pairs = len(med_list) * (len(med_list) - 1) // 2
    
    return {
        "status": "success",
        "medications_checked": med_list,
        "total_pairs_checked": total_pairs,
        "interactions_found": len(interactions_found),
        "interactions": interactions_found,
        "safe_pairs": safe_pairs,
        "unchecked_pairs": 0,
        "message": (
            f"Checked {total_pairs} medication pairs. "
            f"Found {len(interactions_found)} known interaction(s)."
            + (" ⚠️ Critical interactions detected!" if any(i["severity"] == "critical" for i in interactions_found) else "")
        ),
        "disclaimer": (
            "⚕️ This check covers common known interactions in our database only. "
            "It is NOT exhaustive. Always consult your pharmacist for a complete "
            "drug interaction review, especially when starting new medications."
        ),
    }


def get_interaction_details(medication_1: str, medication_2: str) -> dict:
    """Gets detailed information about a specific drug interaction pair.

    Looks up the full interaction profile for two specific medications,
    including mechanism of action, evidence level, and detailed recommendations.

    Args:
        medication_1 (str): First medication name (e.g., "Warfarin")
        medication_2 (str): Second medication name (e.g., "Aspirin")

    Returns:
        dict: Detailed interaction information or "not found" result.
    """
    print(f"  [SKILL] get_interaction_details called: {medication_1} + {medication_2}")
    
    interaction = _find_interaction(medication_1, medication_2)
    
    if interaction:
        return {
            "status": "found",
            "medication_1": medication_1.capitalize(),
            "medication_2": medication_2.capitalize(),
            "severity": interaction["severity"],
            "emoji": interaction["emoji"],
            "mechanism": interaction["mechanism"],
            "risk": interaction["risk"],
            "recommendation": interaction["recommendation"],
            "evidence": interaction["evidence"],
            "disclaimer": (
                "⚕️ This information is for awareness only. Do NOT make medication "
                "changes without consulting your healthcare provider."
            ),
        }
    else:
        return {
            "status": "not_found",
            "medication_1": medication_1.capitalize(),
            "medication_2": medication_2.capitalize(),
            "message": (
                f"No known interaction between {medication_1.capitalize()} and "
                f"{medication_2.capitalize()} found in our database. "
                "However, this does NOT guarantee safety — our database covers "
                "common interactions only. Always consult your pharmacist for a "
                "complete interaction check."
            ),
        }
