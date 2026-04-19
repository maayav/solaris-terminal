/**
 * Market Data Store - Centralized state management for financial market data
 * 
 * Uses Zustand for state management with TanStack Query integration
 * for server state synchronization.
 */

import { create } from 'zustand';
import { subscribeWithSelector } from 'zustand/middleware';
import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useEffect, useCallback } from 'react';

import apiClient, { 
  marketWebSocket, 
  type Quote, 
  type MarketOverview, 
  type HistoricalData,
  type CompanyFundamentals,
  type NewsItem,
  type MacroDashboard,
  type YieldCurve,
} from '@/services/apiClient';

// Types
interface MarketState {
  // Market Data
  selectedSymbol: string | null;
  watchlist: string[];
  quotes: Record<string, Quote>;
  marketOverview: MarketOverview | null;
  
  // Historical Data
  historicalData: Record<string, HistoricalData>;
  selectedTimeframe: '1D' | '1W' | '1M' | '3M' | '6M' | '1Y' | '5Y';
  
  // Fundamentals
  fundamentals: Record<string, CompanyFundamentals>;
  
  // News
  marketNews: NewsItem[];
  companyNews: Record<string, NewsItem[]>;
  
  // Macro Data
  macroDashboard: MacroDashboard | null;
  yieldCurve: YieldCurve | null;
  
  // UI State
  isLoading: boolean;
  error: string | null;
  
  // WebSocket State
  isWebSocketConnected: boolean;
  subscribedSymbols: Set<string>;
  
  // Actions
  setSelectedSymbol: (symbol: string | null) => void;
  addToWatchlist: (symbol: string) => void;
  removeFromWatchlist: (symbol: string) => void;
  setSelectedTimeframe: (timeframe: '1D' | '1W' | '1M' | '3M' | '6M' | '1Y' | '5Y') => void;
  updateQuote: (quote: Quote) => void;
  setMarketOverview: (overview: MarketOverview) => void;
  setHistoricalData: (symbol: string, data: HistoricalData) => void;
  setFundamentals: (symbol: string, data: CompanyFundamentals) => void;
  setMarketNews: (news: NewsItem[]) => void;
  setCompanyNews: (symbol: string, news: NewsItem[]) => void;
  setMacroDashboard: (dashboard: MacroDashboard) => void;
  setYieldCurve: (curve: YieldCurve) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  setWebSocketConnected: (connected: boolean) => void;
  addSubscribedSymbol: (symbol: string) => void;
  removeSubscribedSymbol: (symbol: string) => void;
}

// Create store
export const useMarketStore = create<MarketState>()(
  subscribeWithSelector((set, get) => ({
    // Initial State
    selectedSymbol: null,
    watchlist: ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA'],
    quotes: {},
    marketOverview: null,
    historicalData: {},
    selectedTimeframe: '1Y',
    fundamentals: {},
    marketNews: [],
    companyNews: {},
    macroDashboard: null,
    yieldCurve: null,
    isLoading: false,
    error: null,
    isWebSocketConnected: false,
    subscribedSymbols: new Set(),

    // Actions
    setSelectedSymbol: (symbol) => set({ selectedSymbol: symbol }),
    
    addToWatchlist: (symbol) => {
      const { watchlist, subscribedSymbols } = get();
      const upperSymbol = symbol.toUpperCase();
      if (!watchlist.includes(upperSymbol)) {
        set({ watchlist: [...watchlist, upperSymbol] });
        // Auto-subscribe to WebSocket
        if (!subscribedSymbols.has(upperSymbol)) {
          marketWebSocket.subscribe([upperSymbol]);
          get().addSubscribedSymbol(upperSymbol);
        }
      }
    },
    
    removeFromWatchlist: (symbol) => {
      const { watchlist } = get();
      const upperSymbol = symbol.toUpperCase();
      set({ watchlist: watchlist.filter(s => s !== upperSymbol) });
      marketWebSocket.unsubscribe([upperSymbol]);
      get().removeSubscribedSymbol(upperSymbol);
    },
    
    setSelectedTimeframe: (timeframe) => set({ selectedTimeframe: timeframe }),
    
    updateQuote: (quote) => {
      set((state) => ({
        quotes: {
          ...state.quotes,
          [quote.symbol]: quote,
        },
      }));
    },
    
    setMarketOverview: (overview) => set({ marketOverview: overview }),
    
    setHistoricalData: (symbol, data) => {
      set((state) => ({
        historicalData: {
          ...state.historicalData,
          [symbol]: data,
        },
      }));
    },
    
    setFundamentals: (symbol, data) => {
      set((state) => ({
        fundamentals: {
          ...state.fundamentals,
          [symbol]: data,
        },
      }));
    },
    
    setMarketNews: (news) => set({ marketNews: news }),
    
    setCompanyNews: (symbol, news) => {
      set((state) => ({
        companyNews: {
          ...state.companyNews,
          [symbol]: news,
        },
      }));
    },
    
    setMacroDashboard: (dashboard) => set({ macroDashboard: dashboard }),
    
    setYieldCurve: (curve) => set({ yieldCurve: curve }),
    
    setLoading: (loading) => set({ isLoading: loading }),
    
    setError: (error) => set({ error }),
    
    setWebSocketConnected: (connected) => set({ isWebSocketConnected: connected }),
    
    addSubscribedSymbol: (symbol) => {
      set((state) => {
        const newSet = new Set(state.subscribedSymbols);
        newSet.add(symbol.toUpperCase());
        return { subscribedSymbols: newSet };
      });
    },
    
    removeSubscribedSymbol: (symbol) => {
      set((state) => {
        const newSet = new Set(state.subscribedSymbols);
        newSet.delete(symbol.toUpperCase());
        return { subscribedSymbols: newSet };
      });
    },
  }))
);

