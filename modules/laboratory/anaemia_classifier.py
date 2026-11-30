
def classify_anaemia(hb, mcv, mch, mchc, rdw, intervals):
    """
    Classifies red-cell patterns using laboratory-supplied
    reference intervals. This is decision support, not diagnosis.
    """

    def status(value, name):
        if value is None or name not in intervals:
            return "Unavailable"

        try:
            low = float(intervals[name]["low"])
            high = float(intervals[name]["high"])
            value = float(value)
        except (TypeError, ValueError, KeyError):
            return "Invalid"

        if low > high:
            return "Invalid"

        if value < low:
            return "Low"
        elif value > high:
            return "High"
        return "Normal"

    hb_status = status(hb, "Hb")
    mcv_status = status(mcv, "MCV")
    mch_status = status(mch, "MCH")
    mchc_status = status(mchc, "MCHC")
    rdw_status = status(rdw, "RDW")

    findings = []

    if hb_status == "Low":
        findings.append("Low haemoglobin: anaemia pattern present.")

        if mcv_status == "Low":
            findings.append("Microcytic pattern: reduced MCV.")

        elif mcv_status == "Normal":
            findings.append("Normocytic pattern: MCV within interval.")

        elif mcv_status == "High":
            findings.append("Macrocytic pattern: increased MCV.")

        else:
            findings.append("MCV unavailable or invalid.")

    elif hb_status == "Normal":
        findings.append(
            "Haemoglobin is within the supplied interval. "
            "Anaemia is not demonstrated by this result."
        )

    else:
        findings.append(
            "Anaemia classification cannot be established."
        )

    if mch_status == "Low":
        findings.append("MCH is reduced.")

    if mchc_status == "Low":
        findings.append("MCHC is reduced.")

    if rdw_status == "High":
        findings.append(
            "RDW is increased, indicating greater variation "
            "in red-cell size."
        )

    if mcv_status == "Low" and rdw_status == "High":
        findings.append(
            "Microcytosis with increased RDW. Consider clinical "
            "correlation and iron studies where indicated."
        )

    if mcv_status == "High":
        findings.append(
            "Macrocytosis may warrant review of blood film, "
            "vitamin B12, folate, liver function and medication history."
        )

    if mcv_status == "Normal" and hb_status == "Low":
        findings.append(
            "Consider clinical context, reticulocyte count, "
            "renal function and other relevant investigations."
        )

    findings.append(
        "Mixed red-cell populations may require blood film review."
    )

    findings.append(
        "Interpretation requires professional verification."
    )

    return {
        "classification": findings,
        "parameter_status": {
            "Hb": hb_status,
            "MCV": mcv_status,
            "MCH": mch_status,
            "MCHC": mchc_status,
            "RDW": rdw_status
        }
    }
