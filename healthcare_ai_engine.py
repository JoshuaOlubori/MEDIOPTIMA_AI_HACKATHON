
from ai_provider import ask_ai
import re


HEALTHCARE_MODULES = [
    "laboratory",
    "disease_surveillance",
    "public_health",
    "immunization",
    "maternal_child_health",
    "health_information_management",
    "health_education"
]


SYSTEM_RULES = """
You are an AI healthcare information assistant supporting
qualified healthcare professionals.

STRICT ACCURACY AND SAFETY RULES:

1. Use only information explicitly supplied.
2. Never invent laboratory results, units or reference intervals.
3. Never assume missing patient information.
4. If a unit is missing, state "Unit not supplied".
5. If a reference interval is missing, explain that
   classification cannot be established from supplied data alone.
6. Distinguish observed findings from possible explanations.
7. Never present possible causes as confirmed diagnoses.
8. Do not contradict Python-generated findings without
   explaining the discrepancy.
9. Use cautious language such as "suggests" and
   "is consistent with".
10. Identify missing results and interpretation limitations.
11. Recommend further investigations only when justified.
12. Do not call an investigation essential without justification.
13. A qualified professional must verify every interpretation.
14. Protect patient confidentiality.
"""


LAB_UNITS = [
    "g/dl",
    "g/l",
    "mg/dl",
    "mmol/l",
    "umol/l",
    "µmol/l",
    "fl",
    "pg",
    "ng/ml",
    "iu/l",
    "u/l",
    "x 10^9/l",
    "× 10^9/l",
    "10^9/l",
    "cells/ul",
    "cells/µl",
    "cells/mm3"
]


def normalize_text(text):
    """Normalize text for basic unit comparison."""
    return str(text).lower().replace("μ", "µ").strip()


def validate_ai_response(response, supplied_data):
    """
    Basic validation of AI-generated explanations.

    Detects recognised laboratory units in the AI response
    that do not appear in the supplied information.

    This is not a complete clinical validation system.
    """

    if not isinstance(response, str) or not response.strip():
        return (
            "AI explanation unavailable. "
            "Please review the Python-generated findings."
        )

    source = normalize_text(supplied_data)
    answer = normalize_text(response)

    unsupported_units = []

    for unit in LAB_UNITS:
        pattern = re.escape(unit)

        if re.search(pattern, answer):
            if not re.search(pattern, source):
                unsupported_units.append(unit)

    if unsupported_units:
        units_found = "\n".join(
            f"- {unit}" for unit in sorted(set(unsupported_units))
        )

        return (
            "AI EXPLANATION WITHHELD FOR REVIEW\n\n"
            "The AI response contains laboratory units "
            "that were not supplied in the original data:\n\n"
            f"{units_found}\n\n"
            "Please verify the original laboratory report "
            "and supply the correct units if available.\n\n"
            "The Python-generated findings remain available "
            "for professional review."
        )

    return response


def analyze_healthcare_data(module, question, data=""):

    if module not in HEALTHCARE_MODULES:
        return "Error: Unsupported healthcare module."

    if not question or not question.strip():
        return "Error: Please provide an interpretation question."

    prompt = f"""
{SYSTEM_RULES}

HEALTHCARE MODULE:
{module}

SUPPLIED INFORMATION:
{data if data else "No additional information supplied."}

TASK:
{question}

RESPONSE FORMAT:

1. SUMMARY
Briefly summarise the supplied information.

2. FINDINGS
Explain only findings supported by supplied information.

3. POSSIBLE EXPLANATIONS
Discuss possible explanations cautiously.
Do not present them as confirmed diagnoses.

4. MISSING INFORMATION
Identify missing results, units and reference intervals.

5. FURTHER INVESTIGATIONS
Suggest appropriate investigations where justified.

6. LIMITATIONS
Explain what cannot be concluded from the supplied data.

7. PROFESSIONAL VERIFICATION
State that a qualified professional must verify the result.

FINAL CHECK:
Do not invent values, units, reference intervals,
patient details or clinical findings.
"""

    try:
        response = ask_ai(prompt, provider="ollama")

        return validate_ai_response(response, data)

    except Exception as error:
        return (
            f"AI connection error: {error}\n\n"
            "The Python-generated findings remain available "
            "for professional review."
        )
