// Main Map View Inner Component for Solaris Terminal
import { useEffect, useRef, useCallback, useState } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { useEventStore } from '@/store/eventStore';
import { hasValidCoordinates, getSeverityColor, getMarkerSize, REGION_BOUNDS } from '@/utils/eventHelpers';
import type { GdeltEvent } from '@/types/event';

// Dark map tiles
const DARK_TILE_URL = 'https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png';
const DARK_TILE_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> &copy; <a href="https://carto.com/attributions">CARTO</a>';

interface MapViewInnerProps {
  events: GdeltEvent[];
}

function MapViewInner({ events }: MapViewInnerProps) {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const markersRef = useRef<L.Marker[]>([]);
  const { region, setSelectedEvent } = useEventStore();
  const [isReady, setIsReady] = useState(false);

  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;

    const map = L.map(mapContainerRef.current, {
      center: [20, 0],
      zoom: 2,
      minZoom: 2,
      maxZoom: 18,
      zoomControl: true,
      attributionControl: true,
    });

    L.tileLayer(DARK_TILE_URL, {
      attribution: DARK_TILE_ATTRIBUTION,
    }).addTo(map);

    mapRef.current = map;
    setIsReady(true);

    return () => {
      if (mapRef.current) {
        mapRef.current.remove();
        mapRef.current = null;
      }
    };
  }, []);

  // Handle region changes
  useEffect(() => {
    if (!mapRef.current || !isReady) return;

    const regionData = REGION_BOUNDS[region];
    if (regionData) {
      const { minLat, maxLat, minLon, maxLon } = regionData.bounds;
      mapRef.current.fitBounds([
        [minLat, minLon],
        [maxLat, maxLon],
      ], { padding: [20, 20], animate: true });
    }
  }, [region, isReady]);

  // Update markers when events change
  useEffect(() => {
    if (!mapRef.current || !isReady) return;

    // Clear existing markers
    markersRef.current.forEach(marker => marker.remove());
    markersRef.current = [];

    // Add new markers
    const validEvents = events.filter(hasValidCoordinates);
    
    validEvents.forEach((event) => {
      if (!event.location) return;
      
      const color = getSeverityColor(event.goldstein_scale);
      const size = getMarkerSize(event.num_mentions);
      
      const icon = L.divIcon({
        html: `<div style="
          background-color: ${color};
          width: ${size}px;
          height: ${size}px;
          border-radius: 50%;
          border: 1px solid rgba(255,255,255,0.3);
          opacity: 0.85;
          box-shadow: 0 0 ${size/2}px ${color}40;
          cursor: pointer;
          transition: transform 0.15s ease;
        "></div>`,
        className: 'event-marker-wrapper',
        iconSize: [size, size],
        iconAnchor: [size / 2, size / 2],
      });

      const marker = L.marker([event.location.lat, event.location.lon], { icon });
      
      marker.on('click', () => {
        setSelectedEvent(event);
      });

      marker.addTo(mapRef.current!);
      markersRef.current.push(marker);
    });
  }, [events, isReady, setSelectedEvent]);

  return (
    <div 
      ref={mapContainerRef} 
      className="w-full h-full"
      style={{ background: '#0a0d14' }}
    />
  );
}

export default MapViewInner;
