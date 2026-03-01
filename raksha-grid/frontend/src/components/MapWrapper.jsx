import 'maplibre-gl/dist/maplibre-gl.css';
import React, { useRef, useEffect } from 'react';
import maplibregl from 'maplibre-gl';

const MapWrapper = ({ wardsData, hotspotsData, setSelectedWard }) => {
  const mapContainer = useRef(null);
  const map = useRef(null);
  const popup = useRef(null);

  // Initialize map
 // Initialize map
  useEffect(() => {
    if (map.current) return; // initialize map only once
    
    map.current = new maplibregl.Map({
      container: mapContainer.current,
      style: 'https://basemaps.cartocdn.com/gl/positron-gl-style/style.json',
      center: [83.2185, 17.6868], // Vizag coordinates
      zoom: 11,
      attributionControl: false
    });

    // Add navigation controls
    map.current.addControl(new maplibregl.NavigationControl(), 'top-right');

    // THE MISSING FIX: Force the map to calculate its true dimensions
    setTimeout(() => {
        if (map.current) map.current.resize();
    }, 500);

    // Clean up on unmount
    return () => {
      if (map.current) {
        map.current.remove();
      }
    };
  }, []);

  // Handle style load event for data rendering
  useEffect(() => {
    if (!map.current) return;
    
    const handleStyleLoad = () => {
      // Guarantee map wakes up from 0-pixel bug
      map.current.resize();
      // Initial data layer rendering can go here if needed
    };
    
    map.current.on('style.load', handleStyleLoad);
    
    // Clean up listener
    return () => {
      if (map.current) {
        map.current.off('style.load', handleStyleLoad);
      }
    };
  }, []);

  // Add wards data to map
  useEffect(() => {
    if (!map.current || !wardsData) return;

    const mapInstance = map.current;
    
    // Strict guard clause - wait for style to be loaded
    if (!mapInstance || !mapInstance.isStyleLoaded()) return;

    try {
      // Check if source exists and update data, otherwise create new source/layer
      if (mapInstance.getSource('wards')) {
        // Update existing source data
        mapInstance.getSource('wards').setData(wardsData);
      } else {
        // Add wards data as GeoJSON source
        mapInstance.addSource('wards', {
          type: 'geojson',
          data: wardsData
        });

        // Add fill layer for wards
        mapInstance.addLayer({
          id: 'wards-fill',
          type: 'fill',
          source: 'wards',
          paint: {
            'fill-color': [
              'match',
              ['get', 'alert_status'],
              'Green', '#10b981',
              'Yellow', '#f59e0b',
              'Red', '#ef4444',
              '#6b7280' // default color
            ],
            'fill-opacity': 0.6
          }
        });

        // Add border layer for wards
        mapInstance.addLayer({
          id: 'wards-border',
          type: 'line',
          source: 'wards',
          paint: {
            'line-color': '#ffffff',
            'line-width': 2,
            'line-opacity': 0.8
          }
        });

        // Add click event listener
        mapInstance.on('click', 'wards-fill', (e) => {
          const feature = e.features[0];
          if (feature) {
            setSelectedWard(feature);
            
            // Fly to the clicked ward
            mapInstance.flyTo({
              center: [
                feature.geometry.coordinates[0][0][0],
                feature.geometry.coordinates[0][0][1]
              ],
              zoom: 13
            });
          }
        });

        // Change cursor on hover
        mapInstance.on('mouseenter', 'wards-fill', () => {
          mapInstance.getCanvas().style.cursor = 'pointer';
        });

        mapInstance.on('mouseleave', 'wards-fill', () => {
          mapInstance.getCanvas().style.cursor = '';
        });
      }

    } catch (error) {
      console.error('Error adding wards data to map:', error);
      // Don't crash the app, just log the error
    }

  }, [wardsData, setSelectedWard]);

  // Add hotspots data to map
  useEffect(() => {
    if (!map.current || !hotspotsData) return;

    const mapInstance = map.current;
    
    // Strict guard clause - wait for style to be loaded
    if (!mapInstance || !mapInstance.isStyleLoaded()) return;

    try {
      // Check if source exists and update data, otherwise create new source/layer
      if (mapInstance.getSource('hotspots')) {
        // Update existing source data
        mapInstance.getSource('hotspots').setData(hotspotsData);
      } else {
        // Add hotspots data as GeoJSON source
        mapInstance.addSource('hotspots', {
          type: 'geojson',
          data: hotspotsData
        });

        // Add circle layer for hotspots
        mapInstance.addLayer({
          id: 'hotspots-layer',
          type: 'circle',
          source: 'hotspots',
          paint: {
            'circle-radius': 6,
            'circle-color': '#ef4444',
            'circle-opacity': 0.8,
            'circle-stroke-width': 2,
            'circle-stroke-color': '#ffffff'
          }
        });

        // Initialize popup if not already created
        if (!popup.current) {
          popup.current = new maplibregl.Popup({
            closeButton: true,
            closeOnClick: false
          });
        }

        // Add click event listener for hotspots
        mapInstance.on('click', 'hotspots-layer', (e) => {
          const feature = e.features[0];
          if (feature) {
            const coordinates = feature.geometry.coordinates.slice();
            const { elevation, risk_level } = feature.properties;
            
            // Ensure that if the map is zoomed out such that multiple
            // copies of the feature are visible, the popup appears
            // over the copy being pointed to.
            while (Math.abs(e.lngLat.lng - coordinates[0]) > 180) {
              coordinates[0] += e.lngLat.lng > coordinates[0] ? 360 : -360;
            }
            
            // Populate the popup and set its coordinates
            popup.current
              .setLngLat(coordinates)
              .setHTML(
                `<div class="p-2 bg-white rounded shadow">
                  <h3 class="font-bold text-gray-800 mb-1">Micro-Hotspot</h3>
                  <div class="text-sm text-gray-600">
                    <div class="mb-1"><span class="font-medium">Elevation:</span> ${elevation ?? 'N/A'}m</div>
                    <div><span class="font-medium">Risk Level:</span> <span class="px-2 py-1 bg-red-100 text-red-800 rounded text-xs">${risk_level ?? 'Unknown'}</span></div>
                  </div>
                </div>`
              )
              .addTo(mapInstance);
          }
        });

        // Change cursor on hover
        mapInstance.on('mouseenter', 'hotspots-layer', () => {
          mapInstance.getCanvas().style.cursor = 'pointer';
        });

        mapInstance.on('mouseleave', 'hotspots-layer', () => {
          mapInstance.getCanvas().style.cursor = '';
        });
      }

    } catch (error) {
      console.error('Error adding hotspots data to map:', error);
      // Don't crash the app, just log the error
    }

  }, [hotspotsData]);

return (
    <div className="absolute inset-0 p-4">
      {/* Map Container */}
      <div className="relative w-full h-full rounded-xl overflow-hidden shadow-2xl border border-white/20 bg-gray-900">
        <div 
  ref={mapContainer} 
  className="absolute inset-0 w-full h-full"
  style={{ width: '100%', height: '100%', position: 'absolute' }} 
        />
      </div>
      
      {/* Floating Info Panel */}
      <div className="absolute top-8 right-8 bg-white/10 backdrop-blur-md border border-white/20 rounded-xl p-4 w-64 shadow-xl pointer-events-none z-10">
        <h3 className="text-white font-semibold mb-2">Flood Risk Indicators</h3>
        <div className="space-y-2 text-sm">
          <div className="flex items-center justify-between">
            <span className="text-white/80">High Risk</span>
            <span className="w-3 h-3 bg-red-500 rounded-full shadow-[0_0_8px_rgba(239,68,68,0.8)]"></span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-white/80">Medium Risk</span>
            <span className="w-3 h-3 bg-yellow-500 rounded-full shadow-[0_0_8px_rgba(245,158,11,0.8)]"></span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-white/80">Low Risk</span>
            <span className="w-3 h-3 bg-green-500 rounded-full shadow-[0_0_8px_rgba(16,185,129,0.8)]"></span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MapWrapper;