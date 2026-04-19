import { X, ExternalLink, Clock, MapPin, TrendingDown, TrendingUp, Minus } from 'lucide-react';
import { useEventStore } from '@/stores/eventStore';
import { cn } from '@/lib/utils';

// Helper functions for event display
const getSeverityColor = (goldsteinScale: number | null | undefined): string => {
  if (goldsteinScale === null || goldsteinScale === undefined) return '#94a3b8';
  if (goldsteinScale < -5) return '#ef4444';
  if (goldsteinScale < 0) return '#f97316';
  if (goldsteinScale < 5) return '#eab308';
  return '#22c55e';
};

const getSeverityLabel = (goldsteinScale: number | null | undefined): string => {
  if (goldsteinScale === null || goldsteinScale === undefined) return 'Unknown';
  if (goldsteinScale < -5) return 'Severe Negative';
  if (goldsteinScale < 0) return 'Moderate Negative';
  if (goldsteinScale < 5) return 'Neutral';
  return 'Positive';
};

const relatedTickers = ['SPY', 'LMT', 'RTX', 'NOC', 'GD'];

export function EventDetailPanel() {
  const selectedEvent = useEventStore((state) => state.selectedEvent);
  const isPanelOpen = useEventStore((state) => state.isPanelOpen);
  const closePanel = useEventStore((state) => state.closePanel);
  
  if (!selectedEvent) return null;
  
  const severityLabel = getSeverityLabel(selectedEvent.goldstein_scale);
  const severityColor = getSeverityColor(selectedEvent.goldstein_scale);
  const isNegative = selectedEvent.goldstein_scale < 0;
  const isPositive = selectedEvent.goldstein_scale > 5;
  
  const formattedDate = new Date(selectedEvent.date).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
  
  return (
    <div
      className={cn(
        'fixed top-0 right-0 h-full w-[420px] z-[1100] transform transition-transform duration-300 ease-out',
        isPanelOpen ? 'translate-x-0' : 'translate-x-full'
      )}
    >
      {/* Glassmorphism Panel */}
      <div className="h-full bg-slate-900/90 backdrop-blur-xl border-l border-white/10 flex flex-col">
        {/* Header */}
        <div className="p-6 border-b border-white/10">
          <div className="flex items-start justify-between gap-4">
            <div className="flex-1">
              {/* Severity Badge */}
              <div 
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-mono font-semibold mb-3"
                style={{ 
                  backgroundColor: `${severityColor}20`,
                  color: severityColor,
                  border: `1px solid ${severityColor}40`
                }}
              >
                {isNegative && <TrendingDown className="w-3 h-3" />}
                {isPositive && <TrendingUp className="w-3 h-3" />}
                {!isNegative && !isPositive && <Minus className="w-3 h-3" />}
                {severityLabel}
              </div>
              
              {/* Title - Use source name or event code as title */}
              <h2 className="text-lg font-semibold text-white leading-tight">
                {selectedEvent.source_name || `Event ${selectedEvent.event_code}`}
              </h2>
            </div>
            
            <button
              onClick={closePanel}
              className="p-2 rounded-lg hover:bg-white/10 transition-colors text-slate-400 hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
          
          {/* Meta Info */}
          <div className="flex items-center gap-4 mt-4 text-sm text-slate-400">
            <div className="flex items-center gap-1.5">
              <Clock className="w-4 h-4" />
              <span className="font-mono">{formattedDate}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <MapPin className="w-4 h-4" />
              <span>{selectedEvent.location?.full_name || 'Unknown Location'}</span>
            </div>
          </div>
        </div>
        
        {/* Body */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          {/* Goldstein Scale */}
          <div className="bg-slate-800/50 rounded-lg p-4 border border-white/5">
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">
              Goldstein Scale
            </div>
            <div className="flex items-center gap-3">
              <span 
                className="text-3xl font-mono font-bold"
                style={{ color: severityColor }}
              >
                {selectedEvent.goldstein_scale > 0 ? '+' : ''}{selectedEvent.goldstein_scale}
              </span>
              <div className="flex-1 h-2 bg-slate-700 rounded-full overflow-hidden">
                <div 
                  className="h-full transition-all duration-500"
                  style={{ 
                    width: `${((selectedEvent.goldstein_scale + 10) / 20) * 100}%`,
                    backgroundColor: severityColor,
                    boxShadow: `0 0 10px ${severityColor}`
                  }}
                />
              </div>
            </div>
          </div>
          
          {/* Mentions */}
          <div className="bg-slate-800/50 rounded-lg p-4 border border-white/5">
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">
              Media Mentions
            </div>
            <div className="font-mono text-2xl text-white">
              {selectedEvent.num_mentions.toLocaleString()}
            </div>
          </div>
          
          {/* Summary */}
          <div>
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">
              Event Details
            </div>
            <p className="text-slate-300 leading-relaxed text-sm">
              Event Code: {selectedEvent.event_code}
              {selectedEvent.event_base_code && ` (Base: ${selectedEvent.event_base_code})`}
              {selectedEvent.event_root_code && ` (Root: ${selectedEvent.event_root_code})`}
              <br /><br />
              Quad Class: {selectedEvent.quad_class || 'N/A'}
              <br />
              Actors: {selectedEvent.actor1?.name || selectedEvent.actor1?.country_code || 'Unknown'} 
              {selectedEvent.actor2 && ` vs ${selectedEvent.actor2.name || selectedEvent.actor2.country_code}`}
              <br />
              Sources: {selectedEvent.num_sources} | Articles: {selectedEvent.num_articles}
            </p>
          </div>
          
          {/* Coordinates */}
          <div className="bg-slate-800/50 rounded-lg p-4 border border-white/5">
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-2">
              Coordinates
            </div>
            <div className="font-mono text-sm text-slate-300">
              {selectedEvent.location.lat.toFixed(4)}°N, {selectedEvent.location.lon.toFixed(4)}°E
            </div>
          </div>
          
          {/* Related Tickers */}
          <div>
            <div className="text-xs text-slate-500 uppercase tracking-wider mb-3">
              Related Tickers
            </div>
            <div className="flex flex-wrap gap-2">
              {relatedTickers.map((ticker) => (
                <span
                  key={ticker}
                  className="px-3 py-1.5 bg-slate-800 border border-white/10 rounded text-xs font-mono text-slate-300 hover:bg-slate-700 hover:border-white/20 transition-colors cursor-pointer"
                >
                  ${ticker}
                </span>
              ))}
            </div>
          </div>
        </div>
        
        {/* Footer */}
        <div className="p-6 border-t border-white/10">
          <a
            href={selectedEvent.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center justify-center gap-2 w-full py-3 bg-white/5 hover:bg-white/10 border border-white/10 hover:border-white/20 rounded-lg text-sm text-white transition-all"
          >
            <ExternalLink className="w-4 h-4" />
            View Original Source
          </a>
        </div>
      </div>
    </div>
  );
}
