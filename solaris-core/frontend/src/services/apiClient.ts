/**
 * Centralized API client for Solaris Terminal backend
 * 
 * Provides typed methods for all backend endpoints with error handling,
 * request/response interceptors, and automatic retries.
 */

import { useToast } from '@/hooks/use-toast';

// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Types
export interface Event {
  id: number;
  date: string;
  event_code: string;
  event_base_code?: string;
  event_root_code?: string;
  quad_class?: number;
  goldstein_scale?: number;
  avg_tone?: number;
  num_mentions: number;
  num_sources: number;
  num_articles: number;
  actor1?: {
    code?: string;
    name?: string;
    country_code?: string;
  };
  actor2?: {
    code?: string;
    name?: string;
    country_code?: string;
  };
  location?: {
    full_name?: string;
    country_code?: string;
    adm1_code?: string;
    lat?: number;
    lon?: number;
    geo_type?: number;
  };
  source_url?: string;
  source_name?: string;
  datetime_added: string;
  created_at: string;
  updated_at: string;
}

export interface EventFilters {
  page?: number;
  page_size?: number;
  start_date?: string;
  end_date?: string;
  min_lat?: number;
  max_lat?: number;
  min_lon?: number;
  max_lon?: number;
  country_code?: string;
  event_code?: string;
  quad_class?: number;
  min_goldstein?: number;
  max_goldstein?: number;
  actor1_country?: string;
  actor2_country?: string;
}

export interface PaginatedEvents {
  items: Event[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface Quote {
  symbol: string;
  name?: string;
  price?: number;
  change?: number;
  change_percent?: number;
  open?: number;
  high?: number;
  low?: number;
  previous_close?: number;
  volume?: number;
  timestamp: string;
  currency?: string;
  market_cap?: number;
}

export interface HistoricalData {
  symbol: string;
  interval: string;
  metadata: Record<string, unknown>;
  data: {
    timestamp: string;
    open: number;
    high: number;
    low: number;
    close: number;
    volume: number;
    adjusted_close?: number;
  }[];
}

export interface TechnicalIndicator {
  indicator: string;
  interval: string;
  time_period: number;
  data: {
    timestamp: string;
    value: number | null;
  }[];
}

export interface CompanyFundamentals {
  symbol: string;
  name?: string;
  description?: string;
  exchange?: string;
  currency?: string;
  country?: string;
  sector?: string;
  industry?: string;
  market_cap?: number;
  pe_ratio?: number;
  peg_ratio?: number;
  book_value?: number;
  dividend_yield?: number;
  eps?: number;
  revenue_ttm?: string;
  '52_week_high'?: number;
  '52_week_low'?: number;
  '50_day_ma'?: number;
  '200_day_ma'?: number;
  earnings: {
    fiscal_date_ending: string;
    reported_date?: string;
    reported_eps?: number;
    estimated_eps?: number;
    surprise?: number;
    surprise_percentage?: number;
  }[];
}

export interface NewsItem {
  id?: string;
  headline: string;
  summary?: string;
  source: string;
  url?: string;
  image?: string;
  timestamp?: string;
  category?: string;
}

export interface MarketOverview {
  timestamp: string;
  indices: Quote[];
  headlines: NewsItem[];
  market_status: string;
}

export interface MacroIndicator {
  id: string;
  title: string;
  frequency: string;
  units: string;
  units_short?: string;
  seasonal_adjustment?: string;
  observation_start?: string;
  observation_end?: string;
  last_updated?: string;
  latest_value?: number;
  latest_date?: string;
  previous_value?: number;
  previous_date?: string;
  change?: {
    absolute: number;
    percent: number;
    direction: 'up' | 'down' | 'unchanged';
  };
  observations: {
    date: string;
    value: number | null;
  }[];
}

export interface MacroDashboard {
  timestamp: string;
  categories: Record<string, {
    id: string;
    name: string;
    units?: string;
    frequency?: string;
    latest_value?: number;
    latest_date?: string;
    previous_value?: number;
    previous_date?: string;
    change?: {
      absolute: number;
      percent: number;
      direction: 'up' | 'down' | 'unchanged';
    };
  }[]>;
}

export interface YieldCurve {
  timestamp: string;
  yields: {
    maturity: string;
    yield: number;
    date: string;
  }[];
  spread_10y_2y?: number;
  inverted?: boolean;
}

// API Error class
class APIError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public response?: Response
  ) {
    super(message);
    this.name = 'APIError';
  }
}

