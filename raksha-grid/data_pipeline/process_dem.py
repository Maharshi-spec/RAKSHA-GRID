import rasterio
import geopandas as gpd
import numpy as np
from shapely.geometry import Point
from backend.models.database import SessionLocal
from backend.models.domain import Hotspot
import os


def find_micro_hotspots(dem_path: str, drains_path: str, ward_id: int):
    """
    Process DEM and drainage data to find micro-hotspots where water accumulates.
    
    Args:
        dem_path (str): Path to the DEM raster file
        drains_path (str): Path to the drainage network GeoJSON file
        ward_id (int): ID of the ward to associate hotspots with
    """
    # Check if files exist
    if not os.path.exists(dem_path):
        raise FileNotFoundError(f"DEM file not found: {dem_path}")
    
    if not os.path.exists(drains_path):
        raise FileNotFoundError(f"Drainage file not found: {drains_path}")
    
    try:
        # Load the drainage GeoJSON and create 50-meter buffer
        print("Loading drainage network...")
        drains_gdf = gpd.read_file(drains_path)
        
        # Ensure the CRS is set to WGS84 (EPSG:4326) for consistency
        if drains_gdf.crs != 'EPSG:4326':
            drains_gdf = drains_gdf.to_crs('EPSG:4326')
        
        # Create 50-meter buffer around drainage lines
        # Note: Buffer distance is in degrees, so convert 50 meters to degrees
        # Approximate conversion: 1 degree ≈ 111320 meters
        buffer_distance_degrees = 50 / 111320.0
        drains_buffer = drains_gdf.buffer(buffer_distance_degrees)
        
        # Combine all buffered areas into a single geometry
        drainage_safe_zone = drains_buffer.unary_union
        
        print("Loading DEM...")
        # Load the DEM raster
        with rasterio.open(dem_path) as dem_src:
            dem_data = dem_src.read(1)  # Read the first band
            transform = dem_src.transform
            nodata_value = dem_src.nodata
            
            # Handle nodata values by setting them to a high value (they won't be sinks)
            if nodata_value is not None:
                dem_data = np.where(dem_data == nodata_value, np.nan, dem_data)
            
            # Calculate the 3x3 window mean around each pixel
            print("Calculating sinks from DEM...")
            rows, cols = dem_data.shape
            sink_mask = np.zeros_like(dem_data, dtype=bool)
            
            # Iterate through the DEM to find sinks
            for i in range(1, rows-1):
                for j in range(1, cols-1):
                    if np.isnan(dem_data[i, j]):
                        continue
                        
                    # Extract 3x3 neighborhood
                    neighborhood = dem_data[i-1:i+2, j-1:j+2]
                    
                    # Calculate mean excluding NaN values
                    valid_values = neighborhood[~np.isnan(neighborhood)]
                    if len(valid_values) > 0:
                        mean_elevation = np.mean(valid_values)
                        
                        # If the center pixel is significantly lower than the mean, it's a potential sink
                        if dem_data[i, j] < mean_elevation - 0.5:  # Threshold of 0.5m difference
                            sink_mask[i, j] = True
            
            # Get coordinates of sink pixels
            sink_rows, sink_cols = np.where(sink_mask)
            
            # Convert pixel coordinates to geographic coordinates
            hotspot_points = []
            for row, col in zip(sink_rows, sink_cols):
                x, y = transform * (col, row)  # Transform pixel to geographic coordinates
                point = Point(x, y)
                hotspot_points.append(point)
        
        print(f"Found {len(hotspot_points)} potential sink points")
        
        # Connect to the database
        db = SessionLocal()
        try:
            # Filter sink points to only include those NOT within the drainage buffer
            # These are the true micro-hotspots where water has nowhere to drain
            confirmed_hotspots = []
            for point in hotspot_points:
                # Check if the point intersects with the drainage safe zone
                if not drainage_safe_zone.intersects(point):
                    confirmed_hotspots.append(point)
            
            print(f"Confirmed {len(confirmed_hotspots)} micro-hotspots outside drainage buffer")
            
            # Create Hotspot objects and add to the database
            for point in confirmed_hotspots:
                # Get elevation at this point from the DEM
                with rasterio.open(dem_path) as dem_src:
                    x, y = point.x, point.y
                    row, col = dem_src.index(x, y)  # Convert coordinates to row/col
                    
                    # Make sure the coordinates are within the raster bounds
                    if 0 <= row < dem_data.shape[0] and 0 <= col < dem_data.shape[1]:
                        elevation = float(dem_data[row, col])
                    else:
                        elevation = 0.0  # Default elevation if out of bounds
                
                # Create a new Hotspot record
                hotspot = Hotspot(
                    ward_id=ward_id,
                    elevation=elevation,
                    risk_level="High",  # As these are confirmed hotspots outside drainage buffer
                    geom=f"POINT({point.x} {point.y})"  # Well-known text format
                )
                
                db.add(hotspot)
            
            # Commit the changes to the database
            db.commit()
            print(f"Successfully saved {len(confirmed_hotspots)} hotspots to the database")
            
        except Exception as e:
            db.rollback()
            print(f"Error occurred while saving to database: {str(e)}")
            raise e
        finally:
            db.close()
            
    except Exception as e:
        print(f"An error occurred in find_micro_hotspots: {str(e)}")
        raise e


if __name__ == "__main__":
    # Example usage
    dem_path = "./raw_data/vizag_dem.tif"
    drains_path = "./raw_data/vizag_drains.geojson"
    ward_id = 1  # Default ward ID
    
    try:
        find_micro_hotspots(dem_path, drains_path, ward_id)
        print("Micro-hotspot detection completed successfully!")
    except FileNotFoundError as e:
        print(f"File error: {e}")
    except Exception as e:
        print(f"Processing error: {e}")
