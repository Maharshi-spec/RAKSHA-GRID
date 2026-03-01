import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Sidebar from './components/Sidebar';
import MapWrapper from './components/MapWrapper';

function App() {
  const [wardsData, setWardsData] = useState(null);
  const [selectedWard, setSelectedWard] = useState(null);
  const [isSyncing, setIsSyncing] = useState(false);
  const [hotspotsData, setHotspotsData] = useState(null);

  // Fetch wards data from backend
  const fetchWards = async () => {
    try {
      const response = await axios.get('http://localhost:8000/api/wards');
      setWardsData(response.data);
      
      // Fetch hotspots data for ward 1 (mocking for now)
      const hotspotsResponse = await axios.get('http://localhost:8000/api/hotspots/1');
      setHotspotsData(hotspotsResponse.data);
    } catch (error) {
      console.error('Error fetching data from backend:', error);
      // Set empty arrays to prevent app crashes
      setWardsData([]);
      setHotspotsData([]);
    }
  };

  // Handle weather sync
  const handleSyncWeather = async () => {
    setIsSyncing(true);
    try {
      // Using ward 1 as default test
      await axios.post('http://localhost:8000/api/weather/sync/1?lat=17.6868&lon=83.2185');
      // Re-fetch wards data after sync
      await fetchWards();
    } catch (error) {
      console.error('Error syncing weather:', error);
      // Don't crash the app, just show error in UI
    } finally {
      setIsSyncing(false);
    }
  };

  // Fetch wards data on component mount
  useEffect(() => {
    fetchWards();
  }, []);

  return (
    <div className="flex h-screen w-screen overflow-hidden">
      <div className="w-96 h-full z-10">
        <Sidebar 
          selectedWard={selectedWard}
          handleSyncWeather={handleSyncWeather}
          isSyncing={isSyncing}
          wardsData={wardsData}
        />
      </div>
      <div className="flex-1 relative h-full w-full">
        <MapWrapper 
          wardsData={wardsData}
          hotspotsData={hotspotsData}
          setSelectedWard={setSelectedWard}
        />
      </div>
    </div>
  );
}

export default App;