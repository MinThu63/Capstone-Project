"""
Drug Interaction Checker Tests
==============================
Tests that verify the interaction checking logic works correctly.
Demonstrates proper testing of safety-critical components.

Run: python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from skills.interaction_checker.tool import (
    check_interactions,
    get_interaction_details,
    _normalize_med_name,
    _find_interaction,
)


class TestInteractionChecker:
    """Test the drug interaction checking functionality."""

    def test_critical_interaction_warfarin_aspirin(self):
        """Should detect the critical Warfarin + Aspirin interaction."""
        result = check_interactions("Warfarin, Aspirin")
        assert result["status"] == "success"
        assert result["interactions_found"] > 0
        interactions = result["interactions"]
        assert any(i["severity"] == "critical" for i in interactions)

    def test_critical_interaction_warfarin_ibuprofen(self):
        """Should detect the critical Warfarin + Ibuprofen interaction."""
        result = check_interactions("Warfarin, Ibuprofen")
        assert result["status"] == "success"
        assert result["interactions_found"] > 0
        assert result["interactions"][0]["severity"] == "critical"

    def test_moderate_interaction_metformin_ibuprofen(self):
        """Should detect moderate Metformin + Ibuprofen interaction."""
        result = check_interactions("Metformin, Ibuprofen")
        assert result["status"] == "success"
        assert result["interactions_found"] > 0
        assert result["interactions"][0]["severity"] == "moderate"

    def test_no_interaction_metformin_atorvastatin(self):
        """Should report no known interaction between safe pairs."""
        result = check_interactions("Metformin, Atorvastatin")
        assert result["status"] == "success"
        assert result["interactions_found"] == 0

    def test_multiple_medications(self):
        """Should check all pairs in a multi-medication list."""
        result = check_interactions("Warfarin, Aspirin, Metformin, Ibuprofen")
        assert result["status"] == "success"
        # Should find multiple interactions
        assert result["interactions_found"] >= 2
        # Critical should be listed first (sorting)
        assert result["interactions"][0]["severity"] == "critical"

    def test_case_insensitive(self):
        """Should handle case-insensitive medication names."""
        result = check_interactions("warfarin, ASPIRIN")
        assert result["status"] == "success"
        assert result["interactions_found"] > 0

    def test_single_medication_error(self):
        """Should return error for less than 2 medications."""
        result = check_interactions("Warfarin")
        assert result["status"] == "error"

    def test_empty_input_error(self):
        """Should handle empty input gracefully."""
        result = check_interactions("")
        assert result["status"] == "error"

    def test_includes_disclaimer(self):
        """All results should include a medical disclaimer."""
        result = check_interactions("Warfarin, Aspirin")
        assert "disclaimer" in result
        assert "pharmacist" in result["disclaimer"].lower() or "consult" in result["disclaimer"].lower()


class TestInteractionDetails:
    """Test the detailed interaction lookup."""

    def test_known_interaction_details(self):
        """Should return full details for a known interaction."""
        result = get_interaction_details("Warfarin", "Aspirin")
        assert result["status"] == "found"
        assert "mechanism" in result
        assert "recommendation" in result
        assert "evidence" in result
        assert result["severity"] == "critical"

    def test_unknown_interaction(self):
        """Should gracefully handle unknown medication pairs."""
        result = get_interaction_details("Metformin", "Atorvastatin")
        assert result["status"] == "not_found"
        assert "database" in result["message"].lower()

    def test_reversed_order(self):
        """Should find interaction regardless of medication order."""
        result1 = get_interaction_details("Warfarin", "Aspirin")
        result2 = get_interaction_details("Aspirin", "Warfarin")
        assert result1["status"] == result2["status"] == "found"


class TestNormalization:
    """Test medication name normalization."""

    def test_lowercase(self):
        assert _normalize_med_name("Warfarin") == "warfarin"

    def test_strip_spaces(self):
        assert _normalize_med_name("  Warfarin  ") == "warfarin"

    def test_remove_hyphens(self):
        assert _normalize_med_name("co-amoxiclav") == "coamoxiclav"


if __name__ == "__main__":
    test_classes = [TestInteractionChecker, TestInteractionDetails, TestNormalization]
    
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
        print("All interaction tests PASSED ✅")
    else:
        print("Some tests FAILED ❌")
        sys.exit(1)
