"""
health_score.py
Generates a simple rule-based health score and risk flags
from structured lab values. This is deterministic logic,
not a machine-learned model — kept transparent and explainable.
"""


def compute_health_score(parsed_values: dict) -> dict:
    """
    Takes parsed lab values (from ocr_service.parse_lab_values) and
    returns an overall score (0-100) plus a list of risk flags.
    """
    if not parsed_values:
        return {
            "score": None,
            "risk_flags": [],
            "message": "No recognized lab values found in the report.",
        }

    total_fields = len(parsed_values)
    abnormal_fields = [k for k, v in parsed_values.items() if v["is_abnormal"]]

    # Simple scoring: start at 100, deduct per abnormal value
    penalty_per_abnormal = 100 / total_fields
    score = 100 - (len(abnormal_fields) * penalty_per_abnormal)
    score = round(max(score, 0), 1)

    risk_flags = []
    for field in abnormal_fields:
        v = parsed_values[field]
        direction = "high" if v["value"] > float(v["normal_range"].split("-")[1]) else "low"
        risk_flags.append(
            f"{field.replace('_', ' ').title()} is {direction} "
            f"({v['value']} {v['unit']}, normal range: {v['normal_range']} {v['unit']})"
        )

    return {
        "score": score,
        "risk_flags": risk_flags,
        "message": "Analysis complete." if abnormal_fields else "All detected values within normal range.",
    }
