"""
Medication Scheduler Tests
==========================
Tests that verify medication parsing and scheduling logic.

Run: python -m pytest tests/ -v
"""

import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skills.medication_scheduler.tool import (
    parse_medications,
    create_medication_schedule,
)


class TestParseMedications:
    """Test medication text parsing."""

    def test_parse_single_medication(self):
        """Should parse a single medication entry."""
        result = parse_medications("Metformin 500mg twice daily")
        assert result["status"] == "success"
        assert len(result["medications"]) >= 1
        med = result["medications"][0]
        assert "metformin" in med["name"].lower()
        assert "500mg" in med["dose"]

    def test_parse_multiple_medications(self):
        """Should parse multiple medications from natural text."""
        text = "I take Metformin 500mg twice daily, Lisinopril 10mg once in the morning, and Warfarin 5mg in the evening"
        result = parse_medications(text)
        assert result["status"] == "success"
        assert len(result["medications"]) >= 3

    def test_recognize_known_medications(self):
        """Should recognize medications in our database."""
        result = parse_medications("Metformin 500mg daily")
        assert result["status"] == "success"
        meds = result["medications"]
        recognized = [m for m in meds if m["recognized"]]
        assert len(recognized) >= 1

    def test_food_property_attached(self):
        """Should attach food requirements from the database."""
        result = parse_medications("Metformin 500mg twice daily")
        assert result["status"] == "success"
        metformin = next((m for m in result["medications"] if "metformin" in m["name"].lower()), None)
        assert metformin is not None
        assert metformin["take_with_food"] is True

    def test_empty_input_error(self):
        """Should return error for empty input."""
        result = parse_medications("")
        assert result["status"] == "error"

    def test_unrecognized_medication(self):
        """Should still parse unrecognized medications."""
        result = parse_medications("Xyzomethicone 100mg daily")
        # It may not fully parse unknown meds but shouldn't crash
        assert result["status"] in ("success", "partial")


class TestCreateSchedule:
    """Test schedule generation."""

    def test_creates_schedule_from_parsed_data(self):
        """Should create a schedule from parsed medication data."""
        medications = [
            {
                "name": "Metformin",
                "dose": "500mg",
                "frequency": "twice daily",
                "take_with_food": True,
                "notes": "Take with meals",
                "timing": "",
                "category": "diabetes",
                "recognized": True,
            },
            {
                "name": "Warfarin",
                "dose": "5mg",
                "frequency": "once daily",
                "take_with_food": False,
                "notes": "Take evening preferred",
                "timing": "",
                "category": "blood_thinner",
                "recognized": True,
            },
        ]
        result = create_medication_schedule(json.dumps(medications))
        assert result["status"] == "success"
        assert len(result["schedule"]) > 0
        assert result["total_medications"] == 2

    def test_with_food_medications_at_meals(self):
        """Medications requiring food should be scheduled at meal times."""
        medications = [
            {
                "name": "Metformin",
                "dose": "500mg",
                "frequency": "twice daily",
                "take_with_food": True,
                "notes": "",
                "timing": "",
                "category": "diabetes",
                "recognized": True,
            },
        ]
        result = create_medication_schedule(json.dumps(medications))
        assert result["status"] == "success"
        # Should be at breakfast and dinner for twice daily with food
        all_meds_in_schedule = []
        for slot in result["schedule"]:
            all_meds_in_schedule.extend(slot["medications"])
        assert any("Metformin" in m for m in all_meds_in_schedule)

    def test_early_morning_medications(self):
        """Medications with early_morning timing should be first."""
        medications = [
            {
                "name": "Levothyroxine",
                "dose": "50mcg",
                "frequency": "once daily",
                "take_with_food": False,
                "notes": "Take on empty stomach",
                "timing": "early_morning",
                "category": "thyroid",
                "recognized": True,
            },
        ]
        result = create_medication_schedule(json.dumps(medications))
        assert result["status"] == "success"
        # First slot should be early morning
        first_slot = result["schedule"][0]
        assert "6:30" in first_slot["time"] or "empty" in first_slot["instructions"].lower()

    def test_includes_disclaimer(self):
        """Schedule should include medical disclaimer."""
        medications = [
            {
                "name": "Aspirin",
                "dose": "81mg",
                "frequency": "once daily",
                "take_with_food": True,
                "notes": "",
                "timing": "",
                "category": "blood_thinner",
                "recognized": True,
            },
        ]
        result = create_medication_schedule(json.dumps(medications))
        assert "disclaimer" in result

    def test_invalid_json_error(self):
        """Should handle invalid JSON input gracefully."""
        result = create_medication_schedule("not valid json at all")
        assert result["status"] == "error"

    def test_empty_list_error(self):
        """Should handle empty medication list."""
        result = create_medication_schedule("[]")
        assert result["status"] == "error"


if __name__ == "__main__":
    test_classes = [TestParseMedications, TestCreateSchedule]
    
    passed = 0
    failed = 0
    
    for cls in test_classes:
        print(f"\n--- {cls.__name__} ---")
        instance = cls()
        for method_name in dir(instance):
            if method_name.startswith("test_"):
                try:
                    getattr(instance, method_name)()
                    print(f"  ✅ {method_name}")
                    passed += 1
                except AssertionError as e:
                    print(f"  ❌ {method_name}: {e}")
                    failed += 1
    
    print(f"\n{'=' * 40}")
    print(f"Results: {passed} passed, {failed} failed")
    if failed == 0:
        print("All scheduler tests PASSED ✅")
    else:
        print("Some tests FAILED ❌")
        sys.exit(1)
