import { useState, useEffect, useCallback } from 'react';
import { HealthStatus } from '../types/event';
import { apiClient } from '../lib/api';

interface UseHealthCheckReturn {
  health: HealthStatus | null;
  loading: boolean;
  error: string | null;
}

export function useHealthCheck(): UseHealthCheckReturn {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const checkHealth = useCallback(async () => {
    try {
      const response = await apiClient.get<HealthStatus>('/health');
      setHealth(response);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Health check failed');
      setHealth({
        status: 'unhealthy',
        version: 'unknown',
        timestamp: new Date().toISOString(),
        services: {
          database: 'disconnected',
          cache: 'disconnected',
          bigquery: 'disconnected'
        }
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
    
    // Check health every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, [checkHealth]);

  return {
    health,
    loading,
    error
  };
}
