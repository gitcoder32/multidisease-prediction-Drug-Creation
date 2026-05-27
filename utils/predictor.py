"""
utils/predictor.py
Loads both .pkl models once at startup and exposes predict functions.
"""
import joblib
import numpy as np
from pathlib import Path

MODEL_DIR = Path(__file__).parent.parent / "models"

# ── Load models once ──────────────────────────────────────────────────────────
_diabetes = joblib.load(MODEL_DIR / "diabetes_model.pkl")
_liver    = joblib.load(MODEL_DIR / "liver_model.pkl")

DIABETES_MODEL  = _diabetes["model"]
DIABETES_SCALER = _diabetes["scaler"]
DIABETES_FEATS  = _diabetes["features"]
DIABETES_ACC    = _diabetes["accuracy"]
DIABETES_AUC    = _diabetes["auc"]

LIVER_MODEL     = _liver["model"]
LIVER_SCALER    = _liver["scaler"]
LIVER_FEATS     = _liver["features"]
LIVER_ACC       = _liver["accuracy"]
LIVER_AUC       = _liver["auc"]

# ── FIX 1: Corrected clinical reference ranges ────────────────────────────────
# Format: (low_normal, high_normal, danger, unit, label)
DIABETES_RANGES = {
    "Glucose":                  (70,   126,  200,  "mg/dL", "Glucose"),
    # FIX: Diastolic BP normal low is 60, not 90. A reading of 72 was wrongly shown as "low".
    "BloodPressure":            (60,    80,  90,   "mmHg",  "Blood Pressure (Diastolic)"),
    "SkinThickness":            (10,    40,  60,   "mm",    "Skin Thickness"),
    # FIX: Clinical fasting insulin normal is 2–25 μU/mL, not 10–12.
    "Insulin":                  (2,     25,  50,   "μU/mL", "Insulin"),
    "BMI":                      (18.5, 24.9, 30,   "kg/m²", "BMI"),
    "DiabetesPedigreeFunction": (0.3,   0.6, 1.0,  "",      "Diabetes Pedigree Fn."),
    "Age":                      (18,    40,  65,   "yrs",   "Age"),
}

# ── FIX 2: Corrected insulin classification thresholds ───────────────────────
# These now match clinical fasting insulin levels.
INSULIN_THRESHOLDS = {"low": 2, "normal_low": 2, "normal_high": 25, "high": 50}

def _classify_insulin(val):
    if val < INSULIN_THRESHOLDS["low"]:           return "Low"
    if val <= INSULIN_THRESHOLDS["normal_high"]:  return "Normal"
    if val <= INSULIN_THRESHOLDS["high"]:         return "Elevated"
    return "High"

# Liver clinical reference — Format: (low, high, mild, severe, unit, label)
LIVER_RANGES = {
    "Age":          (18,   65,  None, None, "yrs",   "Age"),
    "Gender":       (0,     1,  None, None, "",      "Gender (0=F,1=M)"),
    "TotalBili":    (0.2,  1.2,  2.5,  5.0, "mg/dL", "Total Bilirubin"),
    "DirectBili":   (0,    0.3,  1.0,  2.0, "mg/dL", "Direct Bilirubin"),
    "ALP":          (44,   147,  300,  600, "U/L",   "ALP"),
    "SGPT":         (7,     56,  120,  400, "U/L",   "SGPT / ALT"),
    "SGOT":         (10,    40,   80,  200, "U/L",   "SGOT / AST"),
    "TotalProtein": (6.0,  8.3,  None, None, "g/dL", "Total Protein"),
    "Albumin":      (3.5,  5.0,  None, None, "g/dL", "Albumin"),
    "AGRatio":      (1.0,  2.5,  None, None, "",     "A/G Ratio"),
}

# 5 disease-specific detection rules
DISEASE_RULES = [
    {"name": "Fatty Liver/Hepatitis",   "condition": "SGPT > 56 U/L OR SGOT > 40 U/L"},
    {"name": "Alcoholic Liver Disease", "condition": "SGOT/SGPT > 2.0 AND Albumin < 3.5 g/dL"},
    {"name": "Jaundice/Cirrhosis",      "condition": "TotalBili > 2.5 mg/dL AND Albumin < 3.5"},
    {"name": "Cholestasis",             "condition": "ALP > 147 U/L AND DirectBili > 0.3 mg/dL"},
    {"name": "Cirrhosis",               "condition": "Albumin < 3.5 g/dL AND A/G Ratio < 1.0"},
]

