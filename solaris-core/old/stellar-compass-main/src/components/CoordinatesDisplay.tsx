import HUDPanel from './HUDPanel';
import DataReadout from './DataReadout';

interface CoordinatesDisplayProps {
  lat: number;
  lng: number;
  zoom: number;
}

const CoordinatesDisplay = ({ lat, lng, zoom }: CoordinatesDisplayProps) => {
  const formatCoord = (value: number, isLat: boolean) => {
    const direction = isLat ? (value >= 0 ? 'N' : 'S') : (value >= 0 ? 'E' : 'W');
    return `${Math.abs(value).toFixed(4)}° ${direction}`;
  };

  return (
    <HUDPanel title="Navigation" delay={100} className="min-w-[180px]">
      <div className="space-y-3">
        <DataReadout 
          label="Latitude" 
          value={formatCoord(lat, true)} 
          variant="cyan"
        />
        <DataReadout 
          label="Longitude" 
          value={formatCoord(lng, false)} 
          variant="cyan"
        />
        <div className="h-px bg-text-muted/20" />
        <DataReadout 
          label="Zoom Level" 
          value={zoom.toFixed(1)} 
          variant="neutral"
        />
      </div>
    </HUDPanel>
  );
};

export default CoordinatesDisplay;
