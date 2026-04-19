/**
 * Event Store - Centralized state management for geopolitical events
 * 
 * Integrates with backend events API and provides reactive updates
 * for the map visualization and event panels.
 */

import React from 'react';
import { create } from 'zustand';
import { subscribeWithSelector } from 'zustand/middleware';
import { useQuery } from '@tanstack/react-query';

import apiClient, { type Event, type EventFilters, type PaginatedEvents } from '@/services/apiClient';

// Types
export type TimeFilter = '24H' | '3D' | '7D';
export type RegionFilter = 'Global' | 'North America' | 'EMEA' | 'APAC' | 'LATAM';

interface EventState {
  // Data
  events: Event[];
  selectedEvent: Event | null;
  paginatedEvents: PaginatedEvents | null;
  
  // Filters
  timeFilter: TimeFilter;
  regionFilter: RegionFilter;
  page: number;
  pageSize: number;
  
  // Geographic bounds (for map-based filtering)
  bounds: {
    minLat: number | null;
    maxLat: number | null;
    minLon: number | null;
    maxLon: number | null;
  } | null;
  
  // UI State
  isPanelOpen: boolean;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  initializeEvents: () => void;
  selectEvent: (event: Event | null) => void;
  setTimeFilter: (filter: TimeFilter) => void;
  setRegionFilter: (filter: RegionFilter) => void;
  setPage: (page: number) => void;
  setPageSize: (size: number) => void;
  setBounds: (bounds: { minLat: number; maxLat: number; minLon: number; maxLon: number } | null) => void;
  openPanel: () => void;
  closePanel: () => void;
  setEvents: (events: Event[]) => void;
  setPaginatedEvents: (data: PaginatedEvents) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  addEvent: (event: Event) => void;
  updateEvent: (event: Event) => void;
  removeEvent: (eventId: number) => void;
  
  // Computed
  filteredEvents: () => Event[];
  getEventById: (id: number) => Event | undefined;
}

// Helper to calculate date from time filter
function getDateFromTimeFilter(filter: TimeFilter): Date {
  const now = new Date();
  const hoursMap: Record<TimeFilter, number> = {
    '24H': 24,
    '3D': 72,
    '7D': 168,
  };
  return new Date(now.getTime() - hoursMap[filter] * 60 * 60 * 1000);
}

// Helper to get region bounds
function getRegionBounds(region: RegionFilter): { minLat: number; maxLat: number; minLon: number; maxLon: number } | null {
  switch (region) {
    case 'North America':
      return { minLat: 15, maxLat: 72, minLon: -170, maxLon: -50 };
    case 'EMEA':
      return { minLat: -35, maxLat: 72, minLon: -25, maxLon: 60 };
    case 'APAC':
      return { minLat: -50, maxLat: 55, minLon: 60, maxLon: 180 };
    case 'LATAM':
      return { minLat: -55, maxLat: 32, minLon: -120, maxLon: -35 };
    default:
      return null;
  }
}

// Create store
export const useEventStore = create<EventState>()(
  subscribeWithSelector((set, get) => ({
    // Initial State
    events: [],
    selectedEvent: null,
    paginatedEvents: null,
    timeFilter: '7D',
    regionFilter: 'Global',
    page: 1,
    pageSize: 100,
    bounds: null,
    isPanelOpen: false,
    isLoading: false,
    error: null,

    // Actions
    initializeEvents: () => {
      // This is handled by the useEvents hook
      get().setLoading(true);
    },

    selectEvent: (event) => {
      set({ selectedEvent: event, isPanelOpen: event !== null });
    },

    setTimeFilter: (filter) => {
      set({ timeFilter: filter, page: 1 });
    },

    setRegionFilter: (filter) => {
      const bounds = getRegionBounds(filter);
      set({ 
        regionFilter: filter, 
        page: 1,
        bounds: bounds ? {
          minLat: bounds.minLat,
          maxLat: bounds.maxLat,
          minLon: bounds.minLon,
          maxLon: bounds.maxLon,
        } : null,
      });
    },

    setPage: (page) => {
      set({ page });
    },

    setPageSize: (size) => {
      set({ pageSize: size, page: 1 });
    },

    setBounds: (bounds) => {
      set({ bounds });
    },

    openPanel: () => {
      set({ isPanelOpen: true });
    },

    closePanel: () => {
      set({ isPanelOpen: false, selectedEvent: null });
    },

    setEvents: (events) => {
      set({ events });
    },

    setPaginatedEvents: (data) => {
      set({ 
        paginatedEvents: data,
        events: data.items,
      });
    },

    setLoading: (loading) => {
      set({ isLoading: loading });
    },

    setError: (error) => {
      set({ error });
    },

    addEvent: (event) => {
      set((state) => ({
        events: [event, ...state.events].slice(0, state.pageSize),
      }));
    },

    updateEvent: (event) => {
      set((state) => ({
        events: state.events.map((e) => (e.id === event.id ? event : e)),
      }));
    },

    removeEvent: (eventId) => {
      set((state) => ({
        events: state.events.filter((e) => e.id !== eventId),
        selectedEvent: state.selectedEvent?.id === eventId ? null : state.selectedEvent,
      }));
    },

    // Computed
    filteredEvents: () => {
      const { events, timeFilter } = get();
      const cutoff = getDateFromTimeFilter(timeFilter);

      return events.filter((event) => {
        const eventDate = new Date(event.date);
        return eventDate >= cutoff;
      });
    },

    getEventById: (id) => {
      return get().events.find((e) => e.id === id);
    },
  }))
);

