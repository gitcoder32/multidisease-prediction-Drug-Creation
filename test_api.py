import requests
r = requests.post('http://localhost:8000/predict/liver', json={
    'Age':52,'Gender':1,'TotalBili':2.0,'DirectBili':1.2,
    'ALP':350,'SGPT':85,'SGOT':190,
    'TotalProtein':5.5,'Albumin':2.8,'AGRatio':0.6
})
d = r.json()['data']
print(f"Risk: {d['probability_pct']}% {d['risk_level']}")
print(f"ML Model Raw: {d['ml_model_prob_pct']}%")
print(f"Severity: {d['liver_severity']}")
print(f"Detected: {d['detected_count']}/5")
for det in d['disease_detections']:
    tag = "DETECTED" if det['detected'] else "clear"
    print(f"  {det['name']}: {tag}")
