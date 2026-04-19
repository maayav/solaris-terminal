import { format } from 'date-fns';
import { 
  AlertTriangle, 
  MapPin, 
  Clock, 
  TrendingUp,
  Globe,
  Zap,
  Activity
} from 'lucide-react';
import { Event } from '../types/event';

interface EventCardProps {
  event: Event;
  compact?: boolean;
  onClick?: () => void;
}

const severityConfig = {
  critical: {
    color: 'bg-red-500/20 text-red-400 border-red-500/30',
    icon: AlertTriangle,
    label: 'Critical'
  },
  high: {
    color: 'bg-orange-500/20 text-orange-400 border-orange-500/30',
    icon: Zap,
    label: 'High'
  },
  medium: {
    color: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30',
    icon: Activity,
    label: 'Medium'
  },
  low: {
    color: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
    icon: Globe,
    label: 'Low'
  }
};

const categoryLabels: Record<string, string> = {
  conflict: 'Conflict',
  diplomatic: 'Diplomatic',
  economic: 'Economic',
  environmental: 'Environmental',
  health: 'Health',
  political: 'Political',
  social: 'Social',
  technological: 'Technological'
};

export function EventCard({ event, compact = false, onClick }: EventCardProps) {
  const config = severityConfig[event.severity];
  const Icon = config.icon;

  if (compact) {
    return (
      <div 
        onClick={onClick}
        className="p-3 rounded-lg bg-white/5 hover:bg-white/10 border border-white/5 hover:border-white/10 transition-all cursor-pointer group"
      >
        <div className="flex items-start gap-3">
          <div className={`p-2 rounded-lg ${config.color}`}>
            <Icon size={16} />
          </div>
          <div className="flex-1 min-w-0">
            <h4 className="font-medium text-sm truncate group-hover:text-cyan-400 transition-colors">
              {event.title}
            </h4>
            <div className="flex items-center gap-2 mt-1 text-xs text-gray-500">
              <MapPin size={12} />
              <span className="truncate">{event.location || event.country || 'Unknown'}</span>
            </div>
            <div className="flex items-center justify-between mt-2">
              <span className={`text-xs px-2 py-0.5 rounded border ${config.color}`}>
                {config.label}
              </span>
              <span className="text-xs text-gray-500">
                {format(new Date(event.event_date), 'MMM d, HH:mm')}
              </span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div 
      onClick={onClick}
      className="p-4 rounded-xl bg-white/5 hover:bg-white/10 border border-white/5 hover:border-white/10 transition-all cursor-pointer group"
    >
      <div className="flex items-start gap-4">
        <div className={`p-3 rounded-xl ${config.color}`}>
          <Icon size={24} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-4">
            <h3 className="font-semibold text-lg group-hover:text-cyan-400 transition-colors">
              {event.title}
            </h3>
            <span className={`text-xs px-2 py-1 rounded-lg border whitespace-nowrap ${config.color}`}>
              {config.label}
            </span>
          </div>
          
          {event.description && (
            <p className="text-gray-400 text-sm mt-2 line-clamp-2">
              {event.description}
            </p>
          )}
          
          <div className="flex flex-wrap items-center gap-4 mt-3 text-sm text-gray-500">
            <div className="flex items-center gap-1.5">
              <MapPin size={14} />
              <span>{event.location || event.country || 'Unknown location'}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <Clock size={14} />
              <span>{format(new Date(event.event_date), 'MMM d, yyyy HH:mm')}</span>
            </div>
            {event.category && (
              <span className="px-2 py-0.5 bg-white/5 rounded text-xs">
                {categoryLabels[event.category] || event.category}
              </span>
            )}
          </div>

          {event.impact_score && (
            <div className="flex items-center gap-2 mt-3">
              <TrendingUp size={14} className="text-cyan-400" />
              <div className="flex-1 h-1.5 bg-white/10 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full"
                  style={{ width: `${Math.min(event.impact_score * 10, 100)}%` }}
                />
              </div>
              <span className="text-xs text-cyan-400">{event.impact_score.toFixed(1)}</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
