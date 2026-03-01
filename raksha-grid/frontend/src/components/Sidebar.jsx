import React from 'react';
import { CloudRain, RefreshCw, MapPin, Droplets, Shield, Loader2 } from 'lucide-react';

const Sidebar = ({ selectedWard, handleSyncWeather, isSyncing, wardsData }) => {
  // Get readiness score from selected ward with safety checks
  const readinessScore = selectedWard?.properties?.readiness_score ?? 0;
  const rainfall = selectedWard?.properties?.latest_rainfall ?? 0;
  const drainageCapacity = selectedWard?.properties?.drainage_capacity ?? 0;
  const alertStatus = selectedWard?.properties?.alert_status ?? 'Unknown';
  const wardName = selectedWard?.properties?.name ?? 'Unknown Ward';

  // Determine alert status color
  const getAlertColor = (status) => {
    switch (status) {
      case 'Green': return 'bg-green-500/30 text-green-300';
      case 'Yellow': return 'bg-yellow-500/30 text-yellow-300';
      case 'Red': return 'bg-red-500/30 text-red-300';
      default: return 'bg-gray-500/30 text-gray-300';
    }
  };

  return (
    <div className="w-full h-full bg-white/10 backdrop-blur-md border-r border-white/20 flex flex-col shadow-2xl">
      {/* Header Section */}
      <div className="p-6 border-b border-white/20">
        <div className="flex items-center space-x-3 mb-2">
          <div className="bg-blue-500/20 p-2 rounded-lg">
            <Shield className="w-8 h-8 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white">RAKSHA-GRID</h1>
            <p className="text-sm text-white/70 flex items-center space-x-2">
              <span>Hydrology Engine</span>
              <span className="flex h-3 w-3">
                <span className="animate-ping absolute inline-flex h-3 w-3 rounded-full bg-green-400 opacity-75"></span>
                <span className="relative inline-flex rounded-full h-3 w-3 bg-green-500"></span>
              </span>
              <span>System Active</span>
            </p>
          </div>
        </div>
      </div>

      {/* Sync Weather Button */}
      <div className="p-6">
        <button 
          onClick={handleSyncWeather}
          disabled={isSyncing}
          className={`w-full bg-gradient-to-r from-blue-500 to-cyan-500 hover:from-blue-600 hover:to-cyan-600 text-white font-semibold py-3 px-4 rounded-xl shadow-lg transition-all duration-300 transform hover:scale-105 flex items-center justify-center space-x-2 ${isSyncing ? 'opacity-70 cursor-not-allowed' : ''}`}
        >
          {isSyncing ? (
            <>
              <Loader2 className="w-5 h-5 animate-spin" />
              <span>Syncing...</span>
            </>
          ) : (
            <>
              <RefreshCw className="w-5 h-5" />
              <span>Sync Live Weather</span>
            </>
          )}
        </button>
      </div>

      {/* Selected Ward Data Section */}
      <div className="flex-1 p-6">
        <div className="bg-white/5 backdrop-blur-sm rounded-xl p-4 border border-white/10">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center">
            <MapPin className="w-5 h-5 mr-2" />
            {selectedWard ? wardName : 'Ward Data' }
          </h2>
          
          {!wardsData ? (
            <div className="text-center py-8">
              <div className="flex justify-center mb-4">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
              </div>
              <p className="text-white/60 text-sm">Initializing Hydrology Engine...</p>
            </div>
          ) : (
            <>
              {selectedWard ? (
                <div className="space-y-4">
                  {/* Readiness Score */}
                  <div className="bg-white/5 rounded-lg p-3">
                    <div className="flex justify-between items-center mb-1">
                      <span className="text-white/80 text-sm">Readiness Score</span>
                      <span className="text-white font-semibold">{readinessScore.toFixed(1)}</span>
                    </div>
                    <div className="w-full bg-white/10 rounded-full h-2">
                      <div 
                        className="bg-gradient-to-r from-green-400 to-blue-500 h-2 rounded-full transition-all duration-500" 
                        style={{ width: `${Math.min(100, readinessScore)}%` }}
                      ></div>
                    </div>
                  </div>

                  {/* Rainfall */}
                  <div className="bg-white/5 rounded-lg p-3">
                    <div className="flex justify-between items-center">
                      <div className="flex items-center space-x-2">
                        <CloudRain className="w-4 h-4 text-white/80" />
                        <span className="text-white/80 text-sm">Rainfall</span>
                      </div>
                      <span className="text-white font-semibold">{rainfall.toFixed(1)} mm</span>
                    </div>
                  </div>

                  {/* Drainage Capacity */}
                  <div className="bg-white/5 rounded-lg p-3">
                    <div className="flex justify-between items-center">
                      <div className="flex items-center space-x-2">
                        <Droplets className="w-4 h-4 text-white/80" />
                        <span className="text-white/80 text-sm">Capacity</span>
                      </div>
                      <span className="text-white font-semibold">{drainageCapacity} mm/hr</span>
                    </div>
                  </div>

                  {/* Alert Status */}
                  <div className="bg-white/5 rounded-lg p-3">
                    <div className="flex justify-between items-center">
                      <span className="text-white/80 text-sm">Alert Status</span>
                      <span className={`px-2 py-1 ${getAlertColor(alertStatus)} text-xs rounded-full`}>
                        {alertStatus}
                      </span>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center py-8">
                  <MapPin className="w-12 h-12 text-white/30 mx-auto mb-3" />
                  <p className="text-white/60 text-sm">Select a ward on the map to view hydrology data</p>
                </div>
              )}
            </>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-white/10">
        <p className="text-white/60 text-xs text-center">
          © {new Date().getFullYear()} RAKSHA-GRID
        </p>
        <p className="text-white/40 text-xs text-center mt-1">
          Urban Flood Management System
        </p>
      </div>
    </div>
  );
};

export default Sidebar;