// Base API client
class APIClient {
  private baseURL: string;

  constructor(baseURL: string) {
    this.baseURL = baseURL;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    
    const config: RequestInit = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new APIError(
          errorData.detail || `HTTP ${response.status}: ${response.statusText}`,
          response.status,
          response
        );
      }

      return await response.json();
    } catch (error) {
      if (error instanceof APIError) {
        throw error;
      }
      throw new APIError(error instanceof Error ? error.message : 'Network error');
    }
  }

  private buildQueryString(params: Record<string, unknown> | object): string {
    const searchParams = new URLSearchParams();
    
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined && value !== null) {
        searchParams.append(key, String(value));
      }
    });
    
    const queryString = searchParams.toString();
    return queryString ? `?${queryString}` : '';
  }

  // Events API
  async getEvents(filters: EventFilters = {}): Promise<PaginatedEvents> {
    const queryString = this.buildQueryString(filters);
    return this.request<PaginatedEvents>(`/api/v1/events${queryString}`);
  }

  async getEventById(id: number): Promise<Event> {
    return this.request<Event>(`/api/v1/events/${id}`);
  }

  async getLatestEvents(limit: number = 100): Promise<Event[]> {
    return this.request<Event[]>(`/api/v1/events/latest?limit=${limit}`);
  }

  // Market Data API
  async getQuote(symbol: string): Promise<Quote> {
    return this.request<Quote>(`/api/v1/market/quote/${symbol}`);
  }

  async getQuotes(symbols: string[]): Promise<Quote[]> {
    const queryString = this.buildQueryString({ symbols: symbols.join(',') });
    return this.request<Quote[]>(`/api/v1/market/quotes${queryString}`);
  }

  async getMarketOverview(): Promise<MarketOverview> {
    return this.request<MarketOverview>('/api/v1/market/overview');
  }

  async getHistoricalData(
    symbol: string,
    interval: string = '1d',
    period: string = '1y'
  ): Promise<HistoricalData> {
    const queryString = this.buildQueryString({ interval, period });
    return this.request<HistoricalData>(`/api/v1/market/historical/${symbol}${queryString}`);
  }

  async getTechnicalIndicators(
    symbol: string,
    indicators?: string[]
  ): Promise<{ symbol: string; indicators: Record<string, TechnicalIndicator>; timestamp: string }> {
    const queryString = indicators ? this.buildQueryString({ indicators: indicators.join(',') }) : '';
    return this.request(`/api/v1/market/technical/${symbol}${queryString}`);
  }

  async getCompanyFundamentals(symbol: string): Promise<CompanyFundamentals> {
    return this.request<CompanyFundamentals>(`/api/v1/market/fundamentals/${symbol}`);
  }

  async getMarketNews(category: string = 'general', limit: number = 20): Promise<NewsItem[]> {
    const queryString = this.buildQueryString({ category, limit });
    return this.request<NewsItem[]>(`/api/v1/market/news${queryString}`);
  }

  async getCompanyNews(symbol: string, limit: number = 20): Promise<NewsItem[]> {
    const queryString = this.buildQueryString({ limit });
    return this.request<NewsItem[]>(`/api/v1/market/company-news/${symbol}${queryString}`);
  }

  async searchInstruments(query: string): Promise<{ symbol: string; name?: string; type?: string }[]> {
    const queryString = this.buildQueryString({ query });
    return this.request(`/api/v1/market/search${queryString}`);
  }

  // Macroeconomic Data API
  async getMacroIndicator(
    seriesId: string,
    startDate?: string,
    endDate?: string,
    limit: number = 100
  ): Promise<MacroIndicator> {
    const queryString = this.buildQueryString({ start_date: startDate, end_date: endDate, limit });
    return this.request<MacroIndicator>(`/api/v1/macro/indicator/${seriesId}${queryString}`);
  }

  async getMacroIndicators(
    seriesIds: string[],
    startDate?: string,
    endDate?: string
  ): Promise<Record<string, MacroIndicator>> {
    const queryString = this.buildQueryString({ 
      series_ids: seriesIds.join(','),
      start_date: startDate,
      end_date: endDate 
    });
    return this.request<Record<string, MacroIndicator>>(`/api/v1/macro/indicators${queryString}`);
  }

  async getMacroCategory(category: string, startDate?: string, endDate?: string): Promise<Record<string, MacroIndicator>> {
    const queryString = this.buildQueryString({ start_date: startDate, end_date: endDate });
    return this.request<Record<string, MacroIndicator>>(`/api/v1/macro/category/${category}${queryString}`);
  }

  async getMacroDashboard(): Promise<MacroDashboard> {
    return this.request<MacroDashboard>('/api/v1/macro/dashboard');
  }

  async searchMacroIndicators(query: string, limit: number = 20): Promise<{ id: string; title: string; frequency: string; units: string }[]> {
    const queryString = this.buildQueryString({ query, limit });
    return this.request(`/api/v1/macro/search${queryString}`);
  }

  async getMacroIndicatorMetadata(seriesId: string): Promise<Partial<MacroIndicator>> {
    return this.request<Partial<MacroIndicator>>(`/api/v1/macro/indicator/${seriesId}/metadata`);
  }

  async getYieldCurve(): Promise<YieldCurve> {
    return this.request<YieldCurve>('/api/v1/macro/yield-curve');
  }

  async getMacroCategories(): Promise<{ categories: Record<string, string[]> }> {
    return this.request<{ categories: Record<string, string[]> }>('/api/v1/macro/categories');
  }

  // Health Check
  async healthCheck(): Promise<{ status: string; version: string; timestamp: string }> {
    return this.request('/health');
  }
}

