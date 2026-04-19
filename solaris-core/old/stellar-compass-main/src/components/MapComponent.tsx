import { useEffect, useRef, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

interface MarkerData {
  id: string;
  lat: number;
  lng: number;
  type: 'cyan' | 'crimson';
  label?: string;
}

interface MapComponentProps {
  markers?: MarkerData[];
  center?: [number, number];
  zoom?: number;
}

const ZOOM_THRESHOLD = 9;

// Generate sparkle positions for particle cloud
const generateSparklePositions = (count: number = 6) => {
  return Array.from({ length: count }, (_, i) => ({
    x: Math.random() * 50 - 25,
    y: Math.random() * 50 - 25,
    delay: Math.random() * 2,
    duration: 2 + Math.random() * 2,
  }));
};

// Create beacon marker HTML
const createBeaconHtml = (type: 'cyan' | 'crimson', isVisible: boolean) => {
  return `
    <div class="beacon-dissolve ${isVisible ? '' : 'hidden'}">
      <div class="marker-beacon-${type}"></div>
    </div>
  `;
};

// Create particle cloud HTML
const createParticleCloudHtml = (type: 'cyan' | 'crimson', isVisible: boolean) => {
  const sparkles = generateSparklePositions(6);
  const sparkleHtml = sparkles.map((s, i) => `
    <div 
      class="sparkle sparkle-${type}" 
      style="
        left: calc(50% + ${s.x}px);
        top: calc(50% + ${s.y}px);
        animation-delay: ${s.delay}s;
        animation-duration: ${s.duration}s, ${s.duration * 2}s;
      "
    ></div>
  `).join('');
  
  return `
    <div class="particle-cloud particle-appear ${isVisible ? '' : 'hidden'}">
      ${sparkleHtml}
    </div>
  `;
};

const MapComponent = ({ 
  markers = [], 
  center = [20, 0], 
  zoom = 3 
}: MapComponentProps) => {
  const mapRef = useRef<HTMLDivElement>(null);
  const mapInstanceRef = useRef<L.Map | null>(null);
  const markersLayerRef = useRef<L.LayerGroup | null>(null);
  const [currentZoom, setCurrentZoom] = useState(zoom);

  // Initialize map
  useEffect(() => {
    if (!mapRef.current || mapInstanceRef.current) return;

    const map = L.map(mapRef.current, {
      center,
      zoom,
      zoomControl: false,
      attributionControl: false,
      minZoom: 2,
      maxZoom: 18,
    });

    // CartoDB Dark Matter tiles
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      subdomains: 'abcd',
      maxZoom: 19,
    }).addTo(map);

    // Create markers layer
    markersLayerRef.current = L.layerGroup().addTo(map);

    // Zoom event listener
    map.on('zoomend', () => {
      setCurrentZoom(map.getZoom());
    });

    mapInstanceRef.current = map;

    return () => {
      map.remove();
      mapInstanceRef.current = null;
    };
  }, []);

  // Update markers based on zoom level
  useEffect(() => {
    if (!markersLayerRef.current || !mapInstanceRef.current) return;

    markersLayerRef.current.clearLayers();

    const isParticleMode = currentZoom >= ZOOM_THRESHOLD;

    markers.forEach((marker) => {
      const icon = L.divIcon({
        className: 'marker-beacon',
        html: isParticleMode 
          ? createParticleCloudHtml(marker.type, true)
          : createBeaconHtml(marker.type, true),
        iconSize: isParticleMode ? [60, 60] : [40, 40],
        iconAnchor: isParticleMode ? [30, 30] : [20, 20],
      });

      L.marker([marker.lat, marker.lng], { icon })
        .addTo(markersLayerRef.current!);
    });
  }, [markers, currentZoom]);

  return (
    <div className="map-container">
      <div ref={mapRef} className="w-full h-full" />
    </div>
  );
};

export default MapComponent;
