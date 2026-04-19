// Event Feed Panel - Scrollable list of recent events
import { ChevronRight, ChevronLeft, MapPin, Zap } from 'lucide-react';
import { useEventStore } from '@/store/eventStore';
import { 
  getRelativeTime, 
  getSeverityLevel, 
  getEventTypeName,
  hasValidCoordinates 
} from '@/utils/eventHelpers';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import type { GdeltEvent } from '@/types/event';

interface EventFeedItemProps {
  event: GdeltEvent;
  isSelected: boolean;
  onClick: () => void;
}

function EventFeedItem({ event, isSelected, onClick }: EventFeedItemProps) {
  const severity = getSeverityLevel(event.goldstein_scale);

  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full text-left p-3 border-b border-terminal-border/50 hover:bg-accent/50 transition-colors",
        isSelected && "bg-accent/70"
      )}
    >
      <div className="flex items-start gap-2">
        {/* Severity indicator */}
        <div className={cn(
          "w-2 h-2 rounded-full mt-1.5 flex-shrink-0",
          severity === 'critical' && "bg-severity-critical",
          severity === 'warning' && "bg-severity-warning",
          severity === 'neutral' && "bg-severity-neutral",
          severity === 'positive' && "bg-severity-positive"
        )} />

        <div className="flex-1 min-w-0">
          {/* Event type and time */}
          <div className="flex items-center justify-between gap-2 mb-1">
            <span className="text-xs font-medium truncate">
              {getEventTypeName(event.event_code)}
            </span>
            <span className="text-2xs text-muted-foreground flex-shrink-0">
              {getRelativeTime(event.date)}
            </span>
          </div>

          {/* Location */}
          {event.location && (
            <div className="flex items-center gap-1 text-2xs text-muted-foreground">
              <MapPin className="h-3 w-3" />
              <span className="truncate">{event.location.full_name}</span>
            </div>
          )}

          {/* Actors if present */}
          {(event.actor1 || event.actor2) && (
            <div className="text-2xs text-terminal-dim mt-1 truncate">
              {event.actor1?.country_code}
              {event.actor1 && event.actor2 && ' → '}
              {event.actor2?.country_code}
            </div>
          )}
        </div>
      </div>
    </button>
  );
}

interface EventFeedProps {
  events: GdeltEvent[];
}

export function EventFeed({ events }: EventFeedProps) {
  const { selectedEvent, setSelectedEvent, isEventFeedOpen, toggleEventFeed } = useEventStore();

  // Only show events with valid coordinates
  const displayEvents = events.filter(hasValidCoordinates);

  return (
    <div className={cn(
      "fixed left-0 top-12 bottom-0 bg-card border-r border-terminal-border z-40 flex flex-col transition-all duration-300",
      isEventFeedOpen ? "w-72" : "w-0"
    )}>
      {/* Toggle button */}
      <Button
        variant="ghost"
        size="sm"
        onClick={() => toggleEventFeed()}
        className={cn(
          "absolute -right-8 top-4 h-8 w-8 p-0 bg-card border border-terminal-border rounded-r hover:bg-accent z-50",
          !isEventFeedOpen && "rounded-l"
        )}
      >
        {isEventFeedOpen ? <ChevronLeft className="h-4 w-4" /> : <ChevronRight className="h-4 w-4" />}
      </Button>

      {isEventFeedOpen && (
        <>
          {/* Header */}
          <div className="terminal-header flex-shrink-0">
            <div className="flex items-center gap-2">
              <Zap className="h-3.5 w-3.5 text-primary" />
              <span className="terminal-title">Live Events</span>
            </div>
            <span className="text-2xs text-muted-foreground">{displayEvents.length}</span>
          </div>

          {/* Event list */}
          <div className="flex-1 overflow-y-auto">
            {displayEvents.length === 0 ? (
              <div className="p-4 text-center text-sm text-muted-foreground">
                No events found
              </div>
            ) : (
              displayEvents.map((event) => (
                <EventFeedItem
                  key={event.id}
                  event={event}
                  isSelected={selectedEvent?.id === event.id}
                  onClick={() => setSelectedEvent(event)}
                />
              ))
            )}
          </div>

          {/* Footer */}
          <div className="flex-shrink-0 border-t border-terminal-border p-2">
            <p className="text-2xs text-muted-foreground text-center">
              Auto-refresh: 60s
            </p>
          </div>
        </>
      )}
    </div>
  );
}

export default EventFeed;
