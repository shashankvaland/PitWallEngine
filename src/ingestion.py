import fastf1
import pandas as pd
import duckdb
import os

# 1. Setup Cache (So we don't spam F1's servers)
# Create a folder named 'cache' in your project directory first
if not os.path.exists('cache'):
    os.makedirs('cache')

fastf1.Cache.enable_cache('cache') 

def process_race(year, race_name):
    """
    Fetches data for a specific race, filters for valid laps, 
    and returns a clean DataFrame.
    """
    print(f"Loading {year} {race_name}...")
    
    # Load the session (Race, not Practice/Quali for now)
    session = fastf1.get_session(year, race_name, 'R')
    session.load()  # This downloads the data

    # Get all laps
    laps = session.laps
    
    # Get weather data (we need to merge this with laps)
    weather = session.weather_data
    
    # --- DATA CLEANING & MERGING ---
    
    # 1. Pick only the columns we need
    # We want accurate laps (no pit in/out laps, no yellow flags)
    clean_laps = laps.pick_accurate().pick_track_status('1').reset_index(drop=True)
    
    # 2. Select specific columns
    cols_to_keep = [
        'Driver', 'Team', 'LapNumber', 'LapTime', 
        'TyreLife', 'Compound', 'FreshTyre'
    ]
    df = clean_laps[cols_to_keep].copy()
    
    # 3. Convert LapTime to seconds (Float) for the model
    # FastF1 gives Timedelta, models need numbers.
    df['LapTimeSeconds'] = df['LapTime'].dt.total_seconds()
    
    # 4. Add Race Identifiers
    df['RaceName'] = race_name
    df['Year'] = year

    # Note: Merging detailed weather is complex because it's time-series data. 
    # For this MVP, we will skip joining weather per-lap to keep it simple, 
    # but this is where you'd add it in V2.
    
    print(f"Processed {len(df)} laps for {race_name}")
    return df

def ingest_season(year):
    """
    Loops through races, collects data, and saves to DuckDB.
    """
    # Let's just do the first 5 races of 2023 for testing
    # You can add more later
    races = ['Bahrain', 'Saudi Arabia', 'Australia', 'Azerbaijan', 'Miami']
    
    all_data = []
    
    for race in races:
        try:
            race_df = process_race(year, race)
            all_data.append(race_df)
        except Exception as e:
            print(f"Error processing {race}: {e}")
            
    # Combine all races into one big DataFrame
    final_df = pd.concat(all_data)
    
    # --- STORAGE (The "Database" part) ---
    # Connect to DuckDB (creates a file named 'f1_data.duckdb')
    con = duckdb.connect('data/processed/f1_data.duckdb')
    
    # Write DataFrame to Table
    # 'CREATE OR REPLACE' allows us to re-run this script without errors
    con.execute("CREATE OR REPLACE TABLE laps AS SELECT * FROM final_df")
    
    print("------------------------------------------------")
    print(f"Successfully ingested {len(final_df)} laps into DuckDB!")
    print("Preview:")
    print(con.execute("SELECT Driver, LapTimeSeconds, Compound FROM laps LIMIT 5").df())
    
    con.close()

if __name__ == "__main__":
    ingest_season(2023)