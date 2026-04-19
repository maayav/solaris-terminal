// Dynamic Map wrapper to avoid SSR issues with Leaflet
import { lazy, Suspense } from 'react';
import type { GdeltEvent } from '@/types/event';

const MapViewInner = lazy(() => import('./MapViewInner'));

interface MapViewProps {
  events: GdeltEvent[];
}

export function MapView({ events }: MapViewProps) {
  return (
    <Suspense fallback={
      <div className="w-full h-full flex items-center justify-center bg-background">
        <div className="text-sm text-muted-foreground">Loading map...</div>
      </div>
    }>
      <MapViewInner events={events} />
    </Suspense>
  );
}

export default MapView;
