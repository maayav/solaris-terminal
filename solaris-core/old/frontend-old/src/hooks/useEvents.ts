import { useState, useEffect, useCallback } from 'react';
import { Event, EventFilters, EventListResponse, EventStats } from '../types/event';
import { apiClient } from '../lib/api';

interface UseEventsReturn {
  events: Event[];
  loading: boolean;
  error: string | null;
  refresh: () => void;
  stats: EventStats | null;
}

export function useEvents(filters: EventFilters = {}): UseEventsReturn {
  const [events, setEvents] = useState<Event[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState<EventStats | null>(null);

  const fetchEvents = useCallback(async () => {
    setLoading(true);
    setError(null);
    
    try {
      const params = new URLSearchParams();
      
      if (filters.severity) params.append('severity', filters.severity);
      if (filters.category) params.append('category', filters.category);
      if (filters.status) params.append('status', filters.status);
      if (filters.country) params.append('country', filters.country);
      if (filters.region) params.append('region', filters.region);
      if (filters.start_date) params.append('start_date', filters.start_date);
      if (filters.end_date) params.append('end_date', filters.end_date);
      if (filters.min_impact_score) params.append('min_impact_score', filters.min_impact_score.toString());
      if (filters.max_impact_score) params.append('max_impact_score', filters.max_impact_score.toString());
      if (filters.search) params.append('search', filters.search);
      if (filters.bbox) params.append('bbox', filters.bbox);
      
      params.append('page_size', '100');
      
      const response = await apiClient.get<EventListResponse>(`/events?${params.toString()}`);
      setEvents(response.items);
      
      // Calculate stats
      const now = new Date();
      const activeAlerts = response.items.filter(e => e.status === 'active' && ['high', 'critical'].includes(e.severity)).length;
      const highImpact = response.items.filter(e => e.impact_score && e.impact_score >= 7).length;
      
      setStats({
        total_events: response.total,
        active_alerts: activeAlerts,
        high_impact_events: highImpact,
        last_update: now.toISOString(),
        trend: {
          direction: 'stable',
          percentage: 0
        }
      });
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch events');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    fetchEvents();
  }, [fetchEvents]);

  return {
    events,
    loading,
    error,
    refresh: fetchEvents,
    stats
  };
}