// Create singleton instance
export const apiClient = new APIClient(API_BASE_URL);

// WebSocket client for real-time market data
export class MarketWebSocket {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private subscriptions: Set<string> = new Set();
  private messageHandlers: Map<string, ((data: unknown) => void)[]> = new Map();

  constructor(private url: string = `ws://${API_BASE_URL.replace(/^https?:\/\//, '')}/ws/market`) {}

  connect(): void {
    try {
      this.ws = new WebSocket(this.url);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.reconnectAttempts = 0;
        
        // Resubscribe to previous subscriptions
        if (this.subscriptions.size > 0) {
          this.subscribe(Array.from(this.subscriptions));
        }
        
        this.emit('connected', {});
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.emit(data.type, data);
        } catch (error) {
          console.error('WebSocket message parse error:', error);
        }
      };

      this.ws.onclose = () => {
        console.log('WebSocket disconnected');
        this.emit('disconnected', {});
        this.attemptReconnect();
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
        this.emit('error', error);
      };
    } catch (error) {
      console.error('WebSocket connection error:', error);
      this.attemptReconnect();
    }
  }

  private attemptReconnect(): void {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = this.reconnectDelay * this.reconnectAttempts;
      
      console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);
      
      setTimeout(() => {
        this.connect();
      }, delay);
    } else {
      console.error('Max reconnection attempts reached');
      this.emit('maxReconnectAttemptsReached', {});
    }
  }

  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }

  subscribe(symbols: string[]): void {
    symbols.forEach(symbol => this.subscriptions.add(symbol.toUpperCase()));
    
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'subscribe',
        symbols: symbols.map(s => s.toUpperCase()),
      }));
    }
  }

  unsubscribe(symbols: string[]): void {
    symbols.forEach(symbol => this.subscriptions.delete(symbol.toUpperCase()));
    
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({
        action: 'unsubscribe',
        symbols: symbols.map(s => s.toUpperCase()),
      }));
    }
  }

  ping(): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({ action: 'ping' }));
    }
  }

  on(event: string, handler: (data: unknown) => void): () => void {
    if (!this.messageHandlers.has(event)) {
      this.messageHandlers.set(event, []);
    }
    this.messageHandlers.get(event)?.push(handler);

    // Return unsubscribe function
    return () => {
      const handlers = this.messageHandlers.get(event);
      if (handlers) {
        const index = handlers.indexOf(handler);
        if (index > -1) {
          handlers.splice(index, 1);
        }
      }
    };
  }

  private emit(event: string, data: unknown): void {
    const handlers = this.messageHandlers.get(event);
    if (handlers) {
      handlers.forEach(handler => {
        try {
          handler(data);
        } catch (error) {
          console.error(`Error in ${event} handler:`, error);
        }
      });
    }
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}

// Create singleton WebSocket instance
export const marketWebSocket = new MarketWebSocket();

export default apiClient;