def _detect_liver_diseases(data: dict) -> list:
    """Evaluate the 5 disease-specific rules from the notebook."""
    sgot_sgpt = data["SGOT"] / max(1, data["SGPT"])
    results = []
    hit = data["SGPT"] > 56 or data["SGOT"] > 40
    results.append({"name": "Fatty Liver/Hepatitis", "detected": hit,
                    "detail": f"SGPT={data['SGPT']}, SGOT={data['SGOT']}"})
    hit = sgot_sgpt > 2.0 and data["Albumin"] < 3.5
    results.append({"name": "Alcoholic Liver Disease", "detected": hit,
                    "detail": f"SGOT/SGPT={sgot_sgpt:.2f}, Albumin={data['Albumin']}"})
    hit = data["TotalBili"] > 2.5 and data["Albumin"] < 3.5
    results.append({"name": "Jaundice/Cirrhosis", "detected": hit,
                    "detail": f"TotalBili={data['TotalBili']}, Albumin={data['Albumin']}"})
    hit = data["ALP"] > 147 and data["DirectBili"] > 0.3
    results.append({"name": "Cholestasis", "detected": hit,
                    "detail": f"ALP={data['ALP']}, DirectBili={data['DirectBili']}"})
    hit = data["Albumin"] < 3.5 and data["AGRatio"] < 1.0
    results.append({"name": "Cirrhosis", "detected": hit,
                    "detail": f"Albumin={data['Albumin']}, A/G={data['AGRatio']}"})
    return results


def _status(val, lo, hi, danger_or_mild=None, severe=None):
    """
    Return status string.
    FIX 3: Handles None mild/severe gracefully instead of passing hi as danger.
    """
    if val < lo:   return "low"
    if val <= hi:  return "normal"

    # Fields with no severity tiers (TotalProtein, Albumin, AGRatio, Age, Gender)
    if danger_or_mild is None:
        return "high"

    # Liver-style tiered: elevated → mild → severe
    if severe is not None:
        if val <= danger_or_mild: return "elevated"
        if val <= severe:         return "mild"
        return "severe"

    # Diabetes-style: elevated → high
    if val <= danger_or_mild: return "elevated"
    return "high"


def _liver_severity_score(disease_detections: list, data: dict) -> tuple:
    """
    Compute a severity-weighted score from detected diseases.
    Used ONLY for labelling severity — NOT for overriding ML probability.
    Returns (disease_risk_score, severity_label, per_disease_severity).
    """
    DISEASE_WEIGHTS = {
        "Fatty Liver/Hepatitis":   0.15,
        "Alcoholic Liver Disease": 0.20,
        "Jaundice/Cirrhosis":      0.20,
        "Cholestasis":             0.15,
        "Cirrhosis":               0.25,
    }

    total = 0.0
    per_disease = {}
    for d in disease_detections:
        if d["detected"]:
            weight = DISEASE_WEIGHTS.get(d["name"], 0.15)
            severity_mult = 1.0
            if d["name"] == "Fatty Liver/Hepatitis":
                sgpt_excess = max(0, data["SGPT"] - 56) / 56
                sgot_excess = max(0, data["SGOT"] - 40) / 40
                severity_mult = 1.0 + min(1.0, max(sgpt_excess, sgot_excess))
            elif d["name"] == "Jaundice/Cirrhosis":
                bili_excess = max(0, data["TotalBili"] - 2.5) / 2.5
                severity_mult = 1.0 + min(1.0, bili_excess)
            elif d["name"] == "Cirrhosis":
                alb_deficit = max(0, 3.5 - data["Albumin"]) / 3.5
                ag_deficit  = max(0, 1.0 - data["AGRatio"]) / 1.0
                severity_mult = 1.0 + min(1.0, alb_deficit + ag_deficit)
            elif d["name"] == "Alcoholic Liver Disease":
                ratio = data["SGOT"] / max(1, data["SGPT"])
                severity_mult = 1.0 + min(1.0, max(0, ratio - 2.0))
            elif d["name"] == "Cholestasis":
                alp_excess = max(0, data["ALP"] - 147) / 147
                severity_mult = 1.0 + min(1.0, alp_excess)

            adjusted = weight * severity_mult
            total += adjusted

            if severity_mult >= 1.8:   per_disease[d["name"]] = "Severe"
            elif severity_mult >= 1.3: per_disease[d["name"]] = "Moderate"
            else:                      per_disease[d["name"]] = "Mild"
        else:
            per_disease[d["name"]] = "Clear"

    disease_score = min(1.0, total)

    detected_count = sum(1 for d in disease_detections if d["detected"])
    if detected_count == 0:       severity = "Normal"
    elif disease_score < 0.25:    severity = "Mild"
    elif disease_score < 0.50:    severity = "Moderate"
    elif disease_score < 0.75:    severity = "Severe"
    else:                         severity = "Critical"

    return disease_score, severity, per_disease


