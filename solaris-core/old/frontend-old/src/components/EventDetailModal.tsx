import { format } from 'date-fns';
import { X, MapPin, Clock, ExternalLink, TrendingUp, Globe, AlertTriangle, Zap, Activity } from 'lucide-react';
import { Event } from '../types/event';

interface EventDetailModalProps {
  event: Event;
  onClose: () => void;
}

const severityConfig = {
  critical: { color: 'bg-red-500/20 text-red-400 border-red-500/30', icon: AlertTriangle, label: 'Critical' },
  high: { color: 'bg-orange-500/20 text-orange-400 border-orange-500/30', icon: Zap, label: 'High' },
  medium: { color: 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30', icon: Activity, label: 'Medium' },
  low: { color: 'bg-blue-500/20 text-blue-400 border-blue-500/30', icon: Globe, label: 'Low' }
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

export function EventDetailModal({ event, onClose }: EventDetailModalProps) {
  const config = severityConfig[event.severity];
  const Icon = config.icon;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/70 backdrop-blur-sm"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto bg-[#0f0f16] border border-white/10 rounded-2xl shadow-2xl">
        {/* Header */}
        <div className="sticky top-0 bg-[#0f0f16]/95 backdrop-blur-md border-b border-white/5 p-6">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-start gap-4">
              <div className={`p-3 rounded-xl ${config.color}`}>
                <Icon size={28} />
              </div>
              <div>
                <h2 className="text-xl font-bold">{event.title}</h2>
                <div className="flex items-center gap-3 mt-2">
                  <span className={`px-3 py-1 rounded-lg text-sm border ${config.color}`}>
                    {config.label}
                  </span>
                  {event.category && (
                    <span className="px-3 py-1 rounded-lg text-sm bg-white/5 text-gray-300">
                      {categoryLabels[event.category] || event.category}
                    </span>
                  )}
                  <span className={`px-3 py-1 rounded-lg text-sm ${
                    event.status === 'active' ? 'bg-emerald-500/20 text-emerald-400' :
                    event.status === 'resolved' ? 'bg-gray-500/20 text-gray-400' :
                    'bg-amber-500/20 text-amber-400'
                  }`}>
                    {event.status.charAt(0).toUpperCase() + event.status.slice(1)}
                  </span>
                </div>
              </div>
            </div>
            <button 
              onClick={onClose}
              className="p-2 hover:bg-white/5 rounded-lg transition-colors"
            >
              <X size={24} />
            </button>
          </div>
        </div>
        
        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Description */}
          {event.description && (
            <div>
              <h3 className="text-sm font-medium text-gray-400 mb-2">Description</h3>
              <p className="text-gray-300 leading-relaxed">{event.description}</p>
            </div>
          )}
          
          {event.summary && (
            <div>
              <h3 className="text-sm font-medium text-gray-400 mb-2">Summary</h3>
              <p className="text-gray-300 leading-relaxed">{event.summary}</p>
            </div>
          )}
          
          {/* Details Grid */}
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 bg-white/5 rounded-xl">
              <div className="flex items-center gap-2 text-gray-400 mb-1">
                <MapPin size={16} />
                <span className="text-sm">Location</span>
              </div>
              <p className="font-medium">{event.location || 'Unknown'}</p>
              {event.country && <p className="text-sm text-gray-500">{event.country}</p>}
              {event.region && <p className="text-sm text-gray-500">{event.region}</p>}
            </div>
            
            <div className="p-4 bg-white/5 rounded-xl">
              <div className="flex items-center gap-2 text-gray-400 mb-1">
                <Clock size={16} />
                <span className="text-sm">Event Date</span>
              </div>
              <p className="font-medium">
                {format(new Date(event.event_date), 'MMMM d, yyyy')}
              </p>
              <p className="text-sm text-gray-500">
                {format(new Date(event.event_date), 'HH:mm:ss')} UTC
              </p>
            </div>
            
            {event.impact_score !== null && (
              <div className="p-4 bg-white/5 rounded-xl">
                <div className="flex items-center gap-2 text-gray-400 mb-1">
                  <TrendingUp size={16} />
                  <span className="text-sm">Impact Score</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex-1 h-2 bg-white/10 rounded-full overflow-hidden">
                    <div 
                      className="h-full bg-gradient-to-r from-cyan-500 to-blue-500 rounded-full"
                      style={{ width: `${Math.min(event.impact_score * 10, 100)}%` }}
                    />
                  </div>
                  <span className="font-medium text-cyan-400">{event.impact_score.toFixed(1)}</span>
                </div>
              </div>
            )}
            
            {event.affected_population !== null && (
              <div className="p-4 bg-white/5 rounded-xl">
                <div className="flex items-center gap-2 text-gray-400 mb-1">
                  <Globe size={16} />
                  <span className="text-sm">Affected Population</span>
                </div>
                <p className="font-medium">
                  {event.affected_population.toLocaleString()}
                </p>
              </div>
            )}
          </div>
          
          {/* GDELT Metrics */}
          {(event.goldstein_scale !== null || event.tone !== null) && (
            <div className="p-4 bg-white/5 rounded-xl">
              <h3 className="text-sm font-medium text-gray-400 mb-3">GDELT Analysis</h3>
              <div className="grid grid-cols-2 gap-4">
                {event.goldstein_scale !== null && (
                  <div>
                    <span className="text-xs text-gray-500">Goldstein Scale</span>
                    <p className={`font-medium ${
                      event.goldstein_scale > 0 ? 'text-emerald-400' : 'text-red-400'
                    }`}>
                      {event.goldstein_scale > 0 ? '+' : ''}{event.goldstein_scale.toFixed(2)}
                    </p>
                  </div>
                )}
                {event.tone !== null && (
                  <div>
                    <span className="text-xs text-gray-500">Tone</span>
                    <p className={`font-medium ${
                      event.tone > 0 ? 'text-emerald-400' : 'text-red-400'
                    }`}>
                      {event.tone > 0 ? '+' : ''}{event.tone.toFixed(2)}
                    </p>
                  </div>
                )}
              </div>
            </div>
          )}
          
          {/* Source */}
          {event.source && (
            <div className="p-4 bg-white/5 rounded-xl">
              <h3 className="text-sm font-medium text-gray-400 mb-2">Source</h3>
              <div className="flex items-center gap-2">
                <span className="text-gray-300">{event.source}</span>
                {event.source_url && (
                  <a 
                    href={event.source_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="p-1 hover:bg-white/10 rounded transition-colors text-cyan-400"
                  >
                    <ExternalLink size={16} />
                  </a>
                )}
              </div>
            </div>
          )}
          
          {/* Metadata */}
          <div className="pt-4 border-t border-white/5 text-xs text-gray-500">
            <div className="flex items-center justify-between">
              <span>Event ID: {event.event_id}</span>
              <div className="flex items-center gap-4">
                <span>Created: {format(new Date(event.created_at), 'MMM d, yyyy HH:mm')}</span>
                <span>Updated: {format(new Date(event.updated_at), 'MMM d, yyyy HH:mm')}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
