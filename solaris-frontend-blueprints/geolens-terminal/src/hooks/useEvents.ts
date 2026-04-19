// Custom hook for fetching events with react-query
import { useQuery } from '@tanstack/react-query';
import { api } from '@/services/api';
import { useEventStore } from '@/store/eventStore';
import { getDateRangeFromTimeRange } from '@/utils/eventHelpers';
import type { EventFilters } from '@/types/event';

export function useEvents() {
  const { timeRange, filters } = useEventStore();

  const { start, end } = getDateRangeFromTimeRange(timeRange);

  const queryFilters: EventFilters = {
    ...filters,
    start_date: start,
    end_date: end,
  };

  const query = useQuery({
    queryKey: ['events', queryFilters],
    queryFn: async () => {
      const response = await api.getEvents(queryFilters);
      return response;
    },
    refetchInterval: 60000, // Refetch every 60 seconds
    staleTime: 30000, // Consider data stale after 30 seconds
  });

  return query;
}

export function useLatestEvents(limit: number = 20) {
  return useQuery({
    queryKey: ['latestEvents', limit],
    queryFn: () => api.getLatestEvents(limit),
    refetchInterval: 30000,
    staleTime: 15000,
  });
}

export function useEventById(id: number | null) {
  return useQuery({
    queryKey: ['event', id],
    queryFn: () => (id !== null ? api.getEventById(id) : null),
    enabled: id !== null,
  });
}
