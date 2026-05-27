"""Quick test script for predictor output."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from utils.predictor import predict_diabetes, predict_liver

# Test diabetes with notebook sample_male
d = predict_diabetes({
    'Glucose': 145, 'BloodPressure': 82, 'SkinThickness': 30,
    'Insulin': 130, 'BMI': 34.2, 'DiabetesPedigreeFunction': 0.52, 'Age': 45
})
print("=== DIABETES ===")
print(f"Risk: {d['risk_level']} ({d['probability_pct']}%)")
for b in d['biomarkers']:
    extra = f" [Insulin Level: {b['insulin_level']}]" if b.get('insulin_level') else ""
    print(f"  {b['label']}: {b['value']} -> {b['status']}{extra}")
print("Alerts:")
for a in d['alerts']:
    print(f"  [{a['level']}] {a['msg']}")

print()

# Test liver with notebook Case 2 (Alcoholic Liver Disease)
l = predict_liver({
    'Age': 52, 'Gender': 1, 'TotalBili': 2.0, 'DirectBili': 0.9,
    'ALP': 160, 'SGPT': 38, 'SGOT': 85,
    'TotalProtein': 6.0, 'Albumin': 3.1, 'AGRatio': 0.8
})
print("=== LIVER ===")
print(f"Risk: {l['risk_level']} ({l['probability_pct']}%)")
for b in l['biomarkers']:
    print(f"  {b['label']}: {b['value']} -> {b['status']}")
print("Disease Detections:")
for dd in l['disease_detections']:
    tag = "DETECTED" if dd['detected'] else "clear"
    print(f"  {dd['name']}: {tag} ({dd['detail']})")