def predict_diabetes(data: dict) -> dict:
    vals  = [data[f] for f in DIABETES_FEATS]
    arr   = np.array(vals).reshape(1, -1)
    arr_s = DIABETES_SCALER.transform(arr)
    prob  = float(DIABETES_MODEL.predict_proba(arr_s)[0][1])
    pred  = int(DIABETES_MODEL.predict(arr_s)[0])

    if prob < 0.35:   risk = "Low"
    elif prob < 0.65: risk = "Moderate"
    else:             risk = "High"

    biomarkers = []
    for feat, (lo, hi, danger, unit, label) in DIABETES_RANGES.items():
        v = data[feat]
        bm = {
            "feature":     feat,
            "label":       label,
            "value":       round(v, 2),
            "unit":        unit,
            "status":      _status(v, lo, hi, danger),
            "normal_low":  lo,
            "normal_high": hi,
        }
        if feat == "Insulin":
            bm["insulin_level"] = _classify_insulin(v)
        biomarkers.append(bm)

    alerts = []
    g = data["Glucose"]
    if g >= 126:   alerts.append({"level": "danger",  "msg": f"Glucose {g} mg/dL ≥ 126 — Meets WHO diagnostic threshold for diabetes"})
    elif g >= 100: alerts.append({"level": "warning", "msg": f"Glucose {g} mg/dL — Pre-diabetic range (100–125)"})
    if data["BMI"] >= 30:             alerts.append({"level": "warning", "msg": f"BMI {data['BMI']:.1f} kg/m² — Obesity is a major modifiable risk factor"})
    if data["BloodPressure"] >= 90:   alerts.append({"level": "danger",  "msg": f"Diastolic BP {data['BloodPressure']} mmHg — Stage 2 Hypertension"})
    elif data["BloodPressure"] >= 80: alerts.append({"level": "warning", "msg": f"Diastolic BP {data['BloodPressure']} mmHg — Elevated (Stage 1)"})
    if data["DiabetesPedigreeFunction"] > 1.0: alerts.append({"level": "danger",  "msg": "Very high Diabetes Pedigree Function — Very strong genetic predisposition"})
    elif data["DiabetesPedigreeFunction"] > 0.6: alerts.append({"level": "warning", "msg": "High Diabetes Pedigree Function — Strong genetic predisposition"})
    if data["Age"] > 65:   alerts.append({"level": "danger",  "msg": f"Age {data['Age']} — High risk bracket (>65)"})
    elif data["Age"] > 40: alerts.append({"level": "info",    "msg": f"Age {data['Age']} — Risk increases after 40"})
    ins     = data["Insulin"]
    ins_lvl = _classify_insulin(ins)
    if ins_lvl == "High":      alerts.append({"level": "danger",  "msg": f"Insulin {ins} μU/mL — High (>50)"})
    elif ins_lvl == "Elevated": alerts.append({"level": "warning", "msg": f"Insulin {ins} μU/mL — Elevated (25–50)"})
    elif ins_lvl == "Low":     alerts.append({"level": "warning", "msg": f"Insulin {ins} μU/mL — Low (<2)"})

    recs = []
    if prob >= 0.65:   recs += ["Initiate HbA1c + OGTT immediately", "Endocrinology referral — consider Metformin", "Monthly glucose monitoring"]
    elif prob >= 0.35: recs += ["3-month lifestyle intervention", "Quarterly fasting glucose checks", "Dietitian referral"]
    else:              recs += ["Annual screening sufficient", "Maintain healthy BMI and diet"]

    return {
        "probability":     round(prob, 4),
        "probability_pct": round(prob * 100, 1),
        "prediction":      pred,
        "risk_level":      risk,
        "biomarkers":      biomarkers,
        "alerts":          alerts,
        "recommendations": recs,
        "model_accuracy":  DIABETES_ACC,
        "model_auc":       DIABETES_AUC,
    }


