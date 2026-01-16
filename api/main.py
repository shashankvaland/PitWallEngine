from fastapi import FastAPI, HTTPException
import mlflow.sklearn
import pandas as pd
import json
import os
from api.schemas import RaceData, PredictionOut

app = FastAPI(title="PitWall Engine API", version="1.0")

# --- LOAD MODEL & COLUMNS ---
model = None
model_columns = []

def load_artifacts():
    global model, model_columns
    
    # 1. Load Column List (The Fix)
    try:
        with open('api/model_columns.json', 'r') as f:
            model_columns = json.load(f)
        print(f"Loaded {len(model_columns)} columns configuration.")
    except Exception as e:
        print(f"Error loading columns: {e}")

    # 2. Load Model (Same as before)
    try:
        experiment = mlflow.get_experiment_by_name("F1_Lap_Time_Prediction")
        df_runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
        last_run_id = df_runs.iloc[0].run_id
        logged_model = f"runs:/{last_run_id}/model"
        model = mlflow.sklearn.load_model(logged_model)
        print(f"Model loaded from run {last_run_id}")
    except Exception as e:
        print(f"Error loading model: {e}")

# Load everything on startup
load_artifacts()

@app.post("/predict", response_model=PredictionOut)
def predict_lap_time(data: RaceData):
    if not model:
        raise HTTPException(status_code=500, detail="Model not loaded.")
    
    # 1. Convert to DataFrame
    input_df = pd.DataFrame([data.dict()])
    
    # 2. One-Hot Encode
    input_df = pd.get_dummies(input_df)
    
    # 3. ALIGN COLUMNS (The Magic Fix)
    # This ensures input_df has exactly the same columns as the training data.
    # Any missing column (like Team_Ferrari) is added with value 0.
    input_df = input_df.reindex(columns=model_columns, fill_value=0)
    
    # 4. Predict
    prediction = model.predict(input_df)
    return {"predicted_lap_time": prediction[0]}











# from fastapi import FastAPI, HTTPException
# import mlflow.sklearn
# import pandas as pd
# from api.schemas import RaceData, PredictionOut
# import mlflow

# app = FastAPI(title="PitWall Engine API", version="1.0")

# # --- GLOBAL MODEL LOADER ---
# # In a real system, you would load this once at startup
# model = None

# def load_latest_model():
#     """
#     Connects to MLflow and loads the latest trained model automatically.
#     """
#     try:
#         # 1. Get the experiment
#         experiment = mlflow.get_experiment_by_name("F1_Lap_Time_Prediction")
#         if experiment is None:
#             raise Exception("Experiment not found. Run training.py first!")
        
#         # 2. Search for the latest run
#         df_runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
#         if df_runs.empty:
#             raise Exception("No runs found.")
            
#         # 3. Get the most recent run ID
#         last_run_id = df_runs.iloc[0].run_id
        
#         # 4. Load the model from that run
#         print(f"Loading model from run: {last_run_id}...")
#         logged_model = f"runs:/{last_run_id}/model"
#         loaded_model = mlflow.sklearn.load_model(logged_model)
#         return loaded_model
        
#     except Exception as e:
#         print(f"Error loading model: {e}")
#         return None

# # Load model on startup
# model = load_latest_model()

# @app.get("/")
# def home():
#     return {"message": "PitWall Engine is Online. Go to /docs to test."}

# @app.post("/predict", response_model=PredictionOut)
# def predict_lap_time(data: RaceData):
#     if not model:
#         raise HTTPException(status_code=500, detail="Model not loaded.")
    
#     # 1. Convert input to DataFrame
#     input_df = pd.DataFrame([data.dict()])
    
#     # 2. One-Hot Encode (Create the dummy variables)
#     input_df = pd.get_dummies(input_df)
    
#     # 3. Align with Model Columns (The Magic Fix)
#     # We need to get the columns from the latest run or a saved file.
#     # For this MVP, let's just initialize missing columns to 0.
    
#     # Ideally, load this list from the "model_columns.json" we just saved.
#     # But for now, let's catch the error or try to align dynamically if you prefer.
    
#     # Let's try the prediction directly. If columns are missing, we add them as 0.
#     # Note: This is complex to code blindly. 
#     # For now, try running the API. If it errors, we will add the column-aligner.
    
#     prediction = model.predict(input_df) # This might fail if columns mismatch
#     return {"predicted_lap_time": prediction[0]}