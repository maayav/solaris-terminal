// Stats Header - Top bar showing key metrics
import { Activity, AlertTriangle, TrendingUp, Zap } from 'lucide-react';
import { calculateEventStats, getSeverityLabel } from '@/utils/eventHelpers';
import { cn } from '@/lib/utils';
import type { GdeltEvent } from '@/types/event';

interface StatsHeaderProps {
  events: GdeltEvent[];
  isLoading?: boolean;
}

export function StatsHeader({ events, isLoading }: StatsHeaderProps) {
  const stats = calculateEventStats(events);

  return (
    <div className="flex items-center gap-4 px-4 h-full">
      {/* Total Events */}
      <div className="flex items-center gap-2">
        <Activity className="h-3.5 w-3.5 text-primary" />
        <div className="flex items-baseline gap-1.5">
          <span className={cn(
            "text-lg font-semibold tabular-nums",
            isLoading && "opacity-50"
          )}>
            {stats.total.toLocaleString()}
          </span>
          <span className="text-2xs text-muted-foreground uppercase">Events</span>
        </div>
      </div>

      <div className="h-4 w-px bg-terminal-border" />

      {/* Severity Breakdown */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-severity-critical" />
          <span className="text-xs tabular-nums text-severity-critical font-medium">
            {stats.bySeverity.critical}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-severity-warning" />
          <span className="text-xs tabular-nums text-severity-warning font-medium">
            {stats.bySeverity.warning}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-severity-neutral" />
          <span className="text-xs tabular-nums text-severity-neutral font-medium">
            {stats.bySeverity.neutral}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-severity-positive" />
          <span className="text-xs tabular-nums text-severity-positive font-medium">
            {stats.bySeverity.positive}
          </span>
        </div>
      </div>

      <div className="h-4 w-px bg-terminal-border" />

      {/* Average Goldstein */}
      <div className="flex items-center gap-2">
        <TrendingUp className={cn(
          "h-3.5 w-3.5",
          stats.avgGoldstein > 0 ? "text-severity-positive" :
          stats.avgGoldstein < -2 ? "text-severity-critical" : "text-muted-foreground"
        )} />
        <div className="flex items-baseline gap-1">
          <span className={cn(
            "text-sm font-medium tabular-nums",
            stats.avgGoldstein > 0 ? "text-severity-positive" :
            stats.avgGoldstein < -2 ? "text-severity-critical" : "text-foreground"
          )}>
            {stats.avgGoldstein > 0 ? '+' : ''}{stats.avgGoldstein.toFixed(1)}
          </span>
          <span className="text-2xs text-muted-foreground">AVG</span>
        </div>
      </div>

      <div className="h-4 w-px bg-terminal-border" />

      {/* Top Countries */}
      {stats.topCountries.length > 0 && (
        <div className="flex items-center gap-2">
          <span className="text-2xs text-muted-foreground uppercase">Top:</span>
          <div className="flex items-center gap-1.5">
            {stats.topCountries.slice(0, 3).map(([country, count]) => (
              <span 
                key={country} 
                className="text-xs px-1.5 py-0.5 bg-secondary/50 rounded text-muted-foreground"
              >
                {country}
                <span className="text-primary ml-1">{count}</span>
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default StatsHeader;
