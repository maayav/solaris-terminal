// Solaris Terminal - Main Index Page
import { useMemo } from 'react';
import { useEventStore } from '@/store/eventStore';
import { useEvents } from '@/hooks/useEvents';
import { TerminalHeader } from '@/components/layout/TerminalHeader';
import { MapView } from '@/components/map/MapView';
import { EventDetailPanel } from '@/components/panels/EventDetailPanel';
import { EventFeed } from '@/components/panels/EventFeed';
import { MapLegend } from '@/components/ui/MapLegend';
import { MapLoadingState } from '@/components/ui/LoadingOverlay';
import { ErrorDisplay } from '@/components/ui/ErrorDisplay';
import { cn } from '@/lib/utils';

// Mock data for demonstration when API is not available
const generateMockEvents = () => {
  const countries = [
    { name: 'Washington, D.C., United States', code: 'USA', lat: 38.9072, lon: -77.0369 },
    { name: 'Beijing, China', code: 'CHN', lat: 39.9042, lon: 116.4074 },
    { name: 'Moscow, Russia', code: 'RUS', lat: 55.7558, lon: 37.6173 },
    { name: 'London, United Kingdom', code: 'GBR', lat: 51.5074, lon: -0.1278 },
    { name: 'Paris, France', code: 'FRA', lat: 48.8566, lon: 2.3522 },
    { name: 'Berlin, Germany', code: 'DEU', lat: 52.5200, lon: 13.4050 },
    { name: 'Tokyo, Japan', code: 'JPN', lat: 35.6762, lon: 139.6503 },
    { name: 'New Delhi, India', code: 'IND', lat: 28.6139, lon: 77.2090 },
    { name: 'Brasilia, Brazil', code: 'BRA', lat: -15.7975, lon: -47.8919 },
    { name: 'Canberra, Australia', code: 'AUS', lat: -35.2809, lon: 149.1300 },
    { name: 'Cairo, Egypt', code: 'EGY', lat: 30.0444, lon: 31.2357 },
    { name: 'Pretoria, South Africa', code: 'ZAF', lat: -25.7479, lon: 28.2293 },
    { name: 'Seoul, South Korea', code: 'KOR', lat: 37.5665, lon: 126.9780 },
    { name: 'Ankara, Turkey', code: 'TUR', lat: 39.9334, lon: 32.8597 },
    { name: 'Riyadh, Saudi Arabia', code: 'SAU', lat: 24.7136, lon: 46.6753 },
    { name: 'Tehran, Iran', code: 'IRN', lat: 35.6892, lon: 51.3890 },
    { name: 'Kyiv, Ukraine', code: 'UKR', lat: 50.4501, lon: 30.5234 },
    { name: 'Warsaw, Poland', code: 'POL', lat: 52.2297, lon: 21.0122 },
    { name: 'Ottawa, Canada', code: 'CAN', lat: 45.4215, lon: -75.6972 },
    { name: 'Mexico City, Mexico', code: 'MEX', lat: 19.4326, lon: -99.1332 },
    { name: 'Buenos Aires, Argentina', code: 'ARG', lat: -34.6037, lon: -58.3816 },
    { name: 'Jakarta, Indonesia', code: 'IDN', lat: -6.2088, lon: 106.8456 },
    { name: 'Manila, Philippines', code: 'PHL', lat: 14.5995, lon: 120.9842 },
    { name: 'Bangkok, Thailand', code: 'THA', lat: 13.7563, lon: 100.5018 },
    { name: 'Hanoi, Vietnam', code: 'VNM', lat: 21.0285, lon: 105.8542 },
  ];

  const eventTypes = ['010', '020', '040', '050', '100', '110', '130', '140', '150', '180'];
  const quadClasses = [1, 2, 3, 4];
  const sources = ['Reuters', 'AP News', 'AFP', 'BBC', 'CNN', 'Al Jazeera', 'Xinhua', 'TASS'];

  return Array.from({ length: 100 }, (_, i) => {
    const country = countries[Math.floor(Math.random() * countries.length)];
    const actor2Country = countries[Math.floor(Math.random() * countries.length)];
    const goldstein = (Math.random() * 20) - 10; // -10 to +10
    const hoursAgo = Math.floor(Math.random() * 72);
    const date = new Date(Date.now() - hoursAgo * 60 * 60 * 1000);

    return {
      id: i + 1,
      date: date.toISOString(),
      event_code: eventTypes[Math.floor(Math.random() * eventTypes.length)],
      event_base_code: '01',
      event_root_code: '0',
      quad_class: quadClasses[Math.floor(Math.random() * quadClasses.length)],
      goldstein_scale: Number(goldstein.toFixed(1)),
      avg_tone: Number(((Math.random() * 10) - 5).toFixed(2)),
      num_mentions: Math.floor(Math.random() * 50) + 1,
      num_sources: Math.floor(Math.random() * 10) + 1,
      num_articles: Math.floor(Math.random() * 8) + 1,
      actor1: {
        code: country.code,
        name: country.code,
        country_code: country.code,
      },
      actor2: {
        code: actor2Country.code,
        name: actor2Country.code,
        country_code: actor2Country.code,
      },
      location: {
        full_name: country.name,
        country_code: country.code,
        adm1_code: '',
        lat: country.lat + (Math.random() - 0.5) * 5,
        lon: country.lon + (Math.random() - 0.5) * 5,
        geo_type: 'city',
      },
      source_url: 'https://example.com/article/' + (i + 1),
      source_name: sources[Math.floor(Math.random() * sources.length)],
      datetime_added: date.toISOString(),
      created_at: date.toISOString(),
      updated_at: date.toISOString(),
    };
  });
};

