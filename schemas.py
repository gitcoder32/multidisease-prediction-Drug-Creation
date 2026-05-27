"""
schemas.py
Pydantic models for request validation and response serialisation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


# ── Diabetes input ────────────────────────────────────────────────────────────
class DiabetesInput(BaseModel):
    Glucose:                  float = Field(..., ge=50,   le=300,  example=120,  description="Plasma glucose (mg/dL)")
    BloodPressure:            float = Field(..., ge=40,   le=200,  example=80,   description="Diastolic blood pressure (mmHg)")
    SkinThickness:            float = Field(..., ge=0,    le=100,  example=20,   description="Triceps skin fold thickness (mm)")
    Insulin:                  float = Field(..., ge=0,    le=850,  example=80,   description="2-hour serum insulin (μU/mL)")
    BMI:                      float = Field(..., ge=10,   le=70,   example=30.0, description="Body mass index (kg/m²)")
    DiabetesPedigreeFunction: float = Field(..., ge=0.08, le=2.5,  example=0.47, description="Diabetes pedigree function")
    Age:                      float = Field(..., ge=18,   le=120,  example=42,   description="Age in years")

    class Config:
        json_schema_extra = {
            "example": {
                "Glucose": 148,
                "BloodPressure": 72,
                "SkinThickness": 35,
                "Insulin": 0,
                "BMI": 33.6,
                "DiabetesPedigreeFunction": 0.627,
                "Age": 50
            }
        }


# ── Liver input ───────────────────────────────────────────────────────────────
class LiverInput(BaseModel):
    Age:          float = Field(..., ge=4,   le=90,   example=45,  description="Age in years")
    Gender:       int   = Field(..., ge=0,   le=1,    example=1,   description="Gender: 1=Male, 0=Female")
    TotalBili:    float = Field(..., ge=0.2, le=75,   example=0.9, description="Total Bilirubin (mg/dL)")
    DirectBili:   float = Field(..., ge=0,   le=20,   example=0.2, description="Direct Bilirubin (mg/dL)")
    ALP:          float = Field(..., ge=10,  le=2000, example=200, description="Alkaline Phosphatase (U/L)")
    SGPT:         float = Field(..., ge=1,   le=2000, example=45,  description="SGPT / ALT (U/L)")
    SGOT:         float = Field(..., ge=1,   le=2000, example=30,  description="SGOT / AST (U/L)")
    TotalProtein: float = Field(..., ge=2,   le=10,   example=6.8, description="Total Proteins (g/dL)")
    Albumin:      float = Field(..., ge=0.5, le=5.5,  example=3.5, description="Albumin (g/dL)")
    AGRatio:      float = Field(..., ge=0.2, le=3.0,  example=0.9, description="Albumin/Globulin Ratio")

    class Config:
        json_schema_extra = {
            "example": {
                "Age": 45, "Gender": 1, "TotalBili": 0.7, "DirectBili": 0.1,
                "ALP": 187, "SGPT": 16, "SGOT": 18, "TotalProtein": 6.8,
                "Albumin": 3.3, "AGRatio": 0.9
            }
        }



# ── Response pieces ───────────────────────────────────────────────────────────
class Biomarker(BaseModel):
    feature:      str
    label:        str
    value:        float
    unit:         str
    status:       str   # normal | low | elevated | high
    normal_low:   float
    normal_high:  float

class Alert(BaseModel):
    level: str   # danger | warning | info
    msg:   str

class DiseaseResult(BaseModel):
    probability:     float
    probability_pct: float
    prediction:      int        # 0 = negative, 1 = positive
    risk_level:      str        # Low | Moderate | High
    biomarkers:      List[Biomarker]
    alerts:          List[Alert]
    recommendations: List[str]
    model_accuracy:  float
    model_auc:       float

class LiverResult(DiseaseResult):
    sgot_sgpt_ratio: float
