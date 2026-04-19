import { useState, useEffect } from 'react';
import MapComponent from '@/components/MapComponent';
import SystemHeader from '@/components/SystemHeader';
import CoordinatesDisplay from '@/components/CoordinatesDisplay';
import ThreatMatrix from '@/components/ThreatMatrix';
import IntelFeed from '@/components/IntelFeed';
import HUDPanel from '@/components/HUDPanel';
import DataReadout from '@/components/DataReadout';

// Sample marker data
const sampleMarkers = [
  { id: '1', lat: 51.5074, lng: -0.1278, type: 'cyan' as const, label: 'London' },
  { id: '2', lat: 40.7128, lng: -74.0060, type: 'cyan' as const, label: 'New York' },
  { id: '3', lat: 35.6762, lng: 139.6503, type: 'crimson' as const, label: 'Tokyo' },
  { id: '4', lat: 55.7558, lng: 37.6173, type: 'crimson' as const, label: 'Moscow' },
  { id: '5', lat: 31.2304, lng: 121.4737, type: 'cyan' as const, label: 'Shanghai' },
  { id: '6', lat: -33.8688, lng: 151.2093, type: 'cyan' as const, label: 'Sydney' },
  { id: '7', lat: 48.8566, lng: 2.3522, type: 'cyan' as const, label: 'Paris' },
];

const threatData = [
  { region: 'APAC', level: 72, status: 'warning' as const },
  { region: 'EMEA', level: 45, status: 'active' as const },
  { region: 'AMER', level: 23, status: 'active' as const },
  { region: 'MENA', level: 89, status: 'critical' as const },
];

const intelItems = [
  {
    id: '1',
    timestamp: '14:32:07',
    type: 'alert' as const,
    message: 'Elevated naval activity detected in South China Sea corridor.',
    source: 'SAT-7',
  },
  {
    id: '2',
    timestamp: '14:28:45',
    type: 'update' as const,
    message: 'Asset Bravo-7 confirmed arrival at designated coordinates.',
    source: 'HUMINT',
  },
  {
    id: '3',
    timestamp: '14:15:22',
    type: 'routine' as const,
    message: 'Routine sweep complete. All sectors nominal.',
    source: 'SIGINT',
  },
  {
    id: '4',
    timestamp: '13:58:11',
    type: 'alert' as const,
    message: 'Unidentified aircraft entering restricted airspace.',
    source: 'RADAR',
  },
];

const Index = () => {
  const [currentCoords, setCurrentCoords] = useState({ lat: 20, lng: 0 });
  const [currentZoom, setCurrentZoom] = useState(3);
  const [activeAssets, setActiveAssets] = useState(47);

  // Simulate active assets changing
  useEffect(() => {
    const interval = setInterval(() => {
      setActiveAssets(prev => prev + Math.floor(Math.random() * 3) - 1);
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="relative w-screen h-screen overflow-hidden bg-void-black">
      {/* Map Layer */}
      <MapComponent 
        markers={sampleMarkers}
        center={[currentCoords.lat, currentCoords.lng]}
        zoom={currentZoom}
      />
      
      {/* Vignette Overlay */}
      <div className="vignette-overlay" />
      
      {/* System Header */}
      <SystemHeader />
      
      {/* Left Panel Stack */}
      <div className="fixed left-4 top-20 z-40 flex flex-col gap-3 max-w-[220px]">
        <CoordinatesDisplay 
          lat={currentCoords.lat} 
          lng={currentCoords.lng} 
          zoom={currentZoom}
        />
        <ThreatMatrix threats={threatData} />
      </div>
      
      {/* Right Panel Stack */}
      <div className="fixed right-4 top-20 z-40 flex flex-col gap-3 max-w-[300px]">
        <HUDPanel title="Active Operations" delay={100}>
          <div className="grid grid-cols-2 gap-4">
            <DataReadout label="Assets" value={activeAssets} variant="cyan" />
            <DataReadout label="Ops Active" value={12} variant="cyan" />
            <DataReadout label="Alerts" value={4} variant="crimson" />
            <DataReadout label="Uptime" value="99.7" unit="%" variant="neutral" />
          </div>
        </HUDPanel>
        
        <IntelFeed items={intelItems} />
      </div>
      
      {/* Bottom Status Bar */}
      <div className="fixed bottom-4 left-4 right-4 z-40">
        <div className="glass-panel-subtle px-4 py-2 flex items-center justify-between animate-fade-up animate-delay-500">
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2">
              <div className="w-1.5 h-1.5 rounded-full bg-cyan-glow animate-pulse-glow" />
              <span className="font-label text-[10px] uppercase tracking-wider text-text-secondary">
                COMMS: SECURE
              </span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-1.5 h-1.5 rounded-full bg-cyan-glow" />
              <span className="font-label text-[10px] uppercase tracking-wider text-text-secondary">
                SAT LINK: ACTIVE
              </span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-1.5 h-1.5 rounded-full bg-yellow-400" />
              <span className="font-label text-[10px] uppercase tracking-wider text-text-secondary">
                ENCRYPTION: AES-256
              </span>
            </div>
          </div>
          <div className="font-mono-data text-[10px] text-text-muted">
            SOLARIS v3.2.1 | CLEARANCE: ALPHA
          </div>
        </div>
      </div>
    </div>
  );
};

export default Index;