def predict_liver(data: dict) -> dict:
    vals    = [data[f] for f in LIVER_FEATS]
    arr     = np.array(vals).reshape(1, -1)
    arr_s   = LIVER_SCALER.transform(arr)

    # ── FIX 4: ML model probability is the primary source of truth ────────────
    # The old code overrode the ML model with a rule-based composite score,
    # giving ML only 5–30% weight. Now ML probability is used directly.
    # Rule-based disease detection is used only for labels, alerts, and
    # severity classification — NOT to inflate the risk percentage.
    ml_prob = float(LIVER_MODEL.predict_proba(arr_s)[0][1])
    pred    = int(LIVER_MODEL.predict(arr_s)[0])
    prob    = ml_prob   # ← ML model is the single source of risk probability

    # Disease detection — used for clinical context, NOT probability override
    disease_detections = _detect_liver_diseases(data)
    detected_names     = [d["name"] for d in disease_detections if d["detected"]]
    detected_count     = len(detected_names)

    # Severity score used ONLY for the severity label, not for probability
    disease_score, severity, per_disease_severity = _liver_severity_score(disease_detections, data)

    # Risk level thresholds based purely on ML model probability
    if prob < 0.25:   risk = "Low"
    elif prob < 0.50: risk = "Moderate"
    elif prob < 0.70: risk = "High"
    else:             risk = "Critical"

    biomarkers = []
    for feat, (lo, hi, mild, severe, unit, label) in LIVER_RANGES.items():
        v = data[feat]
        # FIX 3 applied here: pass mild and severe correctly (both may be None)
        biomarkers.append({
            "feature":     feat,
            "label":       label,
            "value":       round(v, 2),
            "unit":        unit,
            "status":      _status(v, lo, hi, mild, severe),
            "normal_low":  lo,
            "normal_high": hi,
        })

    for d in disease_detections:
        d["severity"] = per_disease_severity.get(d["name"], "Clear")

    sgot_sgpt_ratio = data["SGOT"] / max(1, data["SGPT"])

    alerts = []
    if data["TotalBili"] > 2.5: alerts.append({"level": "danger",  "msg": f"Total Bilirubin {data['TotalBili']} mg/dL > 2.5 — Clinical jaundice threshold"})
    if data["SGPT"] > 56:       alerts.append({"level": "warning", "msg": f"SGPT/ALT {data['SGPT']} U/L elevated — Hepatocyte damage marker"})
    if data["SGOT"] > 40:       alerts.append({"level": "warning", "msg": f"SGOT/AST {data['SGOT']} U/L elevated"})
    if sgot_sgpt_ratio > 2 and data["Albumin"] < 3.5:
        alerts.append({"level": "danger", "msg": f"SGOT/SGPT ratio {sgot_sgpt_ratio:.1f} > 2 AND Albumin low — Pattern suggests alcoholic hepatitis"})
    if data["ALP"] > 147:       alerts.append({"level": "warning", "msg": f"ALP {data['ALP']} U/L elevated — Possible biliary disease"})
    if data["Albumin"] < 3.5:   alerts.append({"level": "danger",  "msg": f"Albumin {data['Albumin']} g/dL < 3.5 — Impaired liver synthetic function"})
    if data["AGRatio"] < 1.0:   alerts.append({"level": "warning", "msg": f"A/G Ratio {data['AGRatio']} < 1.0 — Possible cirrhosis"})

    recs = []
    if "Cirrhosis" in detected_names or "Jaundice/Cirrhosis" in detected_names:
        recs += ["Urgent hepatology referral", "Liver biopsy or Fibroscan required",
                 "Avoid ALL hepatotoxic medications and alcohol",
                 "Monitor for hepatic encephalopathy and variceal bleeding"]
    if "Alcoholic Liver Disease" in detected_names:
        recs += ["Immediate alcohol cessation — mandatory",
                 "Nutritional support and thiamine supplementation",
                 "SGOT/SGPT ratio monitoring every 2 weeks"]
    if "Cholestasis" in detected_names:
        recs += ["Biliary ultrasound + MRCP imaging",
                 "Evaluate for biliary obstruction or primary biliary cholangitis"]
    if "Fatty Liver/Hepatitis" in detected_names:
        recs += ["Hepatitis viral panel (A, B, C)",
                 "Weight management and dietary intervention",
                 "Repeat liver enzymes in 4–6 weeks"]
    if not recs:
        if prob >= 0.50: recs += ["Hepatology outpatient appointment", "Repeat LFTs in 4–6 weeks", "Alcohol cessation counselling"]
        else:            recs += ["Annual LFT screening", "Healthy diet, avoid alcohol"]
    if detected_count >= 3:
        recs.append("Comprehensive liver imaging (CT/MRI) recommended")
        recs.append("Monthly follow-up until stabilization")

    return {
        "probability":        round(prob, 4),
        "probability_pct":    round(prob * 100, 1),
        "ml_model_prob":      round(ml_prob, 4),
        "ml_model_prob_pct":  round(ml_prob * 100, 1),
        "prediction":         pred,
        "risk_level":         risk,
        "liver_severity":     severity,
        "detected_count":     detected_count,
        "biomarkers":         biomarkers,
        "alerts":             alerts,
        "recommendations":    recs,
        "sgot_sgpt_ratio":    round(sgot_sgpt_ratio, 2),
        "disease_detections": disease_detections,
        "model_accuracy":     LIVER_ACC,
        "model_auc":          LIVER_AUC,
    }