// React Query Hooks

export function useMarketOverview() {
  const setMarketOverview = useMarketStore((state) => state.setMarketOverview);
  const setLoading = useMarketStore((state) => state.setLoading);
  const setError = useMarketStore((state) => state.setError);

  return useQuery({
    queryKey: ['market', 'overview'],
    queryFn: async () => {
      setLoading(true);
      try {
        const data = await apiClient.getMarketOverview();
        setMarketOverview(data);
        return data;
      } catch (error) {
        setError(error instanceof Error ? error.message : 'Failed to fetch market overview');
        throw error;
      } finally {
        setLoading(false);
      }
    },
    refetchInterval: 60000, // Refetch every minute
  });
}

export function useQuote(symbol: string | null) {
  const updateQuote = useMarketStore((state) => state.updateQuote);

  return useQuery({
    queryKey: ['quote', symbol],
    queryFn: async () => {
      if (!symbol) return null;
      const data = await apiClient.getQuote(symbol);
      updateQuote(data);
      return data;
    },
    enabled: !!symbol,
    refetchInterval: 30000, // Refetch every 30 seconds
  });
}

export function useQuotes(symbols: string[]) {
  const updateQuote = useMarketStore((state) => state.updateQuote);

  return useQuery({
    queryKey: ['quotes', symbols],
    queryFn: async () => {
      if (symbols.length === 0) return [];
      const data = await apiClient.getQuotes(symbols);
      data.forEach(quote => updateQuote(quote));
      return data;
    },
    enabled: symbols.length > 0,
    refetchInterval: 30000,
  });
}

