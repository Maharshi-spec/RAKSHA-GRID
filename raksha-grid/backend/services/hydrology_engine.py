"""
Hydrology Engine for RAKSHA-GRID
Implements SCS-CN runoff calculations and Readiness Score computation
"""

def calculate_runoff(rainfall_mm: float, curve_number: float) -> float:
    """
    Calculate surface runoff using the SCS-CN (Soil Conservation Service Curve Number) method.
    
    The SCS-CN method estimates direct runoff or infiltration from rainfall excess.
    It uses a curve number that represents the potential maximum retention of the watershed.
    
    Formula:
    S = (25400 / CN) - 254 (potential maximum retention, in mm)
    If P <= 0.2*S: Q = 0
    If P > 0.2*S: Q = (P - 0.2*S)^2 / (P + 0.8*S)
    Where:
    - P = rainfall amount (mm)
    - S = potential maximum retention after runoff begins (mm)
    - Q = direct runoff (mm)
    
    Args:
        rainfall_mm (float): Rainfall amount in millimeters
        curve_number (float): Curve Number representing watershed characteristics (typically 30-100)
        
    Returns:
        float: Calculated runoff in millimeters
    """
    # Calculate potential maximum retention
    s = (25400 / curve_number) - 254
    
    # Check if rainfall is sufficient to initiate runoff
    if rainfall_mm <= 0.2 * s:
        return 0.0
    
    # Calculate runoff using SCS-CN formula
    numerator = (rainfall_mm - 0.2 * s) ** 2
    denominator = rainfall_mm + 0.8 * s
    
    runoff = numerator / denominator
    return max(0.0, runoff)  # Ensure non-negative result


def calculate_readiness_score(drainage_capacity_mm: float, predicted_runoff_mm: float, maintenance_index: float) -> float:
    """
    Calculate the Readiness Score representing the system's preparedness for flood events.
    
    The Readiness Score is a proprietary metric that combines drainage capacity,
    predicted runoff, and maintenance status to assess flood resilience.
    
    Formula:
    Score = ((drainage_capacity * maintenance_index) / (predicted_runoff + 0.001)) * 100
    - The 0.001 term prevents division by zero
    - Score is clamped between 0.0 (Critical/Failure) and 100.0 (Fully Safe)
    
    Args:
        drainage_capacity_mm (float): Maximum drainage capacity in mm/hr
        predicted_runoff_mm (float): Predicted runoff volume in mm
        maintenance_index (float): Maintenance quality index (0.0 to 1.0)
        
    Returns:
        float: Readiness Score between 0.0 and 100.0
    """
    # Calculate the raw readiness score
    raw_score = ((drainage_capacity_mm * maintenance_index) / (predicted_runoff_mm + 0.001)) * 100
    
    # Clamp the score between 0.0 and 100.0
    readiness_score = max(0.0, min(100.0, raw_score))
    
    return readiness_score


# Curve Number lookup dictionary for Vizag's general zones
CURVE_NUMBERS = {
    'Commercial': 98,       # High concrete areas like Dwaraka Nagar
    'Residential': 85,      # Mixed residential areas like MVP Colony
    'Coastal/Sandy': 77,    # Sandy areas with high drainage like RK Beach
    'Hilly/Vegetation': 70  # Vegetated hilly areas like Kailasagiri
}


def get_curve_number(zone_type: str) -> float:
    """
    Get the Curve Number for a given zone type.
    
    Args:
        zone_type (str): Type of zone ('Commercial', 'Residential', 'Coastal/Sandy', 'Hilly/Vegetation')
        
    Returns:
        float: Corresponding Curve Number, defaults to 85 if zone type not found
    """
    return CURVE_NUMBERS.get(zone_type, 85.0)  # Default to Residential CN if not found