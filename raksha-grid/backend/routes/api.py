from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models.database import SessionLocal
from models.domain import Ward, Hotspot, WeatherLog
from geoalchemy2.shape import to_shape
from shapely.geometry import mapping
from services.weather_service import update_ward_weather
from services.hydrology_engine import calculate_runoff, calculate_readiness_score, get_curve_number
from datetime import datetime

api_router = APIRouter()


def get_db():
    """
    Dependency to get a database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@api_router.get("/api/wards")
def get_wards(db: Session = Depends(get_db)):
    """
    Fetch all Ward records with their latest weather alert status.
    Returns a GeoJSON FeatureCollection.
    """
    # Query all wards
    wards = db.query(Ward).all()
    
    features = []
    for ward in wards:
        # Get the most recent weather log for this ward
        latest_weather_log = db.query(WeatherLog).filter(
            WeatherLog.ward_id == ward.id
        ).order_by(WeatherLog.timestamp.desc()).first()
        
        # Calculate readiness score if we have a weather log
        readiness_score = None
        if latest_weather_log:
            # Get curve number based on the ward's zone
            curve_number = get_curve_number(ward.zone)
            # Calculate runoff based on the rainfall from the latest log
            predicted_runoff = calculate_runoff(latest_weather_log.rainfall_mm, curve_number)
            # Calculate the readiness score
            readiness_score = calculate_readiness_score(
                ward.drainage_capacity,
                predicted_runoff,
                ward.maintenance_index
            )
        
        # Prepare properties
        properties = {
            "id": ward.id,
            "name": ward.name,
            "zone": ward.zone,
            "alert_status": latest_weather_log.alert_status if latest_weather_log else "Unknown",
            "readiness_score": readiness_score,
            "drainage_capacity": ward.drainage_capacity,
            "soil_type": ward.soil_type,
            "maintenance_index": ward.maintenance_index
        }
        
        # Convert geometry from PostGIS to GeoJSON format
        if ward.geom:
            geom_shape = to_shape(ward.geom)
            geometry = mapping(geom_shape)
        else:
            geometry = None
        
        # Create feature
        feature = {
            "type": "Feature",
            "geometry": geometry,
            "properties": properties
        }
        features.append(feature)
    
    # Return as GeoJSON FeatureCollection
    return {
        "type": "FeatureCollection",
        "features": features
    }


@api_router.get("/api/hotspots/{ward_id}")
def get_hotspots(ward_id: int, db: Session = Depends(get_db)):
    """
    Fetch all Hotspot records for a specific ward.
    Returns a GeoJSON FeatureCollection of POINT features.
    """
    # Query hotspots for the specified ward
    hotspots = db.query(Hotspot).filter(Hotspot.ward_id == ward_id).all()
    
    features = []
    for hotspot in hotspots:
        # Prepare properties
        properties = {
            "id": hotspot.id,
            "ward_id": hotspot.ward_id,
            "elevation": hotspot.elevation,
            "risk_level": hotspot.risk_level
        }
        
        # Convert geometry from PostGIS to GeoJSON format
        if hotspot.geom:
            geom_shape = to_shape(hotspot.geom)
            geometry = mapping(geom_shape)
        else:
            geometry = None
        
        # Create feature
        feature = {
            "type": "Feature",
            "geometry": geometry,
            "properties": properties
        }
        features.append(feature)
    
    # Return as GeoJSON FeatureCollection
    return {
        "type": "FeatureCollection",
        "features": features
    }


@api_router.post("/api/weather/sync/{ward_id}")
def sync_ward_weather(ward_id: int, lat: float, lon: float, db: Session = Depends(get_db)):
    """
    Sync weather data for a specific ward.
    Calls the weather service to update the ward's weather information.
    """
    try:
        # Call the weather service to update ward weather
        update_ward_weather(ward_id, lat, lon, "YOUR_API_KEY")
        
        return {"status": "Weather synced and scores updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))