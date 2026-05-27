"""
main.py
APP — Combined Diabetes & Liver Disease Prediction API
Run:  uvicorn main:app --reload --port 8000
Docs: http://localhost:8000/docs
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
import time

from schemas import DiabetesInput, LiverInput
from utils.predictor import (
    predict_diabetes, predict_liver,
    DIABETES_ACC, DIABETES_AUC, LIVER_ACC, LIVER_AUC,
    DIABETES_FEATS, LIVER_FEATS,
)


# ── App lifecycle ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("APP - models loaded and ready")
    yield
    print("Shutting down")


app = FastAPI(
    title="APP",
    description="""
## Combined Diabetes & Liver Disease Prediction API

Predict **diabetes risk** and **liver disease risk** from patient biomarkers
using trained Voting Ensemble models (SVM + Random Forest + Gradient Boosting).

### Endpoints
| Method | Path | Description |
|--------|------|-------------|
| GET  | `/`              | Web dashboard UI |
| GET  | `/health`        | Server & model status |
| POST | `/predict/diabetes` | Diabetes risk prediction |
| POST | `/predict/liver`    | Liver disease prediction |
| POST | `/predict/combined` | Both predictions + health score |
| GET  | `/model/info`    | Model performance metrics |

### Models
- **Diabetes**: Voting Ensemble (Tuned SVM + RF + GBT) · Accuracy: 78.57% · AUC: 0.84
- **Liver**: Voting Ensemble (RF + GBT) · Accuracy: 60.68% · AUC: 0.67
    """,
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — allow all origins in development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files & templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ── Middleware: request timing ────────────────────────────────────────────────
@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.time()-start)*1000:.2f}ms"
    return response


# ── UI route ──────────────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {
        "diabetes_acc": DIABETES_ACC,
        "diabetes_auc": DIABETES_AUC,
        "liver_acc":    LIVER_ACC,
        "liver_auc":    LIVER_AUC,
    })


# ── Health check ──────────────────────────────────────────────────────────────
@app.get("/health", tags=["Status"])
async def health():
    return {
        "status": "ok",
        "models": {
            "diabetes": {"loaded": True, "accuracy": DIABETES_ACC, "auc": DIABETES_AUC},
            "liver":    {"loaded": True, "accuracy": LIVER_ACC,    "auc": LIVER_AUC},
        },
        "version": "2.0.0",
    }





# ── Diabetes prediction ───────────────────────────────────────────────────────
@app.post("/predict/diabetes", tags=["Predictions"])
async def diabetes_prediction(payload: DiabetesInput):
    """
    Predict diabetes risk from 7 biomarkers.

    - **Glucose**: Fasting plasma glucose (mg/dL)
    - **BloodPressure**: Diastolic BP (mmHg)
    - **SkinThickness**: Triceps skin fold (mm)
    - **Insulin**: 2-hr serum insulin (μU/mL)
    - **BMI**: Body Mass Index (kg/m²)
    - **DiabetesPedigreeFunction**: Genetic risk score
    - **Age**: Patient age (years)
    """
    try:
        result = predict_diabetes(payload.model_dump())
        return JSONResponse(content={"success": True, "data": result})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Liver prediction ──────────────────────────────────────────────────────────
@app.post("/predict/liver", tags=["Predictions"])
async def liver_prediction(payload: LiverInput):
    """
    Predict liver disease risk from 10 LFT (Liver Function Test) parameters.

    - **TotalBili**: Total Bilirubin (mg/dL) — Normal: 0.2–1.2
    - **DirectBili**: Direct Bilirubin (mg/dL) — Normal: 0–0.3
    - **ALP**: Alkaline Phosphatase (U/L) — Normal: 44–147
    - **SGPT**: ALT (U/L) — Normal: 7–56
    - **SGOT**: AST (U/L) — Normal: 10–40
    - **TotalProtein**: Total Proteins (g/dL) — Normal: 6–8.3
    - **Albumin**: Albumin (g/dL) — Normal: 3.5–5.0
    - **AGRatio**: Albumin/Globulin Ratio — Normal: 1.0–2.5
    """
    try:
        result = predict_liver(payload.model_dump())
        return JSONResponse(content={"success": True, "data": result})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



