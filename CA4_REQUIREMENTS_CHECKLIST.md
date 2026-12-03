# CA4 requirements checklist — AgriSmart AI

This checklist maps the supplied project archive against the CSE305 CA4 brief. “Present” means the archive contains corresponding implementation or documentation; it does not independently certify correctness, originality, faculty approval or a live deployment.

## Assessment deliverables

| CA4 requirement | Evidence in this archive | Status / action |
|---|---|---|
| Jupyter Notebook with complete ML implementation | `notebooks/final_ml_project.ipynb` (79 cells) | Present; re-run in the documented environment before final submission |
| Complete fitted preprocessing + model artifact | `models/model_pipeline.joblib` | Present; verify load with pinned scikit-learn version |
| Backend API with `/health` and `/predict` | `backend/app.py`, `backend/routes/prediction.py` | Present |
| Functional frontend connected to backend | `frontend/app.py` (redesigned Streamlit dashboard calls FastAPI) | Present; demonstrate live in browser |
| Deployment information and live links | README has local run instructions | Public deployment URL is not evidenced; add actual URLs if deployed |
| Technical report | PDF and DOCX under `reports/` | Present; verify final author/course details and consistency |
| README and requirements | Root and backend requirements, README | Present and updated |
| End-to-end demonstration | API smoke test added; frontend workflow exists | Run and record a real frontend-to-API prediction for evaluation |

## Task-by-task mapping to the PDF

| CA4 task / requirement | Project evidence | Status |
|---|---|---|
| 1. Problem definition, stakeholders, classification objective, target and success criteria | Notebook sections 1–2; report | Present |
| 2. Dataset source, suitability, records, features, types and limitations | Notebook section 3; `dataset/Crop_recommendation.csv` | Present |
| 3. Dataset inspection, missing/duplicate/invalid checks, target distribution and row counts | Notebook sections 6–8 | Present |
| 4. EDA, feature/target relationships, correlation and domain plots with interpretation | Notebook section 9; `reports/figures/` | Present |
| 5. X/y split, fixed random state, preprocessing and leakage prevention | Notebook sections 12–13 | Present |
| 6. Feature engineering, identifier handling, transformations and selection rationale | Notebook sections 10–11; custom transformer modules | Present |
| 7. Baseline model and baseline metrics | Notebook section 14 | Present |
| 8. At least four individual ML algorithms and comparison | Notebook section 15 | Present |
| 9. Multiple evaluation metrics and comparison table | Notebook section 16 and final test evaluation | Present |
| 10. Cross-validation and stability discussion | Notebook section 17 | Present |
| 11. GridSearchCV or RandomizedSearchCV with CV and untouched test evaluation | Notebook section 18; uses RandomizedSearchCV | Present |
| 12. At least four ensemble approaches; Random Forest, two boosting methods and Voting/Stacking/Blending | Notebook section 19; Random Forest, AdaBoost, Gradient Boosting and Stacking | Present |
| 13. Model diversity and error disagreement analysis | Notebook section 20; disagreement matrix | Present |
| 14. Feature importance and explainability; avoid causal claims | Notebook section 21; permutation, Gini and SHAP | Present; explain in viva that importance is not causation |
| 15. Error analysis and incorrect predictions | Notebook section 22; validation/test error inspection | Present |
| 16. Final model selection with justification | Notebook section 23 | Present |
| 17. Export complete fitted pipeline, reload and verify | Notebook sections 24–26; `models/model_pipeline.joblib` | Present |
| 18. Backend loads artifact, does not retrain, returns structured JSON and validates input | `backend/routes/prediction.py`, `backend/schemas.py` | Present |
| 19. Functional UI with input form, real prediction and model information | `frontend/app.py` | Present |
| 20. Frontend/API/model integration and invalid input handling | Streamlit requests + FastAPI/Pydantic; `scripts/test_api.py` | Present; run demonstration |
| 21. Deployment steps and live prediction | Local run instructions in README | Partial; public URLs and deployed prediction proof are not in the archive |
| 22. Git/GitHub, requirements, README, reproducibility and structure | `.gitignore`, requirements, README and organized folders | Partial; no Git repository history or GitHub URL included |
| 23. Business interpretation, limitations, ethics/privacy/fairness, future improvements and production readiness | Notebook sections 30–33; report | Present; discuss dataset limitations and decision-support caveat |

## Notebook structure required by the brief

The notebook includes the 33 numbered sections requested in the PDF, from Project Title and Objective through Conclusion. It includes model export and reload verification, project architecture, backend API and frontend integration descriptions.

## Required visualisations

The archive includes 14 figure files under `reports/figures/`: target distribution, feature distributions, outlier analysis, feature-target relationships, correlation heatmap, domain-specific agroclimatic map, individual model comparison, full model leaderboard, model disagreement, permutation importance, Random Forest importance, SHAP importance, test confusion matrix, and ROC/PR/learning curves. Review that every plot has a readable title, labelled axes/legend where appropriate, and an interpretation in the notebook.

## Items the archive cannot prove

1. Faculty approval of the proposed project (the PDF says approval is compulsory).
2. A public deployment URL and a real prediction performed on that deployed instance.
3. A GitHub repository URL / commit history.
4. A recorded live end-to-end demonstration during assessment.
5. Your personal understanding and ability to explain all technical decisions during viva.

Complete these items with genuine evidence; do not invent URLs or claim a deployment/demo that has not been performed.

## Required notebook outline (33 sections from the CA4 brief)

1. Project Title and Objective
2. Problem Statement
3. Dataset Source and Description
4. Import Libraries
5. Load Dataset
6. Dataset Inspection
7. Data-Quality Checks
8. Data Cleaning
9. EDA
10. Feature Engineering
11. Feature Selection
12. Train/Validation/Test Split
13. Preprocessing Pipeline
14. Baseline Model
15. Multiple ML Models
16. Model Evaluation and Comparison
17. Cross-Validation
18. GridSearchCV / RandomizedSearchCV
19. Ensemble Learning
20. Model Diversity
21. Feature Importance / Explainability
22. Error Analysis
23. Final Model Selection
24. Final Preprocessing + Model Pipeline
25. Export `model_pipeline.joblib`
26. Reload and Verify Saved Pipeline
27. Project Architecture
28. Backend API
29. Frontend Integration
30. Final Findings
31. Limitations
32. Future Improvements
33. Conclusion

## Technical constraints and minimum project standard from the brief

- ML must remain the core of the project and use a meaningful real-world dataset.
- Compare at least four ML algorithms; Random Forest is compulsory.
- Include at least two boosting algorithms and at least one of Voting, Stacking or Blending.
- Demonstrate GridSearchCV or RandomizedSearchCV.
- Never use test data for training or hyperparameter selection.
- Save the complete preprocessing + model pipeline as `.joblib`.
- Backend must provide `/health` and `/predict`; it must load the saved artifact rather than retrain per request.
- Frontend must display actual backend predictions; static screenshots alone are insufficient.
- Avoid hardcoded absolute paths and use reproducible random states where appropriate.
- Base conclusions on actual outputs and interpret graphs.
- Be ready to explain implementation and technical decisions during viva.

The PDF's minimum-standard section also states that basic EDA alone, a single ML algorithm, a single metric, a notebook-only submission, or a static UI are insufficient.
