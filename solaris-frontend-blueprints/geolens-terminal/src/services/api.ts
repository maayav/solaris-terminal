// Solaris Terminal API Service
import type { GdeltEvent, EventsResponse, EventFilters, BoundingBox } from '@/types/event';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
    this.name = 'ApiError';
  }
}

async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    throw new ApiError(response.status, `API Error: ${response.statusText}`);
  }

  return response.json();
}

function buildQueryString(params: Record<string, string | number | undefined>): string {
  const searchParams = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      searchParams.append(key, String(value));
    }
  });
  return searchParams.toString();
}

export const api = {
  // Get paginated event list with filters
  async getEvents(filters?: EventFilters): Promise<EventsResponse> {
    const query = filters ? buildQueryString(filters as Record<string, string | number | undefined>) : '';
    return fetchApi<EventsResponse>(`/events${query ? `?${query}` : ''}`);
  },

  // Get latest events
  async getLatestEvents(limit: number = 50): Promise<GdeltEvent[]> {
    return fetchApi<GdeltEvent[]>(`/events/latest?limit=${limit}`);
  },

  // Get single event by ID
  async getEventById(id: number): Promise<GdeltEvent> {
    return fetchApi<GdeltEvent>(`/events/${id}`);
  },

  // Geographic bounding box search
  async searchByBoundingBox(bbox: BoundingBox, limit: number = 100): Promise<GdeltEvent[]> {
    const query = buildQueryString({
      min_lat: bbox.minLat,
      max_lat: bbox.maxLat,
      min_lon: bbox.minLon,
      max_lon: bbox.maxLon,
      limit,
    });
    return fetchApi<GdeltEvent[]>(`/events/bbox/search?${query}`);
  },

  // Health check
  async healthCheck(): Promise<{ status: string }> {
    const response = await fetch('/health');
    return response.json();
  },

  // Get market data (placeholder)
  async getMarketData(): Promise<{ quotes: unknown[] }> {
    return fetchApi<{ quotes: unknown[] }>('/market');
  },
};

export { ApiError };
export default api;
