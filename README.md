# AgriSmart AI — Intelligent Crop Recommendation System

**Course:** CSE305 — Machine Learning Fundamentals (CA4)  
**ML task:** 22-class crop recommendation (classification)  
**Dataset:** 2,200 records, 7 numeric inputs, 22 crop classes

AgriSmart AI estimates a suitable crop category from soil macronutrients and climate measurements. It is an educational decision-support prototype, not a substitute for local soil testing or professional agronomic advice.

## What is included

- Complete 33-section Jupyter Notebook: EDA, cleaning, feature engineering/selection, train-validation-test split, preprocessing, baseline, four individual algorithms, cross-validation, RandomizedSearchCV, ensembles, model diversity, explainability, error analysis, model selection and Joblib reload verification.
- Required ensemble coverage: Random Forest, AdaBoost, Gradient Boosting and Stacking Classifier.
- Saved fitted pipeline: `models/model_pipeline.joblib` (preprocessing + feature engineering + classifier).
- FastAPI backend with `GET /health` and `POST /predict`; loads the saved model once and does not retrain per request.
- Redesigned Streamlit frontend with a modern dashboard, single prediction, top-3 crop ranking, batch CSV predictions/download, model insights and project architecture.
- Technical report (PDF and DOCX), architecture diagram, CA4 checklist and generated figures.

## Project structure

```text
AgriSmart-AI-CA4/
├── dataset/Crop_recommendation.csv
├── notebooks/final_ml_project.ipynb
├── models/model_pipeline.joblib
├── models/model_metadata.json
├── backend/app.py
├── backend/routes/prediction.py
├── backend/schemas.py
├── backend/custom_transformers.py
├── frontend/app.py
├── reports/AgriSmart_AI_CA4_Report.pdf
├── reports/AgriSmart_AI_CA4_Report.docx
├── reports/figures/
├── scripts/
├── architecture.png
├── CA4_REQUIREMENTS_CHECKLIST.md
└── requirements.txt
```

## Setup (Windows PowerShell)

Open PowerShell in the extracted project folder. Use Python 3.13 and the pinned scikit-learn version because the supplied Joblib artifact was serialized with scikit-learn 1.9.1.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

## Run the application

**Terminal 1 — Backend API** (from the project root):

```powershell
.venv\Scripts\Activate.ps1
python -m uvicorn app:app --app-dir backend --host 127.0.0.1 --port 8000
```

- API health: http://127.0.0.1:8000/health
- Swagger docs: http://127.0.0.1:8000/docs

Health should report `model_loaded: true`.

**Terminal 2 — Frontend** (from the project root):

```powershell
.venv\Scripts\Activate.ps1
python -m streamlit run frontend/app.py
```

Open the local URL shown by Streamlit (normally http://localhost:8501). The frontend calls the FastAPI backend. The default backend URL is `http://127.0.0.1:8000`; override it with the `AGRISMART_API_URL` environment variable or the sidebar field.

## API example

`POST /predict` JSON body:

```json
{
  "N": 90, "P": 42, "K": 43,
  "temperature": 20.88, "humidity": 82,
  "ph": 6.5, "rainfall": 202.93
}
```

The response includes the recommended crop, confidence, top-three crop ranking and engineered agronomic indicators. Pydantic validates the input ranges.

## Notebook

Open `notebooks/final_ml_project.ipynb` in Jupyter from the project root. The notebook uses the relative path `dataset/Crop_recommendation.csv`. Run all cells from top to bottom if you want to reproduce the experiments and regenerate the model and figures. Reproduction can take time because cross-validation, search, ensembles and SHAP are included. Do not use the held-out test partition for model selection.

## Recorded results

The included metadata records the final Stacking Classifier's held-out test results: accuracy 99.39%, macro precision 99.43%, macro recall 99.39%, macro F1 99.39%, macro ROC-AUC 1.0000 and macro PR-AUC 1.0000. These are the saved experiment results for this dataset split; they are not a guarantee of real-world crop success or exact reproduction on every environment. Review the notebook/report and explain the dataset limitations during viva.

## Important compatibility and safety notes

- `model_pipeline.joblib` is a Python pickle-based artifact. Load only this trusted project artifact.
- Keep `backend/custom_transformers.py` alongside the model because the serialized pipeline uses the custom `AgronomicFeatureEngineer`.
- Use the pinned scikit-learn 1.9.1 environment for artifact compatibility.
- The dataset is a small benchmark (100 records per crop) and does not capture every region, season, soil texture, irrigation practice or crop variety. Validate any practical decision with local data and an agricultural expert.
- No public deployment URL is included; add genuine Render/GitHub links after deployment.

## CA4 mapping

See `CA4_REQUIREMENTS_CHECKLIST.md` for the detailed mapping of the notebook, model, API, UI, figures and report to the CA4 brief.
