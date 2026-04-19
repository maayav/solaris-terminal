import { useEventStore, TimeFilter, RegionFilter, useEvents } from '@/stores/eventStore';
import { cn } from '@/lib/utils';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';

const timeOptions: TimeFilter[] = ['24H', '3D', '7D'];
const regionOptions: RegionFilter[] = ['Global', 'North America', 'EMEA', 'APAC', 'LATAM'];

export function FilterBar() {
  const timeFilter = useEventStore((state) => state.timeFilter);
  const regionFilter = useEventStore((state) => state.regionFilter);
  const setTimeFilter = useEventStore((state) => state.setTimeFilter);
  const setRegionFilter = useEventStore((state) => state.setRegionFilter);
  
  // Use React Query to get events
  const { data: eventsData } = useEvents();
  const eventCount = eventsData?.items?.length || 0;
  
  return (
    <div className="absolute top-6 left-1/2 -translate-x-1/2 z-[1050]">
      <div className="flex items-center gap-4 px-5 py-3 bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-full shadow-2xl">
        {/* Time Filter Toggle */}
        <div className="flex items-center gap-1 bg-slate-800/50 rounded-full p-1">
          {timeOptions.map((option) => (
            <button
              key={option}
              onClick={() => setTimeFilter(option)}
              className={cn(
                'px-4 py-1.5 rounded-full text-xs font-mono font-medium transition-all',
                timeFilter === option
                  ? 'bg-white text-slate-900'
                  : 'text-slate-400 hover:text-white'
              )}
            >
              {option}
            </button>
          ))}
        </div>
        
        {/* Divider */}
        <div className="w-px h-6 bg-white/10" />
        
        {/* Region Filter */}
        <Select value={regionFilter} onValueChange={(v) => setRegionFilter(v as RegionFilter)}>
          <SelectTrigger className="w-[140px] h-9 bg-slate-800/50 border-white/10 text-white text-xs font-medium rounded-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent className="bg-slate-900 border-white/10">
            {regionOptions.map((option) => (
              <SelectItem 
                key={option} 
                value={option}
                className="text-white hover:bg-white/10 focus:bg-white/10 focus:text-white"
              >
                {option}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        
        {/* Divider */}
        <div className="w-px h-6 bg-white/10" />
        
        {/* Event Count */}
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-xs text-slate-400">
            <span className="font-mono text-white">{eventCount}</span> events
          </span>
        </div>
      </div>
    </div>
  );
}
