"""
Weather Service for RAKSHA-GRID
Handles live rainfall data ingestion and alert generation
"""
import requests
from datetime import datetime
from models.database import SessionLocal
from models.domain import WeatherLog, Ward
from services.hydrology_engine import calculate_readiness_score, calculate_runoff, get_curve_number


def fetch_live_rainfall(lat: float, lon: float, api_key: str = "DEMO_KEY") -> float:
    """
    Fetch live rainfall data from OpenWeatherMap API.
    
    Args:
        lat (float): Latitude of the location
        lon (float): Longitude of the location
        api_key (str): OpenWeatherMap API key
        
    Returns:
        float: Rainfall in mm/hr if available, otherwise 0.0
    """
    try:
        # Construct the API URL
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}"
        
        # Make the API request with timeout
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # Raise an exception for bad status codes
        
        # Parse the JSON response
        data = response.json()
        
        # Check if rain data is available for the last hour
        if 'rain' in data and '1h' in data['rain']:
            return float(data['rain']['1h'])
        else:
            # If no rainfall data for the last hour, return 0.0
            return 0.0
            
    except requests.exceptions.Timeout:
        print("Timeout occurred while fetching weather data")
        return 0.0
    except requests.exceptions.RequestException as e:
        print(f"Request error while fetching weather data: {str(e)}")
        return 0.0
    except KeyError:
        print("Rainfall data not available in the response")
        return 0.0
    except ValueError:
        print("Invalid data received from weather API")
        return 0.0
    except Exception as e:
        print(f"Unexpected error while fetching weather data: {str(e)}")
        return 0.0


def determine_alert_status(readiness_score: float) -> str:
    """
    Determine the alert status based on the readiness score.
    
    Args:
        readiness_score (float): The calculated readiness score
        
    Returns:
        str: Alert status ("Green", "Yellow", or "Red")
    """
    if readiness_score > 75.0:
        return "Green"  # Low risk
    elif 40.0 <= readiness_score <= 75.0:
        return "Yellow"  # Moderate risk
    else:
        return "Red"  # High risk


def update_ward_weather(ward_id: int, lat: float, lon: float, api_key: str):
    """
    Update weather information for a specific ward.
    
    This function fetches live rainfall data, calculates runoff and readiness score,
    determines alert status, and logs the information in the database.
    
    Args:
        ward_id (int): ID of the ward to update
        lat (float): Latitude of the ward
        lon (float): Longitude of the ward
        api_key (str): OpenWeatherMap API key
    """
    # Open a database session
    db = SessionLocal()
    
    try:
        # Fetch the Ward object
        ward = db.query(Ward).filter(Ward.id == ward_id).first()
        
        if not ward:
            raise ValueError(f"Ward with ID {ward_id} not found")
        
        # Fetch live rainfall data
        rainfall_mm = fetch_live_rainfall(lat, lon, api_key)
        
        # Get the Curve Number based on the ward's zone
        curve_number = get_curve_number(ward.zone)
        
        # Calculate the predicted runoff using the SCS-CN method
        predicted_runoff_mm = calculate_runoff(rainfall_mm, curve_number)
        
        # Calculate the readiness score
        readiness_score = calculate_readiness_score(
            ward.drainage_capacity,
            predicted_runoff_mm,
            ward.maintenance_index
        )
        
        # Determine the alert status
        alert_status = determine_alert_status(readiness_score)
        
        # Create a new WeatherLog entry
        weather_log = WeatherLog(
            ward_id=ward_id,
            timestamp=datetime.utcnow(),
            rainfall_mm=rainfall_mm,
            alert_status=alert_status
        )
        
        # Add the weather log to the session and commit
        db.add(weather_log)
        db.commit()
        
        print(f"Weather data updated for ward {ward_id}: "
              f"Rainfall={rainfall_mm}mm, Runoff={predicted_runoff_mm:.2f}mm, "
              f"Score={readiness_score:.2f}, Status={alert_status}")
        
    except Exception as e:
        # Rollback the transaction in case of error
        db.rollback()
        print(f"Error updating weather for ward {ward_id}: {str(e)}")
        raise e
    finally:
        # Close the database session
        db.close()