// React Query Hooks

export function useEvents(externalFilters?: Partial<EventFilters>) {
  // Use individual selectors to prevent unnecessary re-renders
  const timeFilter = useEventStore((state) => state.timeFilter);
  const page = useEventStore((state) => state.page);
  const pageSize = useEventStore((state) => state.pageSize);
  const bounds = useEventStore((state) => state.bounds);
  const setPaginatedEvents = useEventStore((state) => state.setPaginatedEvents);
  const setLoading = useEventStore((state) => state.setLoading);
  const setError = useEventStore((state) => state.setError);

  // Build filters from store state - memoized to prevent infinite loops
  const queryFilters = React.useMemo<EventFilters>(() => {
    const cutoff = getDateFromTimeFilter(timeFilter);
    
    const filters: EventFilters = {
      page,
      page_size: pageSize,
      start_date: cutoff.toISOString(),
      ...externalFilters,
    };

    // Add geographic bounds if set
    if (bounds) {
      filters.min_lat = bounds.minLat ?? undefined;
      filters.max_lat = bounds.maxLat ?? undefined;
      filters.min_lon = bounds.minLon ?? undefined;
      filters.max_lon = bounds.maxLon ?? undefined;
    }
    
    return filters;
  }, [timeFilter, page, pageSize, bounds, externalFilters]);

  return useQuery({
    queryKey: ['events', queryFilters],
    queryFn: async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await apiClient.getEvents(queryFilters);
        setPaginatedEvents(data);
        return data;
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Failed to fetch events';
        setError(message);
        throw error;
      } finally {
        setLoading(false);
      }
    },
    refetchInterval: 60000, // Refetch every minute
  });
}

export function useLatestEvents(limit: number = 100) {
  const { setEvents, setLoading, setError } = useEventStore();

  return useQuery({
    queryKey: ['events', 'latest', limit],
    queryFn: async () => {
      setLoading(true);
      try {
        const data = await apiClient.getLatestEvents(limit);
        setEvents(data);
        return data;
      } catch (error) {
        setError(error instanceof Error ? error.message : 'Failed to fetch latest events');
        throw error;
      } finally {
        setLoading(false);
      }
    },
    refetchInterval: 30000, // Refetch every 30 seconds
  });
}

export function useEventById(id: number | null) {
  const { selectEvent, setLoading, setError } = useEventStore();

  return useQuery({
    queryKey: ['event', id],
    queryFn: async () => {
      if (!id) return null;
      setLoading(true);
      try {
        const data = await apiClient.getEventById(id);
        selectEvent(data);
        return data;
      } catch (error) {
        setError(error instanceof Error ? error.message : 'Failed to fetch event');
        throw error;
      } finally {
        setLoading(false);
      }
    },
    enabled: !!id,
  });
}

// Hook for real-time event updates (WebSocket or polling)
export function useRealtimeEvents(pollInterval: number = 30000) {
  const { addEvent, updateEvent } = useEventStore();
  const { data: latestEvents } = useLatestEvents(10);

  // Compare latest events with current store and update
  useEffect(() => {
    if (latestEvents) {
      const { events } = useEventStore.getState();
      const existingIds = new Set(events.map(e => e.id));

      latestEvents.forEach(event => {
        if (!existingIds.has(event.id)) {
          addEvent(event);
        } else {
          // Check if event has been updated
          const existing = events.find(e => e.id === event.id);
          if (existing && new Date(event.updated_at) > new Date(existing.updated_at)) {
            updateEvent(event);
          }
        }
      });
    }
  }, [latestEvents, addEvent, updateEvent]);

  return { latestEvents };
}

// Utility hook for event filtering
export function useFilteredEvents() {
  const { events, timeFilter, regionFilter, filteredEvents } = useEventStore();

  return useMemo(() => {
    let filtered = filteredEvents();

    // Additional client-side filtering if needed
    if (regionFilter !== 'Global') {
      const bounds = getRegionBounds(regionFilter);
      if (bounds) {
        filtered = filtered.filter(event => {
          if (!event.location?.lat || !event.location?.lon) return false;
          const { lat, lon } = event.location;
          return (
            lat >= bounds.minLat &&
            lat <= bounds.maxLat &&
            lon >= bounds.minLon &&
            lon <= bounds.maxLon
          );
        });
      }
    }

    return filtered;
  }, [events, timeFilter, regionFilter]);
}

// Import useEffect and useMemo
import { useEffect, useMemo } from 'react';

export default useEventStore;
