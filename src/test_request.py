import requests
import json

# 1. Define the 'Race Situation' we want to test
payload = {
    "Team": "Red Bull Racing",
    "Compound": "SOFT",
    "TyreLife": 10,       # 10 laps old tires
    "TrackTemp": 40.0,    # Hot track
    "AirTemp": 30.0
}

# 2. Send the Request to your API
url = "http://127.0.0.1:8000/predict"
print(f"Sending data to PitWall Engine: {payload}...")

try:
    response = requests.post(url, json=payload)
    
    # 3. Print the Result
    if response.status_code == 200:
        print("\n✅ SUCCESS!")
        print(f"Predicted Lap Time: {response.json()['predicted_lap_time']:.3f} seconds")
    else:
        print("\n❌ ERROR!")
        print(response.text)

except Exception as e:
    print(f"\nConnection failed. Is the server running? Error: {e}")