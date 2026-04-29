# SenseStocks — AI-powered Financial Document Analysis & Stock Prediction

A concise summary of the SenseStocks project: what it does, the technologies used, where those technologies are used in the repository, how the ML models work, and how accuracy is reported and measured.

---

## 🚀 Project Objective
SenseStocks is an AI-enabled financial analytics platform that extracts insights from documents and market data, performs sentiment analysis (financial text), and produces price/policy predictions and recommendations (HOLD / NOT HOLD / BUY / SELL) shown on a real-time dashboard.

Key goals:
- Turn financial documents into structured insights
- Analyze sentiment using finance-tuned language models (FinBERT) plus rules
- Predict short/medium-term price movement using time-series (LSTM) and classical models (RandomForest, SVM), combined via an ensemble
- Provide a dashboard for users to explore predictions, model metrics, and document analytics

---

## 🔧 Tech Stack & Where It's Used

Root: `D:/for safer save/SenseStocks`

- Backend: `SenseStocks/backend`
  - FastAPI + Uvicorn — API server (app/main.py, run.py)
  - Data processing: pandas, numpy
  - Model storage: joblib, Keras .h5
  - Model code & training: scikit-learn, xgboost (in requirements), TensorFlow (Keras), PyTorch & transformers
  - Sentiment model: `ProsusAI/finbert` via Hugging Face Transformers (app/services/sentiment_analyzer.py)

- ML components:
  - LSTM sequence model (TensorFlow/Keras) — `app/services/ml/lstm_model.py`
  - Feature engineering — `app/services/ml/feature_engineering.py`
  - Traditional ML models: RandomForest (Regressor/Classifier), SVR, GradientBoosting — in training scripts
  - Ensemble logic combining LSTM + RandomForest + SVM — `ensemble_predictor.py`

- Frontend: `SenseStocks/frontend`
  - React + TypeScript + Vite
  - Styling: Tailwind CSS + shadcn UI patterns
  - State & data fetching: axios, @tanstack/react-query
  - Visuals: Recharts

---

## 🧩 Where files & models live

- Trained models & scalers: `backend/app/ml_models/` (e.g. `lstm_model.h5`, `random_forest.pkl`, `svm_model.pkl`, `scaler.pkl`)
- Training data downloads and saved data: `backend/training_data/`
- Processed document results used by dashboard: `backend/outputs/` (JSON files per document)

---

## 🔍 ML models & metrics (what the repo already includes)

1) Document classifier (rule-based + ML):
   - `backend/train_document_ml.py` trains RandomForestClassifier & GradientBoostingClassifier on synthetic document features
   - Reports classification accuracy via `model.score` on a test split. Example training output shows a printed accuracy (e.g. 75% — depends on the dataset your script generates)

2) Time-series & regression (price prediction):
   - `backend/app/training/train_models.py` trains:
     - LSTM (Keras) for sequence predictions — tracked with MSE/MAE during training
     - RandomForestRegressor & SVR for traditional regression — reported R² score on test set
   - Ensemble predictor (app/services/ml/ensemble_predictor.py) weights model outputs and computes a confidence heuristic based on model agreement

3) Sentiment analysis:
   - FinBERT via Hugging Face (ProsusAI/finbert), fallback to keyword-based classifier
   - Hybrid combining FinBERT (70%) and keywords (30%) to get final sentiment + confidence

4) Dashboard metrics & reporting
   - The backend endpoints use files from `outputs/` to compute aggregates (e.g., `/api/dashboard/metrics` calculates `prediction_accuracy` as the fraction of records where `ai_prediction == 'HOLD'`)
   - `/api/predictions/accuracy` currently returns sample data: overall_accuracy = 89.0, last_30_days = 91.5, etc.

> Note: the project exposes both training-reported metrics (e.g., accuracy, R², MSE/MAE during training), and UI/endpoint sample metrics (often aggregated or illustrative). The 89% accuracy shown in the dashboard is a displayed aggregate/sample — to make this a verified ML accuracy metric you'd need labeled ground-truth eval data and explicit evaluation scripts.

---

## ▶️ How to run (local dev)

Backend (dev) — from the project root or `backend/` folder:

```powershell
# Create/activate your Python venv and install requirements
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt

# Start the API server
python backend/run.py
# or
python -m uvicorn app.main:app --reload --app-dir backend
```

Train models (examples):

```powershell
# Document classifier (RF & Gradient Boost)
python backend/train_document_ml.py

# Time-series / ensemble training
python -m app.training.train_models
```

Frontend (dev):

```powershell
# From project root or frontend/ folder
cd frontend
npm install
npm run dev
```

APIs used by frontend are available under `http://localhost:8000` by default (CORS is enabled in the FastAPI config).

---

## ✅ How accuracy is measured and best practices for evaluation

