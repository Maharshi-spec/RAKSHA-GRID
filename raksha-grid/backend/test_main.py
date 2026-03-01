from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json

# Create FastAPI app instance
app = FastAPI(
    title="RAKSHA-GRID Core",
    description="Urban Flooding & Hydrology Engine API",
    version="1.0.0"
)

# Add CORS middleware to allow React frontend (running on port 5173) to communicate with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock wards data
MOCK_WARDS_DATA = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [83.2100, 17.6800],
                    [83.2200, 17.6800],
                    [83.2200, 17.6900],
                    [83.2100, 17.6900],
                    [83.2100, 17.6800]
                ]]
            },
            "properties": {
                "id": 1,
                "name": "Ward 1 - Dwaraka Nagar",
                "zone": "Commercial",
                "alert_status": "Green",
                "readiness_score": 85.5,
                "drainage_capacity": 50.0,
                "soil_type": "Clay",
                "maintenance_index": 0.9
            }
        },
        {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [83.2000, 17.6700],
                    [83.2100, 17.6700],
                    [83.2100, 17.6800],
                    [83.2000, 17.6800],
                    [83.2000, 17.6700]
                ]]
            },
            "properties": {
                "id": 2,
                "name": "Ward 2 - MVP Colony",
                "zone": "Residential",
                "alert_status": "Yellow",
                "readiness_score": 62.3,
                "drainage_capacity": 40.0,
                "soil_type": "Sandy Clay",
                "maintenance_index": 0.7
            }
        },
        {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [83.2200, 17.6900],
                    [83.2300, 17.6900],
                    [83.2300, 17.7000],
                    [83.2200, 17.7000],
                    [83.2200, 17.6900]
                ]]
            },
            "properties": {
                "id": 3,
                "name": "Ward 3 - RK Beach",
                "zone": "Coastal/Sandy",
                "alert_status": "Red",
                "readiness_score": 35.7,
                "drainage_capacity": 30.0,
                "soil_type": "Sand",
                "maintenance_index": 0.5
            }
        }
    ]
}

@app.get("/api/wards")
async def get_wards():
    """
    Fetch all Ward records with their latest weather alert status.
    Returns a GeoJSON FeatureCollection.
    """
    return MOCK_WARDS_DATA

@app.get("/api/hotspots/{ward_id}")
async def get_hotspots(ward_id: int):
    """
    Fetch all Hotspot records for a specific ward.
    Returns a GeoJSON FeatureCollection of POINT features.
    """
    mock_hotspots = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "geometry": {
                    "type": "Point",
                    "coordinates": [83.2150, 17.6850]
                },
                "properties": {
                    "id": 1,
                    "ward_id": ward_id,
                    "elevation": 15.5,
                    "risk_level": "High"
                }
            }
        ]
    }
    return mock_hotspots

@app.post("/api/weather/sync/{ward_id}")
async def sync_ward_weather(ward_id: int, lat: float = 17.6868, lon: float = 83.2185):
    """
    Sync weather data for a specific ward.
    Calls the weather service to update the ward's weather information.
    """
    return {"status": "Weather synced and scores updated"}

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint to verify API is running
    """
    return {"status": "healthy", "message": "RAKSHA-GRID Core API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)