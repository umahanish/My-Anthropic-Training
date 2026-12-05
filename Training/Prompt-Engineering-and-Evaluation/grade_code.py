def grade(result: dict, expected_risk: str) -> str:
    """Exact-match grader: no interpretation, just comparison."""
    actual = result.get("risk", "").strip().upper()
    expected = expected_risk.strip().upper()
    return "PASS" if actual == expected else f"FAIL (got {actual}, expected {expected})"

# Example usage against one of your 5 contracts:
sample_result = {"vendor": "Vertex Networking Group", "risk": "MEDIUM"}
print(grade(sample_result, expected_risk="MEDIUM"))