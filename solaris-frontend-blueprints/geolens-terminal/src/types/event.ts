// GDELT Event data types for Solaris Terminal

export interface Actor {
  code: string;
  name: string;
  country_code: string;
}

export interface EventLocation {
  full_name: string;
  country_code: string;
  adm1_code: string;
  lat: number;
  lon: number;
  geo_type: string;
}

export interface GdeltEvent {
  // Core identification
  id: number;
  date: string;
  
  // Event classification
  event_code: string;
  event_base_code: string;
  event_root_code: string;
  quad_class: number;
  
  // Event metrics
  goldstein_scale: number;
  avg_tone: number;
  num_mentions: number;
  num_sources: number;
  num_articles: number;
  
  // Actors
  actor1?: Actor;
  actor2?: Actor;
  
  // Location
  location?: EventLocation;
  
  // Source information
  source_url: string;
  source_name: string;
  
  // Metadata
  datetime_added: string;
  created_at: string;
  updated_at: string;
}

export interface EventsResponse {
  items: GdeltEvent[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface EventFilters {
  page?: number;
  page_size?: number;
  start_date?: string;
  end_date?: string;
  country_code?: string;
  event_code?: string;
  quad_class?: number;
  min_goldstein?: number;
  max_goldstein?: number;
  actor1_country?: string;
  actor2_country?: string;
  sort_by?: 'date' | 'goldstein' | 'mentions';
  sort_order?: 'asc' | 'desc';
}

export interface BoundingBox {
  minLat: number;
  maxLat: number;
  minLon: number;
  maxLon: number;
}

export type TimeRange = '24h' | '3d' | '7d' | 'custom';

export type Region = 'global' | 'north-america' | 'emea' | 'apac' | 'latam';

export type SeverityLevel = 'critical' | 'warning' | 'neutral' | 'positive';

export interface RegionBounds {
  name: string;
  bounds: BoundingBox;
  countries?: string[];
}