export function useHistoricalData(symbol: string | null, timeframe: string = '1Y') {
  const setHistoricalData = useMarketStore((state) => state.setHistoricalData);

  // Map timeframe to API parameters
  const intervalMap: Record<string, { interval: string; period: string }> = {
    '1D': { interval: '5min', period: '1d' },
    '1W': { interval: '30min', period: '5d' },
    '1M': { interval: '1d', period: '1mo' },
    '3M': { interval: '1d', period: '3mo' },
    '6M': { interval: '1d', period: '6mo' },
    '1Y': { interval: '1d', period: '1y' },
    '5Y': { interval: '1wk', period: '5y' },
  };

  const { interval, period } = intervalMap[timeframe] || intervalMap['1Y'];

  return useQuery({
    queryKey: ['historical', symbol, timeframe],
    queryFn: async () => {
      if (!symbol) return null;
      const data = await apiClient.getHistoricalData(symbol, interval, period);
      setHistoricalData(symbol, data);
      return data;
    },
    enabled: !!symbol,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
}

export function useCompanyFundamentals(symbol: string | null) {
  const setFundamentals = useMarketStore((state) => state.setFundamentals);

  return useQuery({
    queryKey: ['fundamentals', symbol],
    queryFn: async () => {
      if (!symbol) return null;
      const data = await apiClient.getCompanyFundamentals(symbol);
      setFundamentals(symbol, data);
      return data;
    },
    enabled: !!symbol,
    staleTime: 24 * 60 * 60 * 1000, // 24 hours
  });
}

export function useMarketNews(category: string = 'general', limit: number = 20) {
  const setMarketNews = useMarketStore((state) => state.setMarketNews);

  return useQuery({
    queryKey: ['news', 'market', category, limit],
    queryFn: async () => {
      const data = await apiClient.getMarketNews(category, limit);
      setMarketNews(data);
      return data;
    },
    refetchInterval: 5 * 60 * 1000, // 5 minutes
  });
}

export function useCompanyNews(symbol: string | null, limit: number = 20) {
  const setCompanyNews = useMarketStore((state) => state.setCompanyNews);

  return useQuery({
    queryKey: ['news', 'company', symbol, limit],
    queryFn: async () => {
      if (!symbol) return [];
      const data = await apiClient.getCompanyNews(symbol, limit);
      setCompanyNews(symbol, data);
      return data;
    },
    enabled: !!symbol,
    refetchInterval: 5 * 60 * 1000,
  });
}

export function useMacroDashboard() {
  const setMacroDashboard = useMarketStore((state) => state.setMacroDashboard);

  return useQuery({
    queryKey: ['macro', 'dashboard'],
    queryFn: async () => {
      const data = await apiClient.getMacroDashboard();
      setMacroDashboard(data);
      return data;
    },
    refetchInterval: 60 * 60 * 1000, // 1 hour
  });
}

export function useYieldCurve() {
  const setYieldCurve = useMarketStore((state) => state.setYieldCurve);

  return useQuery({
    queryKey: ['macro', 'yield-curve'],
    queryFn: async () => {
      const data = await apiClient.getYieldCurve();
      setYieldCurve(data);
      return data;
    },
    refetchInterval: 60 * 60 * 1000,
  });
}

// WebSocket Hook
export function useMarketWebSocket() {
  const { 
    watchlist, 
    isWebSocketConnected, 
    setWebSocketConnected, 
    updateQuote,
    addSubscribedSymbol,
  } = useMarketStore();

  useEffect(() => {
    // Set up WebSocket event handlers
    const unsubscribeConnected = marketWebSocket.on('connected', () => {
      setWebSocketConnected(true);
      // Subscribe to watchlist
      if (watchlist.length > 0) {
        marketWebSocket.subscribe(watchlist);
        watchlist.forEach(symbol => addSubscribedSymbol(symbol));
      }
    });

    const unsubscribeDisconnected = marketWebSocket.on('disconnected', () => {
      setWebSocketConnected(false);
    });

    const unsubscribeQuote = marketWebSocket.on('quote', (data: unknown) => {
      const quoteData = data as { symbol: string; data: Quote };
      if (quoteData.data) {
        updateQuote(quoteData.data);
      }
    });

    const unsubscribeError = marketWebSocket.on('error', (error) => {
      console.error('WebSocket error:', error);
    });

    // Connect WebSocket
    marketWebSocket.connect();

    // Cleanup
    return () => {
      unsubscribeConnected();
      unsubscribeDisconnected();
      unsubscribeQuote();
      unsubscribeError();
    };
  }, [setWebSocketConnected, updateQuote, addSubscribedSymbol]);

  // Update subscriptions when watchlist changes
  useEffect(() => {
    if (isWebSocketConnected && watchlist.length > 0) {
      marketWebSocket.subscribe(watchlist);
    }
  }, [watchlist, isWebSocketConnected]);

  return {
    isConnected: isWebSocketConnected,
    subscribe: useCallback((symbols: string[]) => {
      marketWebSocket.subscribe(symbols);
      symbols.forEach(symbol => addSubscribedSymbol(symbol));
    }, [addSubscribedSymbol]),
    unsubscribe: useCallback((symbols: string[]) => {
      marketWebSocket.unsubscribe(symbols);
    }, []),
  };
}

// Utility hook to prefetch data
export function usePrefetchMarketData() {
  const queryClient = useQueryClient();

  const prefetchQuote = useCallback((symbol: string) => {
    queryClient.prefetchQuery({
      queryKey: ['quote', symbol],
      queryFn: () => apiClient.getQuote(symbol),
      staleTime: 30000,
    });
  }, [queryClient]);

  const prefetchHistorical = useCallback((symbol: string, timeframe: string) => {
    const intervalMap: Record<string, { interval: string; period: string }> = {
      '1D': { interval: '5min', period: '1d' },
      '1W': { interval: '30min', period: '5d' },
      '1M': { interval: '1d', period: '1mo' },
      '3M': { interval: '1d', period: '3mo' },
      '6M': { interval: '1d', period: '6mo' },
      '1Y': { interval: '1d', period: '1y' },
      '5Y': { interval: '1wk', period: '5y' },
    };
    const { interval, period } = intervalMap[timeframe] || intervalMap['1Y'];

    queryClient.prefetchQuery({
      queryKey: ['historical', symbol, timeframe],
      queryFn: () => apiClient.getHistoricalData(symbol, interval, period),
      staleTime: 5 * 60 * 1000,
    });
  }, [queryClient]);

  return { prefetchQuote, prefetchHistorical };
}

export default useMarketStore;
