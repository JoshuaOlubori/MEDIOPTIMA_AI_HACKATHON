
def interpret_fbc(results, reference_intervals):
    """
    FBC interpretation support.
    Uses only reference intervals supplied by the laboratory.
    Does not independently diagnose disease.
    """

    report = {
        "red_cell_findings": [],
        "white_cell_findings": [],
        "platelet_findings": [],
        "anaemia_pattern": [],
        "limitations": []
    }

    def classify(name):
        value = results.get(name)
        interval = reference_intervals.get(name)

        if value is None or interval is None:
            return "Not assessed"

        try:
            value = float(value)
            low = float(interval["low"])
            high = float(interval["high"])
        except (TypeError, ValueError, KeyError):
            return "Invalid value or reference interval"

        if low > high:
            return "Invalid reference interval"

        if value < low:
            return "Low"
        elif value > high:
            return "High"
        return "Within supplied interval"

    # Red cell parameters
    red_cells = ["Hb", "RBC", "PCV", "MCV",
                 "MCH", "MCHC", "RDW"]

    for parameter in red_cells:
        status = classify(parameter)
        if status != "Not assessed":
            report["red_cell_findings"].append(
                f"{parameter}: {status}"
            )

    # Anaemia pattern
    hb_status = classify("Hb")
    mcv_status = classify("MCV")

    if hb_status == "Low":
        if mcv_status == "Low":
            report["anaemia_pattern"].append(
                "Low haemoglobin with low MCV: "
                "microcytic pattern."
            )
        elif mcv_status == "High":
            report["anaemia_pattern"].append(
                "Low haemoglobin with high MCV: "
                "macrocytic pattern."
            )
        elif mcv_status == "Within supplied interval":
            report["anaemia_pattern"].append(
                "Low haemoglobin with normal MCV: "
                "normocytic pattern."
            )
        else:
            report["anaemia_pattern"].append(
                "Low haemoglobin; MCV unavailable "
                "or outside valid assessment."
            )
    else:
        report["anaemia_pattern"].append(
            "Anaemia pattern not established from "
            "the supplied haemoglobin result."
        )

    # White blood cell parameters
    white_cells = [
        "WBC", "Neutrophils", "Lymphocytes",
        "Monocytes", "Eosinophils", "Basophils"
    ]

    for parameter in white_cells:
        status = classify(parameter)
        if status != "Not assessed":
            report["white_cell_findings"].append(
                f"{parameter}: {status}"
            )

    # Platelets
    platelet_status = classify("Platelets")

    if platelet_status != "Not assessed":
        report["platelet_findings"].append(
            f"Platelets: {platelet_status}"
        )

    report["limitations"].append(
        "Interpretation is based only on supplied "
        "results and laboratory reference intervals."
    )
    report["limitations"].append(
        "Correlate findings with blood film, clinical "
        "history and other investigations."
    )
    report["limitations"].append(
        "This report is not a confirmed diagnosis. "
        "A qualified laboratory professional or "
        "clinician must verify the findings."
    )

    return report
