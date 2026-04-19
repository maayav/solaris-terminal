// Map Legend Component
import { useState } from 'react';
import { Info, ChevronDown, ChevronUp } from 'lucide-react';
import { cn } from '@/lib/utils';

export function MapLegend() {
  const [isExpanded, setIsExpanded] = useState(true);

  return (
    <div className="absolute bottom-4 right-4 z-[1000]">
      <div className="terminal-panel overflow-hidden">
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="terminal-header w-full cursor-pointer hover:bg-accent/50 transition-colors"
        >
          <div className="flex items-center gap-1.5">
            <Info className="h-3 w-3 text-muted-foreground" />
            <span className="terminal-title">Legend</span>
          </div>
          {isExpanded ? (
            <ChevronDown className="h-3.5 w-3.5 text-muted-foreground" />
          ) : (
            <ChevronUp className="h-3.5 w-3.5 text-muted-foreground" />
          )}
        </button>

        {isExpanded && (
          <div className="p-3 space-y-3">
            {/* Severity Colors */}
            <div>
              <p className="text-2xs text-muted-foreground uppercase mb-2">Severity (Goldstein)</p>
              <div className="space-y-1.5">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-severity-critical" />
                  <span className="text-xs">Critical (&lt; -5)</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-severity-warning" />
                  <span className="text-xs">Warning (-5 to 0)</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-severity-neutral" />
                  <span className="text-xs">Neutral (0 to +5)</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full bg-severity-positive" />
                  <span className="text-xs">Positive (&gt; +5)</span>
                </div>
              </div>
            </div>

            {/* Marker Size */}
            <div className="border-t border-terminal-border pt-3">
              <p className="text-2xs text-muted-foreground uppercase mb-2">Marker Size</p>
              <div className="flex items-center gap-3">
                <div className="flex items-center gap-1.5">
                  <div className="w-2 h-2 rounded-full bg-primary/60" />
                  <span className="text-2xs text-muted-foreground">Low</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-3 h-3 rounded-full bg-primary/70" />
                  <span className="text-2xs text-muted-foreground">Med</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <div className="w-4 h-4 rounded-full bg-primary/80" />
                  <span className="text-2xs text-muted-foreground">High</span>
                </div>
              </div>
              <p className="text-2xs text-muted-foreground mt-1">Based on mentions</p>
            </div>

            {/* Event Categories */}
            <div className="border-t border-terminal-border pt-3">
              <p className="text-2xs text-muted-foreground uppercase mb-2">Categories</p>
              <div className="grid grid-cols-2 gap-1 text-2xs">
                <span>🤝 Verbal Coop.</span>
                <span>📦 Material Coop.</span>
                <span>⚡ Verbal Conflict</span>
                <span>⚔️ Material Conflict</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default MapLegend;