- Current repo measurements include quick training-time metrics (classification accuracy, R², MAE/MSE) and a simple aggregate shown on the dashboard.
- To properly measure real model performance (recommended):
  - Use labeled test sets for classification (precision, recall, f1-score, confusion matrix).
  - For time-series use walk-forward validation and report MAE/RMSE + R².
  - For hybrid/rule-based + ML systems, backtest combined decisions against historical returns (compute prediction success, Sharpe/return-on-signal if relevant).
  - Log predictions & ground-truth to `backend/outputs/` continuously and compute rolling performance windows (e.g. last 30 days) — this is what `/api/predictions/accuracy` should report once connected to ground truth.

  ---

  ## 📂 How data is extracted from files (parsing pipeline)

  SenseStocks includes a robust multi-format document parsing and extraction pipeline so your documents (PDFs, images, Excel/CSV, text, JSON and even web pages) can be converted into structured financial data.

  Where to find it:
  - Parsing and OCR: `backend/app/services/document_parser.py`
  - Financial field extraction (pattern + heuristics): `backend/app/services/data_extractor.py`
  - Multi-source aggregation/merging & prediction recalculation: `backend/app/services/data_aggregator.py`

  Supported file formats and processing approach:
  - PDF (PyPDF2 + pdf2image + pytesseract): Extracts text using PyPDF2; converts pages to images with pdf2image and runs OCR with pytesseract to capture embedded image text and charts.
  - Images (PNG/JPG/JPEG): PIL + pytesseract OCR with heuristics to detect charts / tables (searching words like revenue, profit, growth).
  - Excel (XLS/XLSX): pandas.read_excel to read sheet data and convert to text / records.
  - CSV: pandas.read_csv to ingest tabular data.
  - Plain text / JSON: Basic file reads and JSON parsing.
  - Web pages: requests + BeautifulSoup to scrape page title and main text blocks (script/style tags removed).

  Extraction & enrichment flow (pipeline):
  1. Upload / input file arrives (via the upload API).
  2. DocumentParser selects the appropriate parser by file extension (PDF/image/excel/csv/text/json/url).
  3. Text extraction:
    - PDF: PyPDF2 extracts textual content; pdf2image converts pages to images and pytesseract extracts any OCR text found in page images.
    - Images: PIL loads the image then pytesseract performs OCR.
    - Excel/CSV: pandas loads the data, converted to text and structured dictionaries.
    - Web: requests retrieves the page and BeautifulSoup extracts visible text.
  4. Financial field extraction: `FinancialDataExtractor` (in `data_extractor.py`) runs regex-based and heuristic extraction to pull out:
    - Company name, ticker / symbol
    - Revenue, profit, growth rates, expenses, assets, liabilities
    - Various line-items using robust patterns and fallback heuristics
  5. Sentiment analysis runs (FinBERT / keyword fallback).
  6. Aggregation: `DataAggregator` merges multiple sources for the same company, averages/chooses the best values, and recalculates recommendations and confidence scores.
  7. Output: Final JSON objects are saved into `backend/outputs/` for dashboard aggregation and further analysis.

  Key libraries & system dependencies:
  - python packages: PyPDF2, pdf2image, Pillow (PIL), pytesseract, pandas, requests, beautifulsoup4
  - External dependencies you must install on the OS:
    - Tesseract OCR (pytesseract wrapper) — typically `tesseract-ocr` (system package)
    - Poppler (pdf2image requires poppler binaries) — install `poppler-utils` or the platform package

  Tips & notes:
  - OCR is lossy — for best results use high-quality scans (300 DPI) and PDFs with selectable text when possible.
  - The extraction uses regex heuristics — replacing the synthetic dataset with labeled real-world documents and improving regexes / adding ML-backed parsers (layout/NER) will improve accuracy.
  - The pipeline can be extended with layout-aware models (e.g., LayoutLM) for better table detection and structured extraction.


---

## 📈 Recommendations / next improvements

- Add a reproducible evaluation script (e.g., `backend/evaluate.py`) that computes and saves test metrics (confusion matrix + classification report for classifiers; RMSE/MAE/R² for regressors).
- Use time-series cross-validation for LSTM and regressor validation.
- Replace synthetic training data for document classifier with a labeled dataset for real-world accuracy.
- Add CI job to run training/evaluation and store artifacts (evaluation-results.json) for dashboard integration.

---

## 📁 Quick file guide

- `backend/` — backend API, model training, and services
- `backend/app/services/` — sentiment, prediction, feature engineering, ensemble logic
- `backend/app/ml_models/` — saved models & scalers
- `backend/outputs/` — processed document outputs used by dashboard
- `frontend/` — React + Vite UI and dashboard components

---

If you'd like, I can:
- add a reproducible `backend/evaluate.py` script and an endpoint to serve live evaluation metrics,
- or add a `docs/` folder with training/evaluation notebooks and a sample labeled dataset template to make accuracy reporting repeatable.

---

Made with ❤️ — SenseStocks repository analysis & run instructions.
#   S e n s e S t o c k s  
 