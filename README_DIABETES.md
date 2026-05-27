# 🩺 Diabetes Prediction Model Documentation

This model is designed to predict the risk of diabetes based on patient metabolic biomarkers. It uses a robust ensemble approach to provide high-confidence predictions.

## 🧠 Model Architecture: Voting Ensemble
The model combines three high-performing algorithms to minimize variance and bias:
1.  **Support Vector Machine (SVM)**: Tuned for high-dimensional classification.
2.  **Random Forest (RF)**: Provides stability and handles non-linear relationships.
3.  **Gradient Boosting (GBT)**: Focuses on correcting residual errors from previous iterations.

## 📊 Performance Metrics
- **Accuracy**: 78.57%
- **AUC (Area Under Curve)**: 0.84
- **Precision/Recall**: Balanced for clinical risk assessment.

## 🧪 Clinical Features (Biomarkers)
The model processes the following 7 features:
- **Glucose**: Fasting plasma glucose (mg/dL)
- **Blood Pressure**: Diastolic BP (mmHg)
- **Skin Thickness**: Triceps skin fold thickness (mm)
- **Insulin**: 2-hour serum insulin (μU/mL)
- **BMI**: Body Mass Index (kg/m²)
- **Diabetes Pedigree Function**: Genetic risk score
- **Age**: Patient age in years

## ⚠️ Clinical Alerts & Logic
The system automatically generates alerts based on WHO diagnostic thresholds:
- **Glucose ≥ 126 mg/dL**: Meets WHO diagnostic threshold for diabetes.
- **BMI ≥ 30**: Classified as Obesity, a major modifiable risk factor.
- **Blood Pressure ≥ 90**: Stage 2 Hypertension.
- **Insulin > 50 μU/mL**: High fasting insulin levels.

## 🛠️ Implementation Details
- **Framework**: Scikit-Learn
- **Scaling**: StandardScaler (fitted on training data)
- **Serialization**: Joblib (`diabetes_model.pkl`)
