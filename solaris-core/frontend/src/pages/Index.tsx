import { Header } from '@/components/ui/Header';
import { FilterBar } from '@/components/ui/FilterBar';
import { StatsBar } from '@/components/ui/StatsBar';
import { EventDetailPanel } from '@/components/panels/EventDetailPanel';
import { MapView } from '@/components/map/MapView';

const Index = () => {
  return (
    <div className="relative w-full h-screen overflow-hidden bg-[#050505]">
      {/* Header */}
      <Header />
      
      {/* Filter Bar */}
      <FilterBar />
      
      {/* Map View */}
      <MapView />
      
      {/* Stats Bar */}
      <StatsBar />
      
      {/* Event Detail Panel */}
      <EventDetailPanel />
      
      {/* Bottom Right Branding */}
      <div className="absolute bottom-6 right-6 z-[1050] text-right">
        <div className="text-[10px] text-slate-600 font-mono uppercase tracking-wider">
          Solaris Terminal v1.0
        </div>
        <div className="text-[10px] text-slate-700 font-mono">
          GEOINT • SIGINT • OSINT
        </div>
      </div>
    </div>
  );
};

export default Index;
