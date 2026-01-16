<!-- Have to ask questions to Gemini:
-- How large is the 2023 data which we retrived at first?
-- Explain a simplest workflow for this project?
-- Is this project a simple one or not?
-- if we have to predict the race how would be possible to make it from only 1 year of Dataset -->
# 🏎️ PitWall Engine: F1 Race Strategy Toolkit

**PitWall Engine** is a modular MLOps toolkit designed to predict Formula 1 race pace and tire degradation strategies. It automates the end-to-end lifecycle of machine learning—from ingesting live telemetry data to serving real-time predictions via an API.

##  Architecture

The system is built on a "Headless" architecture, prioritizing performance and automation:

* **Ingestion Engine:** Automated pipeline that fetches telemetry from the FastF1 API and creates a local analytical Data Warehouse (OLAP) using **DuckDB**.
* **Experimentation Lab:** A training module that uses **MLflow** to track experiments, log hyperparameters, and manage model versions.
* **Inference API:** A high-performance **FastAPI** server that exposes the model for real-time strategy queries.

##  Tech Stack

* **Language:** Python 3.10+
* **Data Source:** FastF1 (Official Timing Data)
* **Database:** DuckDB (Local SQL OLAP)
* **ML Core:** Scikit-Learn (Gradient Boosting), Pandas
* **MLOps:** MLflow (Experiment Tracking & Model Registry)
* **Serving:** FastAPI, Uvicorn, Pydantic

##  How to Run

### 1. Setup
```bash
pip install -r requirements.txt

## 2. Ingest Data
Downloads 2023 season data and builds the DuckDB warehouse.

Bash

python src/ingestion.py
3. Train Model
Trains the Gradient Boosting Regressor and logs metrics to MLflow.

Bash

python src/training.py
4. Start the Engine (API)
Launches the prediction server on localhost:8000.

Bash

uvicorn api.main:app --reload
📊 Example Usage
Request (Python):

Python

payload = {
    "Team": "Red Bull Racing", 
    "Compound": "SOFT", 
    "TyreLife": 15,
    "TrackTemp": 35.0}
# Returns: {"predicted_lap_time": 95.23, "unit": "seconds"}