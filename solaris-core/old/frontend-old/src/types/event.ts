export type EventSeverity = 'low' | 'medium' | 'high' | 'critical';
export type EventStatus = 'active' | 'resolved' | 'pending';
export type EventCategory = 
  | 'conflict' 
  | 'diplomatic' 
  | 'economic' 
  | 'environmental' 
  | 'health' 
  | 'political' 
  | 'social' 
  | 'technological';

export interface Event {
  id: number;
  event_id: string;
  title: string;
  description: string | null;
  summary: string | null;
  location: string | null;
  country: string | null;
  region: string | null;
  latitude: number | null;
  longitude: number | null;
  severity: EventSeverity;
  category: EventCategory | null;
  status: EventStatus;
  source: string | null;
  source_url: string | null;
  event_date: string;
  created_at: string;
  updated_at: string;
  impact_score: number | null;
  affected_population: number | null;
  goldstein_scale: number | null;
  tone: number | null;
}

export interface EventFilters {
  severity?: EventSeverity;
  category?: EventCategory;
  status?: EventStatus;
  country?: string;
  region?: string;
  start_date?: string;
  end_date?: string;
  min_impact_score?: number;
  max_impact_score?: number;
  search?: string;
  bbox?: string; // Format: "minLon,minLat,maxLon,maxLat"
}

export interface EventListResponse {
  items: Event[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface EventStats {
  total_events: number;
  active_alerts: number;
  high_impact_events: number;
  last_update: string;
  trend?: {
    direction: 'up' | 'down' | 'stable';
    percentage: number;
  };
}

export interface HealthStatus {
  status: 'healthy' | 'degraded' | 'unhealthy';
  version: string;
  timestamp: string;
  services: {
    database: 'connected' | 'disconnected';
    cache: 'connected' | 'disconnected';
    bigquery: 'connected' | 'disconnected';
  };
}
