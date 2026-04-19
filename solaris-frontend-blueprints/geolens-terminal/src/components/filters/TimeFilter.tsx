// Time Filter Component
import { Clock } from 'lucide-react';
import { useEventStore } from '@/store/eventStore';
import { cn } from '@/lib/utils';
import type { TimeRange } from '@/types/event';

const TIME_OPTIONS: { value: TimeRange; label: string }[] = [
  { value: '24h', label: '24H' },
  { value: '3d', label: '3D' },
  { value: '7d', label: '7D' },
];

export function TimeFilter() {
  const { timeRange, setTimeRange } = useEventStore();

  return (
    <div className="flex items-center gap-1">
      <Clock className="h-3.5 w-3.5 text-muted-foreground mr-1" />
      <div className="flex items-center bg-secondary/50 rounded-sm overflow-hidden border border-terminal-border">
        {TIME_OPTIONS.map((option) => (
          <button
            key={option.value}
            onClick={() => setTimeRange(option.value)}
            className={cn(
              "px-3 py-1.5 text-xs font-medium transition-colors",
              timeRange === option.value
                ? "bg-primary text-primary-foreground"
                : "text-muted-foreground hover:text-foreground hover:bg-accent"
            )}
          >
            {option.label}
          </button>
        ))}
      </div>
    </div>
  );
}

export default TimeFilter;
