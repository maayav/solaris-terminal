import { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup } from 'react-leaflet';
import { Icon } from 'leaflet';
import { 
  Search, 
  Bell, 
  Menu, 
  X,
  AlertTriangle,
  Globe,
  Clock,
  Filter,
  RefreshCw,
  Activity,
  Zap,
  BarChart3,
  Map as MapIcon
} from 'lucide-react';
import { format } from 'date-fns';
import { useEvents } from './hooks/useEvents';
import { useHealthCheck } from './hooks/useHealthCheck';
import { EventCard } from './components/EventCard';
import { StatsCard } from './components/StatsCard';
import { Sidebar } from './components/Sidebar';
import { FilterPanel } from './components/FilterPanel';
import { EventDetailModal } from './components/EventDetailModal';
import { Event, EventFilters } from './types/event';
import 'leaflet/dist/leaflet.css';

// Fix Leaflet default marker icon
const defaultIcon = new Icon({
  iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
  iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
  shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  iconSize: [25, 41],
  iconAnchor: [12, 41],
  popupAnchor: [1, -34],
  shadowSize: [41, 41]
});

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [filterPanelOpen, setFilterPanelOpen] = useState(false);
  const [selectedEvent, setSelectedEvent] = useState<Event | null>(null);
  const [filters, setFilters] = useState<EventFilters>({});
  const [view, setView] = useState<'map' | 'list'>('map');
  
  const { events, loading, error, refresh, stats } = useEvents(filters);
  const { health, loading: healthLoading } = useHealthCheck();

  // Auto-refresh every 30 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      refresh();
    }, 30000);
    return () => clearInterval(interval);
  }, [refresh]);

  const handleEventClick = (event: Event) => {
    setSelectedEvent(event);
  };

  const handleFilterChange = (newFilters: EventFilters) => {
    setFilters(newFilters);
  };

  return (
    <div className="relative w-screen h-screen overflow-hidden bg-[#0a0a0f]">
      {/* Map Layer - Base */}
      {view === 'map' && (
        <div className="absolute inset-0 z-0">
          <MapContainer
            center={[20, 0]}
            zoom={2}
            className="h-full w-full"
            scrollWheelZoom={true}
          >
            <TileLayer
              attribution='&copy; <a href="https://carto.com/">CARTO</a>'
              url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
            />
            {events.map((event) => (
              event.latitude && event.longitude && (
                <Marker
                  key={event.id}
                  position={[event.latitude, event.longitude]}
                  icon={defaultIcon}
                  eventHandlers={{
                    click: () => handleEventClick(event),
                  }}
                >
                  <Popup>
                    <div className="p-2">
                      <h3 className="font-semibold text-gray-900">{event.title}</h3>
                      <p className="text-sm text-gray-600 mt-1">{event.location}</p>
                      <span className={`inline-block mt-2 px-2 py-0.5 text-xs rounded ${
                        event.severity === 'critical' ? 'bg-red-100 text-red-800' :
                        event.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                        event.severity === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                        'bg-blue-100 text-blue-800'
                      }`}>
                        {event.severity}
                      </span>
                    </div>
                  </Popup>
                </Marker>
              )
            ))}
          </MapContainer>
        </div>
      )}

      {/* Vignette Overlay */}
      <div className="vignette-overlay" />

      {/* Header - Fixed */}
      <header className="fixed top-0 left-0 right-0 z-50 glass-panel-subtle animate-fade-up">
        <div className="flex items-center justify-between h-14 px-4 lg:px-6">
          {/* Left: Logo & Menu */}
          <div className="flex items-center gap-4">
            <button 
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-2 hover:bg-white/10 rounded-lg transition-colors"
            >
              {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-500 to-blue-600 flex items-center justify-center">
                <Globe size={18} className="text-white" />
              </div>
              <div>
                <h1 className="text-base font-semibold tracking-tight">Solaris Terminal</h1>
                <p className="text-[10px] text-gray-500 uppercase tracking-wider">Global Event Intelligence</p>
              </div>
            </div>
          </div>

          {/* Center: Search */}
          <div className="hidden md:flex flex-1 max-w-md mx-8">
            <div className="relative w-full">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" size={16} />
              <input 
                type="text"
                placeholder="Search events, locations, or keywords..."
                className="w-full pl-9 pr-4 py-2 bg-white/5 border border-white/10 rounded-lg text-sm focus:outline-none focus:border-cyan-500/50 focus:ring-1 focus:ring-cyan-500/50 transition-all placeholder:text-gray-600"
              />
            </div>
          </div>

          {/* Right: Actions */}
          <div className="flex items-center gap-2">
            <button 
              onClick={() => setFilterPanelOpen(!filterPanelOpen)}
              className={`p-2 rounded-lg transition-colors ${filterPanelOpen ? 'bg-cyan-500/20 text-cyan-400' : 'hover:bg-white/10'}`}
            >
              <Filter size={18} />
            </button>
            <button 
              onClick={refresh}
              className="p-2 hover:bg-white/10 rounded-lg transition-colors"
              disabled={loading}
            >
              <RefreshCw size={18} className={loading ? 'animate-spin' : ''} />
            </button>
            <button className="p-2 hover:bg-white/10 rounded-lg transition-colors relative">
              <Bell size={18} />
              <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
            </button>
            <div className="hidden sm:flex items-center gap-2 ml-2 px-3 py-1.5 glass-panel-subtle rounded-lg">
              <div className={`w-2 h-2 rounded-full ${health?.status === 'healthy' ? 'bg-emerald-500' : 'bg-red-500'} animate-pulse-glow`}></div>
              <span className="text-xs text-gray-400">
                {healthLoading ? 'Checking...' : health?.status === 'healthy' ? 'Live' : 'Issues'}
              </span>
            </div>
          </div>
        </div>
      </header>

      {/* Stats Bar - Below Header */}
      <div className="fixed left-0 right-0 top-14 z-40 px-4 lg:px-6 py-3 animate-fade-up animate-delay-100">
        <div className="flex items-center gap-3 overflow-x-auto scrollbar-hide">
          <StatsCard 
            label="Total Events"
            value={stats?.total_events || 0}
            icon={Activity}
            trend={stats?.trend}
          />
          <StatsCard 
            label="Active Alerts"
            value={stats?.active_alerts || 0}
            icon={AlertTriangle}
            color="amber"
          />
          <StatsCard 
            label="High Impact"
            value={stats?.high_impact_events || 0}
            icon={Zap}
            color="red"
          />
          <StatsCard 
            label="Last Update"
            value={stats?.last_update ? format(new Date(stats.last_update), 'HH:mm:ss') : '--:--:--'}
            icon={Clock}
            color="cyan"
          />
        </div>
      </div>

      {/* Left Panel - View Toggle */}
      <div className="fixed left-4 top-32 z-40 flex flex-col gap-2 animate-fade-up animate-delay-200">
        <button
          onClick={() => setView('map')}
          className={`p-3 rounded-lg transition-all hud-interactive ${view === 'map' ? 'glass-panel bg-cyan-500/20 text-cyan-400' : 'glass-panel-subtle hover:bg-white/10'}`}
        >
          <MapIcon size={18} />
        </button>
        <button
          onClick={() => setView('list')}
          className={`p-3 rounded-lg transition-all hud-interactive ${view === 'list' ? 'glass-panel bg-cyan-500/20 text-cyan-400' : 'glass-panel-subtle hover:bg-white/10'}`}
        >
          <BarChart3 size={18} />
        </button>
      </div>

      {/* Right Panel - Recent Events */}
      <div className="hidden xl:flex fixed right-4 top-32 z-40 flex-col gap-3 max-w-[280px] animate-fade-up animate-delay-300">
        <div className="glass-panel p-4">
          <div className="mb-3 flex items-center gap-2">
            <Activity size={16} className="text-cyan-400" />
            <span className="font-label text-xs uppercase tracking-wider text-gray-400">
              Recent Events
            </span>
          </div>
          <div className="space-y-2 max-h-[calc(100vh-200px)] overflow-y-auto scrollbar-hide">
            {loading ? (
              <div className="flex items-center justify-center py-8">
                <RefreshCw className="animate-spin text-cyan-500" size={20} />
              </div>
            ) : (
              events.slice(0, 6).map((event) => (
                <EventCard 
                  key={event.id} 
                  event={event} 
                  compact
                  onClick={() => handleEventClick(event)}
                />
              ))
            )}
          </div>
        </div>
      </div>

      {/* List View Content */}
      {view === 'list' && (
        <div className="absolute inset-0 z-0 pt-32 overflow-y-auto bg-[#0a0a0f]">
          <div className="max-w-4xl mx-auto px-6 pb-8 space-y-4">
            {loading ? (
              <div className="flex items-center justify-center h-64">
                <RefreshCw className="animate-spin text-cyan-500" size={32} />
              </div>
            ) : error ? (
              <div className="text-center py-12">
                <AlertTriangle className="mx-auto text-red-500 mb-4" size={48} />
                <p className="text-gray-400">{error}</p>
                <button 
                  onClick={refresh}
                  className="mt-4 px-4 py-2 bg-cyan-500 hover:bg-cyan-600 rounded-lg transition-colors"
                >
                  Retry
                </button>
              </div>
            ) : events.length === 0 ? (
              <div className="text-center py-12">
                <Globe className="mx-auto text-gray-600 mb-4" size={48} />
                <p className="text-gray-400">No events found</p>
              </div>
            ) : (
              events.map((event) => (
                <EventCard 
                  key={event.id} 
                  event={event} 
                  onClick={() => handleEventClick(event)}
                />
              ))
            )}
          </div>
        </div>
      )}

      {/* Sidebar */}
      <Sidebar isOpen={sidebarOpen} onClose={() => setSidebarOpen(false)} />

      {/* Filter Panel */}
      <FilterPanel 
        isOpen={filterPanelOpen} 
        onClose={() => setFilterPanelOpen(false)}
        filters={filters}
        onFilterChange={handleFilterChange}
      />

      {/* Event Detail Modal */}
      {selectedEvent && (
        <EventDetailModal 
          event={selectedEvent} 
          onClose={() => setSelectedEvent(null)} 
        />
      )}
    </div>
  );
}

export default App;
