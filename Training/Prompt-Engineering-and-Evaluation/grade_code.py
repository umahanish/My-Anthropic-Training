# Reads a "risk" field. The Lab 4.2 schema (structured_contract.py) has no "risk" field:
# to grade live output, add "risk": {"type": "string", "enum": ["HIGH", "MEDIUM", "LOW"]}
# to its properties and "risk" to its required list.
def grade(result: dict, expected_risk: str) -> str:
    """Exact-match grader: no interpretation, just comparison."""
    actual = result.get("risk", "").strip().upper()
    expected = expected_risk.strip().upper()
    return "PASS" if actual == expected else f"FAIL (got {actual}, expected {expected})"

# Example usage against one of your 5 contracts:
sample_result = {"vendor": "Vertex Networking Group", "risk": "MEDIUM"}
print(grade(sample_result, expected_risk="MEDIUM"))