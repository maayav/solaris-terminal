// Event Detail Panel - Slide-out panel showing full event information
import { X, ExternalLink, MapPin, Clock, Users, TrendingUp, MessageCircle, Newspaper } from 'lucide-react';
import { useEventStore } from '@/store/eventStore';
import { 
  formatEventDate, 
  getSeverityLevel, 
  getSeverityLabel, 
  getEventTypeName, 
  getQuadClassName,
  QUAD_CLASS_ICONS 
} from '@/utils/eventHelpers';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export function EventDetailPanel() {
  const { selectedEvent, isDetailPanelOpen, toggleDetailPanel } = useEventStore();

  if (!isDetailPanelOpen || !selectedEvent) {
    return null;
  }

  const severity = getSeverityLevel(selectedEvent.goldstein_scale);
  const severityLabel = getSeverityLabel(selectedEvent.goldstein_scale);

  return (
    <div className="fixed right-0 top-12 bottom-6 w-96 bg-card border-l border-terminal-border z-[150] animate-slide-in-right flex flex-col shadow-2xl">
      {/* Header */}
      <div className="terminal-header flex-shrink-0">
        <span className="terminal-title">Event Details</span>
        <Button 
          variant="ghost" 
          size="sm" 
          onClick={() => toggleDetailPanel(false)}
          className="h-6 w-6 p-0 hover:bg-muted"
        >
          <X className="h-4 w-4" />
        </Button>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Severity Badge */}
        <div className={cn(
          "inline-flex items-center gap-2 px-3 py-1.5 rounded border text-xs font-medium",
          severity === 'critical' && "severity-critical",
          severity === 'warning' && "severity-warning", 
          severity === 'neutral' && "severity-neutral",
          severity === 'positive' && "severity-positive"
        )}>
          <span className="text-lg">{QUAD_CLASS_ICONS[selectedEvent.quad_class] || '📌'}</span>
          <span>{severityLabel} ({selectedEvent.goldstein_scale.toFixed(1)})</span>
        </div>

        {/* Date & Location */}
        <div className="space-y-3">
          <div className="flex items-start gap-3">
            <Clock className="h-4 w-4 text-muted-foreground mt-0.5 flex-shrink-0" />
            <div>
              <p className="data-label">Date</p>
              <p className="data-value">{formatEventDate(selectedEvent.date)}</p>
            </div>
          </div>

          {selectedEvent.location && (
            <div className="flex items-start gap-3">
              <MapPin className="h-4 w-4 text-muted-foreground mt-0.5 flex-shrink-0" />
              <div>
                <p className="data-label">Location</p>
                <p className="data-value">{selectedEvent.location.full_name}</p>
                <p className="text-xs text-muted-foreground mt-0.5">
                  {selectedEvent.location.lat.toFixed(4)}, {selectedEvent.location.lon.toFixed(4)}
                </p>
              </div>
            </div>
          )}
        </div>

        {/* Divider */}
        <div className="border-t border-terminal-border" />

        {/* Event Classification */}
        <div className="space-y-3">
          <div>
            <p className="data-label">Event Type</p>
            <p className="data-value">{getEventTypeName(selectedEvent.event_code)}</p>
            <p className="text-xs text-muted-foreground">Code: {selectedEvent.event_code}</p>
          </div>

          <div>
            <p className="data-label">Category</p>
            <p className="data-value flex items-center gap-2">
              <span>{QUAD_CLASS_ICONS[selectedEvent.quad_class]}</span>
              <span>{getQuadClassName(selectedEvent.quad_class)}</span>
            </p>
          </div>
        </div>

        {/* Divider */}
        <div className="border-t border-terminal-border" />

        {/* Metrics */}
        <div>
          <p className="data-label mb-2">Metrics</p>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-secondary/50 rounded px-3 py-2">
              <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                <TrendingUp className="h-3 w-3" />
                <span className="text-2xs uppercase">Sentiment</span>
              </div>
              <p className={cn(
                "text-sm font-medium",
                selectedEvent.avg_tone > 0 ? "text-severity-positive" : 
                selectedEvent.avg_tone < 0 ? "text-severity-warning" : "text-foreground"
              )}>
                {selectedEvent.avg_tone > 0 ? '+' : ''}{selectedEvent.avg_tone.toFixed(2)}
              </p>
            </div>

            <div className="bg-secondary/50 rounded px-3 py-2">
              <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                <MessageCircle className="h-3 w-3" />
                <span className="text-2xs uppercase">Mentions</span>
              </div>
              <p className="text-sm font-medium">{selectedEvent.num_mentions}</p>
            </div>

            <div className="bg-secondary/50 rounded px-3 py-2">
              <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                <Users className="h-3 w-3" />
                <span className="text-2xs uppercase">Sources</span>
              </div>
              <p className="text-sm font-medium">{selectedEvent.num_sources}</p>
            </div>

            <div className="bg-secondary/50 rounded px-3 py-2">
              <div className="flex items-center gap-1.5 text-muted-foreground mb-1">
                <Newspaper className="h-3 w-3" />
                <span className="text-2xs uppercase">Articles</span>
              </div>
              <p className="text-sm font-medium">{selectedEvent.num_articles}</p>
            </div>
          </div>
        </div>

        {/* Divider */}
        <div className="border-t border-terminal-border" />

        {/* Actors */}
        <div>
          <p className="data-label mb-2">Actors</p>
          <div className="space-y-2">
            <div className="bg-secondary/30 rounded px-3 py-2">
              <p className="text-2xs text-muted-foreground uppercase mb-1">Actor 1</p>
              {selectedEvent.actor1 ? (
                <p className="text-sm">
                  <span className="font-medium">{selectedEvent.actor1.name || selectedEvent.actor1.code}</span>
                  {selectedEvent.actor1.country_code && (
                    <span className="text-muted-foreground ml-2">({selectedEvent.actor1.country_code})</span>
                  )}
                </p>
              ) : (
                <p className="text-sm text-muted-foreground">Unknown</p>
              )}
            </div>

            <div className="bg-secondary/30 rounded px-3 py-2">
              <p className="text-2xs text-muted-foreground uppercase mb-1">Actor 2</p>
              {selectedEvent.actor2 ? (
                <p className="text-sm">
                  <span className="font-medium">{selectedEvent.actor2.name || selectedEvent.actor2.code}</span>
                  {selectedEvent.actor2.country_code && (
                    <span className="text-muted-foreground ml-2">({selectedEvent.actor2.country_code})</span>
                  )}
                </p>
              ) : (
                <p className="text-sm text-muted-foreground">Unknown</p>
              )}
            </div>
          </div>
        </div>

        {/* Source Link */}
        {selectedEvent.source_url && (
          <>
            <div className="border-t border-terminal-border" />
            <div>
              <p className="data-label mb-2">Source</p>
              <a
                href={selectedEvent.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center gap-2 text-primary hover:text-primary/80 text-sm transition-colors"
              >
                <span className="truncate">{selectedEvent.source_name || 'View Article'}</span>
                <ExternalLink className="h-3.5 w-3.5 flex-shrink-0" />
              </a>
            </div>
          </>
        )}
      </div>

      {/* Footer */}
      <div className="flex-shrink-0 border-t border-terminal-border p-3">
        <p className="text-2xs text-muted-foreground">
          Event ID: {selectedEvent.id} | Added: {formatEventDate(selectedEvent.datetime_added)}
        </p>
      </div>
    </div>
  );
}

export default EventDetailPanel;
