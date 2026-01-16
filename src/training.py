import duckdb
import pandas as pd
import mlflow
import mlflow.sklearn
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import pickle
import json

def load_data():
    """
    Reads the data from our local DuckDB database.
    """
    con = duckdb.connect('data/processed/f1_data.duckdb')
    # We filter out laps with NaN values (e.g., first lap often has no tire age)
    df = con.execute("SELECT * FROM laps WHERE LapTimeSeconds IS NOT NULL AND TyreLife IS NOT NULL").df()
    con.close()
    return df

# Add this import at the top if missing
import json 

def train_model():
    # ... (Keep the beginning the same) ...
    mlflow.set_experiment("F1_Lap_Time_Prediction")

    with mlflow.start_run():
        print("Loading data...")
        df = load_data()
        
        # Feature Engineering
        features_df = pd.get_dummies(df, columns=['Compound', 'Team'], drop_first=True)
        
        drop_cols = ['Driver', 'LapTime', 'LapTimeSeconds', 'RaceName', 'Year', 'FreshTyre']
        X = features_df.drop(columns=[c for c in drop_cols if c in features_df.columns])
        y = features_df['LapTimeSeconds']

        print(f"Training on {X.shape[0]} laps...")
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Model Training
        params = {"n_estimators": 100, "learning_rate": 0.1, "max_depth": 5, "random_state": 42}
        model = GradientBoostingRegressor(**params)
        model.fit(X_train, y_train)

        # Metrics
        predictions = model.predict(X_test)
        mae = mean_absolute_error(y_test, predictions)
        print(f"Model Performance: MAE={mae:.3f}s")

        # Logging
        mlflow.log_params(params)
        mlflow.log_metric("mae", mae)
        mlflow.sklearn.log_model(model, "model")

        # --- THE FIX STARTS HERE ---
        # We save the exact list of columns the model expects directly to the API folder
        print("Saving model columns to api/model_columns.json...")
        cols_to_save = list(X_train.columns)
        with open('api/model_columns.json', 'w') as f:
            json.dump(cols_to_save, f)
        # --- THE FIX ENDS HERE ---
        
        print("Run Complete!")

if __name__ == "__main__":
    train_model()