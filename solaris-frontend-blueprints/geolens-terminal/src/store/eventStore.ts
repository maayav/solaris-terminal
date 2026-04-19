// Zustand store for Solaris Terminal state management
import { create } from 'zustand';
import type { GdeltEvent, TimeRange, Region, EventFilters } from '@/types/event';

interface EventStore {
  // Events data
  selectedEvent: GdeltEvent | null;
  isLoading: boolean;
  error: string | null;
  
  // Filters
  timeRange: TimeRange;
  region: Region;
  filters: EventFilters;
  
  // UI state
  isDetailPanelOpen: boolean;
  isEventFeedOpen: boolean;
  isFiltersOpen: boolean;
  
  // Actions
  setSelectedEvent: (event: GdeltEvent | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setTimeRange: (range: TimeRange) => void;
  setRegion: (region: Region) => void;
  setFilters: (filters: Partial<EventFilters>) => void;
  resetFilters: () => void;
  toggleDetailPanel: (open?: boolean) => void;
  toggleEventFeed: (open?: boolean) => void;
  toggleFilters: (open?: boolean) => void;
}

const initialFilters: EventFilters = {
  page: 1,
  page_size: 100,
  sort_by: 'date',
  sort_order: 'desc',
};

export const useEventStore = create<EventStore>((set) => ({
  // Initial state
  selectedEvent: null,
  isLoading: false,
  error: null,
  timeRange: '24h',
  region: 'global',
  filters: initialFilters,
  isDetailPanelOpen: false,
  isEventFeedOpen: true,
  isFiltersOpen: false,

  // Actions
  setSelectedEvent: (event) => set({ 
    selectedEvent: event, 
    isDetailPanelOpen: event !== null 
  }),
  
  setLoading: (isLoading) => set({ isLoading }),
  
  setError: (error) => set({ error, isLoading: false }),
  
  setTimeRange: (timeRange) => set({ timeRange }),
  
  setRegion: (region) => set({ region }),
  
  setFilters: (newFilters) => set((state) => ({
    filters: { ...state.filters, ...newFilters }
  })),
  
  resetFilters: () => set({ 
    filters: initialFilters,
    timeRange: '24h',
    region: 'global'
  }),
  
  toggleDetailPanel: (open) => set((state) => ({ 
    isDetailPanelOpen: open !== undefined ? open : !state.isDetailPanelOpen 
  })),
  
  toggleEventFeed: (open) => set((state) => ({ 
    isEventFeedOpen: open !== undefined ? open : !state.isEventFeedOpen 
  })),
  
  toggleFilters: (open) => set((state) => ({ 
    isFiltersOpen: open !== undefined ? open : !state.isFiltersOpen 
  })),
}));
