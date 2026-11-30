
import re


# Units that must not appear unless supplied in the original data.
UNITS = [
    "g/dl",
    "g/l",
    "fl",
    "pg",
    "x 10^9/l",
    "× 10^9/l",
    "10^9/l",
    "mmol/l",
    "µmol/l",
    "umol/l",
    "mg/dl",
]


def validate_ai_response(response, supplied_data):
    """
    Basic safety validation for AI-generated laboratory explanations.

    Checks for laboratory units that were not supplied.
    This does not replace professional review or clinical validation.
    """

    if not isinstance(response, str) or not response.strip():
        return (
            "AI explanation unavailable. "
            "Please rely on the Python-generated findings "
            "pending professional review."
        )

    source = str(supplied_data).lower()
    findings = []

    for unit in UNITS:
        if unit in response.lower() and unit not in source:
            findings.append(
                f"Unsupported unit detected: {unit}"
            )

    if findings:
        return (
            "AI explanation withheld because it contains "
            "information not verified in the supplied data.\n\n"
            + "\n".join(findings)
            + "\n\nPlease review the supplied laboratory results "
            "and reference intervals. The Python-generated "
            "findings remain available for professional review."
        )

    return response