const Index = () => {
  const { isEventFeedOpen, timeRange } = useEventStore();
  
  // Try to fetch from API
  const { data, isLoading: queryLoading, error, refetch } = useEvents();

  // Use mock data if API fails or returns no data
  // Regenerate mock data when timeRange changes
  const mockEvents = useMemo(() => generateMockEvents(), [timeRange]);
  const events = data?.items && data.items.length > 0 ? data.items : mockEvents;
  
  const isLoading = queryLoading;
  const showError = error && !data?.items;

  return (
    <div className="h-screen w-screen overflow-hidden bg-background flex flex-col">
      {/* Header */}
      <TerminalHeader events={events} isLoading={isLoading} />

      {/* Main Content */}
      <div className="flex-1 relative overflow-hidden">
        {/* Map */}
        <div 
          className={cn(
            "absolute inset-0 transition-all duration-300",
            isEventFeedOpen ? "left-72" : "left-0"
          )}
        >
          <MapView events={events} />
          
          {/* Legend */}
          <MapLegend />
          
          {/* Loading overlay */}
          {isLoading && <MapLoadingState />}
          
          {/* Error display */}
          {showError && (
            <ErrorDisplay 
              message={error instanceof Error ? error.message : 'Failed to connect to API'} 
              onRetry={() => refetch()}
            />
          )}
        </div>

        {/* Event Feed Panel */}
        <EventFeed events={events} />
        
        {/* Event Detail Panel */}
        <EventDetailPanel />
      </div>

      {/* Status Bar */}
      <footer className="h-6 bg-terminal-header border-t border-terminal-border flex items-center justify-between px-4 text-2xs text-muted-foreground">
        <div className="flex items-center gap-4">
          <span>SOLARIS TERMINAL v0.1.0</span>
          <span className="text-terminal-dim">|</span>
          <span>GDELT Event Database</span>
        </div>
        <div className="flex items-center gap-4">
          <span>Events: {events.length.toLocaleString()}</span>
          <span className="text-terminal-dim">|</span>
          <span>{new Date().toLocaleTimeString('en-US', { timeZone: 'UTC' })} UTC</span>
        </div>
      </footer>
    </div>
  );
};

export default Index;
