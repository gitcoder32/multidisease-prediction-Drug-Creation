# 🧪 Liver Disease Prediction Model Documentation

A specialized diagnostic model that evaluates liver function test (LFT) results to predict disease risk and classify potential conditions.

## 🧠 Model Architecture: Voting Ensemble
The system uses a Voting Ensemble of tree-based models, which are generally superior for medical tabular data:
1.  **Random Forest (RF)**: Handles outliers and missing values effectively by averaging multiple decision trees.
2.  **Gradient Boosting (GBT)**: Provides high accuracy by sequentially building trees that minimize the loss function.

## 📊 Performance Metrics
- **Accuracy**: 60.68%
- **AUC**: 0.67
- **Clinical Integration**: Supplemented by 5 rule-based diagnostic checks to provide specific clinical context.

## 🧪 Features (Liver Function Tests)
The model analyzes 10 parameters:
- **Total Bilirubin / Direct Bilirubin**: Markers for jaundice and bile flow.
- **ALP (Alkaline Phosphatase)**: Marker for biliary obstruction.
- **SGPT (ALT) / SGOT (AST)**: Indicators of hepatocyte damage.
- **Total Protein / Albumin**: Measures of liver synthetic function.
- **A/G Ratio**: Ratio of albumin to globulin.
- **Age & Gender**: Demographic risk factors.

## 🔬 Specialized Disease Detection Rules
Beyond the ML probability, the system implements 5 specific diagnostic patterns:
1.  **Fatty Liver / Hepatitis**: High SGPT/SGOT levels.
2.  **Alcoholic Liver Disease**: SGOT/SGPT ratio > 2.0 with low Albumin.
3.  **Jaundice / Cirrhosis**: High Total Bilirubin with low Albumin.
4.  **Cholestasis**: High ALP with high Direct Bilirubin.
5.  **Cirrhosis**: Low Albumin with low A/G Ratio.

## 🛠️ Implementation Details
- **Framework**: Scikit-Learn
- **Scaling**: StandardScaler
- **Serialization**: Joblib (`liver_model.pkl`)
