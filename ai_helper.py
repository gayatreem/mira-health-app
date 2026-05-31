"""
Local Health Prediction Engine
Generates professional health remarks from blood test values
using medical reference ranges — no API key required.
"""


def get_health_remark(glucose: float, haemoglobin: float, cholesterol: float) -> str:
    issues = []
    recommendations = []
    conditions = []

    # ── Glucose Analysis ─────────────────────────────────────────────
    if glucose < 54:
        issues.append("severely low glucose (hypoglycaemia)")
        conditions.append("severe hypoglycaemia requiring immediate attention")
        recommendations.append("seek emergency medical care immediately")
    elif glucose < 70:
        issues.append(f"low glucose ({glucose} mg/dL)")
        conditions.append("hypoglycaemia")
        recommendations.append("consume fast-acting carbohydrates and consult a doctor")
    elif glucose <= 99:
        pass  # Normal fasting glucose
    elif glucose <= 125:
        issues.append(f"elevated glucose ({glucose} mg/dL)")
        conditions.append("pre-diabetes (impaired fasting glucose)")
        recommendations.append("adopt a low-sugar diet and increase physical activity")
    elif glucose <= 199:
        issues.append(f"high glucose ({glucose} mg/dL)")
        conditions.append("likely Type 2 Diabetes Mellitus")
        recommendations.append("consult an endocrinologist for diabetes management")
    else:
        issues.append(f"critically high glucose ({glucose} mg/dL)")
        conditions.append("uncontrolled diabetes with hyperglycaemia")
        recommendations.append("seek urgent medical evaluation for diabetes management")

    # ── Haemoglobin Analysis ─────────────────────────────────────────
    if haemoglobin < 7.0:
        issues.append(f"critically low haemoglobin ({haemoglobin} g/dL)")
        conditions.append("severe anaemia")
        recommendations.append("urgent haematology referral and possible transfusion")
    elif haemoglobin < 10.0:
        issues.append(f"low haemoglobin ({haemoglobin} g/dL)")
        conditions.append("moderate anaemia")
        recommendations.append("investigate iron, B12 or folate deficiency")
    elif haemoglobin < 12.0:
        issues.append(f"mildly low haemoglobin ({haemoglobin} g/dL)")
        conditions.append("mild anaemia")
        recommendations.append("increase iron-rich foods and consider supplements")
    elif haemoglobin <= 17.5:
        pass  # Normal
    else:
        issues.append(f"elevated haemoglobin ({haemoglobin} g/dL)")
        conditions.append("polycythaemia")
        recommendations.append("consult a doctor to rule out polycythaemia vera")

    # ── Cholesterol Analysis ─────────────────────────────────────────
    if cholesterol < 100:
        issues.append(f"very low cholesterol ({cholesterol} mg/dL)")
        conditions.append("hypocholesterolaemia")
        recommendations.append("evaluate for malnutrition or liver disease")
    elif cholesterol <= 199:
        pass  # Desirable
    elif cholesterol <= 239:
        issues.append(f"borderline high cholesterol ({cholesterol} mg/dL)")
        conditions.append("borderline hypercholesterolaemia")
        recommendations.append("adopt a heart-healthy diet and increase aerobic exercise")
    elif cholesterol <= 299:
        issues.append(f"high cholesterol ({cholesterol} mg/dL)")
        conditions.append("hypercholesterolaemia with elevated cardiovascular risk")
        recommendations.append("consult a doctor regarding statin therapy and dietary changes")
    else:
        issues.append(f"very high cholesterol ({cholesterol} mg/dL)")
        conditions.append("severe hypercholesterolaemia with high cardiovascular risk")
        recommendations.append("urgent cardiology referral and lipid-lowering therapy")

    # ── Compose Remark ───────────────────────────────────────────────
    if not issues:
        return (
            "All three blood test values — glucose, haemoglobin, and cholesterol — "
            "are within normal reference ranges. The patient's metabolic and haematological "
            "profile appears healthy. Routine annual screening is recommended to maintain good health."
        )

    # Build sentence 1 — abnormal findings
    if len(issues) == 1:
        finding = f"The patient shows {issues[0]}"
    elif len(issues) == 2:
        finding = f"The patient shows {issues[0]} and {issues[1]}"
    else:
        finding = f"The patient shows {issues[0]}, {issues[1]}, and {issues[2]}"

    # Build sentence 2 — predicted condition
    if len(conditions) == 1:
        diagnosis = f"suggesting {conditions[0]}"
    elif len(conditions) == 2:
        diagnosis = f"suggesting {conditions[0]} alongside {conditions[1]}"
    else:
        diagnosis = f"indicating {conditions[0]}, {conditions[1]}, and {conditions[2]}"

    # Build sentence 3 — recommendation
    if len(recommendations) == 1:
        advice = f"It is advised to {recommendations[0]}."
    else:
        advice = f"It is advised to {recommendations[0]}, and to {recommendations[1]}."

    return f"{finding}, {diagnosis}. {advice}"