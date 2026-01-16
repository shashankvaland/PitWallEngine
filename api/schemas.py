from pydantic import BaseModel

class RaceData(BaseModel):
    Team: str
    Compound: str
    TyreLife: int
    TrackTemp: float = 30.0  # Default value if not provided
    AirTemp: float = 25.0
    
    # Example for the user (Documentation)
    class Config:
        json_schema_extra = {
            "example": {
                "Team": "Red Bull Racing",
                "Compound": "SOFT",
                "TyreLife": 5,
                "TrackTemp": 35.5,
                "AirTemp": 28.0
            }
        }

class PredictionOut(BaseModel):
    predicted_lap_time: float
    unit: str = "seconds"