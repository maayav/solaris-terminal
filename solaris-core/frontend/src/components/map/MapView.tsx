import { useEffect, useMemo, useRef } from 'react';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import 'leaflet.markercluster/dist/MarkerCluster.css';
import 'leaflet.markercluster/dist/MarkerCluster.Default.css';
import 'leaflet.markercluster';
import { useEventStore, useEvents } from '@/stores/eventStore';
import type { Event } from '@/services/apiClient';

// Helper function to get color based on Goldstein scale
const getSeverityColor = (goldsteinScale: number | null | undefined): string => {
  if (goldsteinScale === null || goldsteinScale === undefined) return '#94a3b8'; // slate-400
  if (goldsteinScale < -5) return '#ef4444'; // red-500 - Severe negative
  if (goldsteinScale < 0) return '#f97316'; // orange-500 - Moderate negative
  if (goldsteinScale < 5) return '#eab308'; // yellow-500 - Neutral
  return '#22c55e'; // green-500 - Positive
};

// Create custom particle icon for individual events
const createParticleIcon = (event: Event) => {
  const color = getSeverityColor(event.goldstein_scale);
  return L.divIcon({
    className: 'particle-marker',
    html: `<div class="particle-dot" style="
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: ${color};
      box-shadow: 0 0 12px ${color}, 0 0 24px ${color}80;
      animation: pulse-shimmer 3s infinite ease-in-out;
    "></div>`,
    iconSize: [6, 6],
    iconAnchor: [3, 3],
  });
};

// Create nebula cluster icon
const createClusterIcon = (cluster: L.MarkerCluster) => {
  const childMarkers = cluster.getAllChildMarkers();
  const count = childMarkers.length;
  
  // Calculate average severity for cluster color
  let totalGoldstein = 0;
  childMarkers.forEach((marker: any) => {
    const event = marker.options.eventData as Event;
    if (event) {
      totalGoldstein += event.goldstein_scale;
    }
  });
  const avgGoldstein = totalGoldstein / count;
  const color = getSeverityColor(avgGoldstein);
  
  // Size based on count
  const size = Math.min(80, 40 + Math.log(count) * 10);
  
  return L.divIcon({
    className: 'nebula-cluster',
    html: `
      <div class="nebula-glow" style="
        width: ${size}px;
        height: ${size}px;
        background: radial-gradient(circle, ${color}66 0%, ${color}33 40%, transparent 70%);
        filter: blur(4px);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
      ">
        <span style="
          position: absolute;
          color: white;
          font-family: 'JetBrains Mono', monospace;
          font-size: 11px;
          font-weight: 600;
          text-shadow: 0 0 10px ${color};
          filter: blur(0);
        ">${count}</span>
      </div>
    `,
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
  });
};

export function MapView() {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const clusterGroupRef = useRef<L.MarkerClusterGroup | null>(null);
  
  const selectEvent = useEventStore((state) => state.selectEvent);
  const events = useEventStore((state) => state.events);
  
  // Use React Query to fetch events from backend
  const { data: eventsData, isLoading, error } = useEvents();
  
  // Use filtered events from store
  const displayEvents = useMemo(() => {
    return events.filter(event => {
      // Filter by time
      const { timeFilter } = useEventStore.getState();
      const hoursMap: Record<string, number> = { '24H': 24, '3D': 72, '7D': 168 };
      const cutoff = new Date(Date.now() - hoursMap[timeFilter] * 60 * 60 * 1000);
      return new Date(event.date) >= cutoff;
    });
  }, [events]);
  
  // Initialize map
  useEffect(() => {
    if (!mapContainerRef.current || mapRef.current) return;
    
    const map = L.map(mapContainerRef.current, {
      center: [30, 30],
      zoom: 3,
      zoomControl: false,
      attributionControl: false,
      minZoom: 2,
      maxZoom: 12,
      worldCopyJump: true,
    });
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
      attribution: '&copy; OpenStreetMap',
    }).addTo(map);
    
    mapRef.current = map;
    
    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);
  
  // Update markers when events change
  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    
    // Remove existing cluster group
    if (clusterGroupRef.current) {
      map.removeLayer(clusterGroupRef.current);
    }
    
    // Create new cluster group
    const clusterGroup = L.markerClusterGroup({
      chunkedLoading: true,
      maxClusterRadius: 60,
      spiderfyOnMaxZoom: true,
      showCoverageOnHover: false,
      zoomToBoundsOnClick: true,
      iconCreateFunction: createClusterIcon,
    });
    
    // Add markers
    displayEvents.forEach((event) => {
      // Skip events without location data
      if (!event.location?.lat || !event.location?.lon) return;
      
      const marker = L.marker([event.location.lat, event.location.lon], {
        icon: createParticleIcon(event),
        eventData: event,
      } as any);
      
      marker.on('click', () => {
        selectEvent(event);
      });
      
      clusterGroup.addLayer(marker);
    });
    
    map.addLayer(clusterGroup);
    clusterGroupRef.current = clusterGroup;
    
  }, [displayEvents, selectEvent]);
  
  return (
    <div className="relative w-full h-full">
      {/* Map Container */}
      <div 
        ref={mapContainerRef} 
        className="w-full h-full map-dark"
        style={{ background: '#050505' }}
      />
      
      {/* Vignette Overlay */}
      <div 
        className="absolute inset-0 pointer-events-none z-[1000]"
        style={{
          background: 'radial-gradient(circle at center, transparent 30%, #050505 100%)',
        }}
      />
      
      {/* Scan Lines Effect */}
      <div 
        className="absolute inset-0 pointer-events-none z-[999] opacity-[0.03]"
        style={{
          background: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(255,255,255,0.03) 2px, rgba(255,255,255,0.03) 4px)',
        }}
      />
    </div>
  );
}
