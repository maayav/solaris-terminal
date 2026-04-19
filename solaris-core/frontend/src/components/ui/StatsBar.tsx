import { useEventStore, useEvents } from '@/stores/eventStore';
import { useMemo } from 'react';
import { TrendingDown, TrendingUp, Activity, Globe } from 'lucide-react';

export function StatsBar() {
  // Use React Query hook to fetch events
  const { data: eventsData } = useEvents();
  const events = eventsData?.items || [];
  
  const stats = useMemo(() => {
    if (events.length === 0) return null;
    
    const severeCount = events.filter(e => (e.goldstein_scale ?? 0) < -5).length;
    const positiveCount = events.filter(e => (e.goldstein_scale ?? 0) > 5).length;
    const avgGoldstein = events.reduce((sum, e) => sum + (e.goldstein_scale ?? 0), 0) / events.length;
    const totalMentions = events.reduce((sum, e) => sum + e.num_mentions, 0);
    
    const uniqueRegions = new Set(events.map(e => e.location?.full_name?.split(', ').pop() || 'Unknown')).size;
    
    return {
      severeCount,
      positiveCount,
      avgGoldstein: avgGoldstein.toFixed(1),
      totalMentions,
      uniqueRegions,
    };
  }, [events]);
  
  if (!stats) return null;
  
  return (
    <div className="absolute bottom-6 left-6 z-[1050]">
      <div className="flex items-stretch gap-4">
        {/* Severe Events */}
        <div className="bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-lg p-4 min-w-[140px]">
          <div className="flex items-center gap-2 text-red-500 mb-2">
            <TrendingDown className="w-4 h-4" />
            <span className="text-[10px] uppercase tracking-wider">Severe</span>
          </div>
          <div className="font-mono text-2xl text-white">{stats.severeCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Critical events</div>
        </div>
        
        {/* Positive Events */}
        <div className="bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-lg p-4 min-w-[140px]">
          <div className="flex items-center gap-2 text-emerald-500 mb-2">
            <TrendingUp className="w-4 h-4" />
            <span className="text-[10px] uppercase tracking-wider">Positive</span>
          </div>
          <div className="font-mono text-2xl text-white">{stats.positiveCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Favorable events</div>
        </div>
        
        {/* Global Sentiment */}
        <div className="bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-lg p-4 min-w-[140px]">
          <div className="flex items-center gap-2 text-amber-500 mb-2">
            <Activity className="w-4 h-4" />
            <span className="text-[10px] uppercase tracking-wider">Sentiment</span>
          </div>
          <div className="font-mono text-2xl text-white">{stats.avgGoldstein}</div>
          <div className="text-[10px] text-slate-500 mt-1">Avg. Goldstein</div>
        </div>
        
        {/* Coverage */}
        <div className="bg-slate-900/80 backdrop-blur-xl border border-white/10 rounded-lg p-4 min-w-[140px]">
          <div className="flex items-center gap-2 text-blue-500 mb-2">
            <Globe className="w-4 h-4" />
            <span className="text-[10px] uppercase tracking-wider">Coverage</span>
          </div>
          <div className="font-mono text-2xl text-white">{stats.uniqueRegions}</div>
          <div className="text-[10px] text-slate-500 mt-1">Active regions</div>
        </div>
      </div>
    </div>
  );
}
