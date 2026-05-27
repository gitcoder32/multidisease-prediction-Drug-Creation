# 🏥 APP — Unified Health Platform

APP is a centralized diagnostic dashboard...

## 🛠️ Technology Stack

### Backend & API
- **FastAPI**: High-performance web framework for building APIs with Python.
- **Pydantic**: Data validation and settings management using Python type annotations.
- **Uvicorn**: ASGI web server implementation.
- **Jinja2**: Templating engine for the web dashboard.

### Machine Learning
- **Scikit-Learn**: The core library used for model training, scaling, and ensemble methods.
- **Voting Ensemble**: Meta-classifiers combining multiple algorithms (SVM, RF, GBT) for superior performance.
- **Joblib**: Used for serializing and loading trained models and scalers.
- **Pandas & NumPy**: Essential libraries for data manipulation and numerical operations.

---

## 📁 Project Structure

```
medisense/
├── main.py                  ← FastAPI entry point & API routes
├── schemas.py               ← Pydantic data validation models
├── requirements.txt         ← Project dependencies
├── README_DIABETES.md       ← Detailed Diabetes Model Documentation
├── README_LIVER.md          ← Detailed Liver Model Documentation
├── models/
│   ├── diabetes_model.pkl   ← Trained Diabetes Ensemble (SVM + RF + GBT)
│   └── liver_model.pkl      ← Trained Liver Ensemble (RF + GBT)
├── utils/
│   └── predictor.py         ← Prediction logic, Scaling, & Clinical rules
├── templates/
│   └── index.html           ← Responsive Web Dashboard UI
└── static/                  ← CSS, JS, and Image assets
```

---

## 🔍 Model Overview

| Model | Architecture | Accuracy | AUC | Detailed Docs |
| :--- | :--- | :--- | :--- | :--- |
| **Diabetes** | Voting (SVM+RF+GBT) | 78.57% | 0.84 | [README_DIABETES.md](README_DIABETES.md) |
| **Liver** | Voting (RF+GBT) | 60.68% | 0.67 | [README_LIVER.md](README_LIVER.md) |

---

## 🚀 Getting Started

### 1. Setup Environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Mac/Linux
source .venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
uvicorn main:app --reload --port 8000
```

### 4. Access the Dashboard
- **Web UI**: [http://localhost:8000](http://localhost:8000)
- **Interactive API Docs**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📡 API Usage

### Combined Risk Assessment
**POST** `/predict/combined`
```bash
curl -X POST http://localhost:8000/predict/combined \
  -H "Content-Type: application/json" \
  -d '{
    "diabetes": {
      "Glucose": 148, "BloodPressure": 72, "SkinThickness": 35,
      "Insulin": 80, "BMI": 33.6, "DiabetesPedigreeFunction": 0.627, "Age": 50
    },
    "liver": {
      "Age": 50, "Gender": 1, "TotalBili": 2.1, "DirectBili": 0.8,
      "ALP": 320, "SGPT": 78, "SGOT": 95, "TotalProtein": 6.2,
      "Albumin": 3.1, "AGRatio": 0.7
    }
  }'
```

---

## 🛠️ Features
- **Real-time Prediction**: Instant risk scoring from patient data.
- **Clinical Alerts**: Automated warnings based on WHO and clinical thresholds.
- **Severity Classification**: Rule-based categorization (Normal, Mild, Moderate, Severe, Critical).
- **Tailored Recommendations**: Data-driven medical advice for patient management.

---

## 🧬 Protein Structure Analysis

Protein structures generated using Google AlphaFold for biological target research:

![Protein Structure](images/protein_structure.png)

This visualization demonstrates the 3D protein folding predictions used in disease research and drug discovery pipelines.
