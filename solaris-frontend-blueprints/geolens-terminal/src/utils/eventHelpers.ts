// Event helper utilities for Solaris Terminal
import type { GdeltEvent, SeverityLevel, TimeRange, Region, RegionBounds } from '@/types/event';

// CAMEO Event Codes
export const CAMEO_CODES: Record<string, string> = {
  '010': 'Make Public Statement',
  '011': 'Decline Comment',
  '012': 'Make Pessimistic Comment',
  '013': 'Make Optimistic Comment',
  '014': 'Consider Policy Option',
  '015': 'Acknowledge or Claim Responsibility',
  '016': 'Deny Responsibility',
  '017': 'Engage in Symbolic Act',
  '018': 'Make Empathetic Comment',
  '019': 'Express Accord',
  '020': 'Appeal',
  '021': 'Appeal for Material Cooperation',
  '022': 'Appeal for Diplomatic Cooperation',
  '023': 'Appeal for Aid',
  '024': 'Appeal for Political Reform',
  '025': 'Appeal for Policy Support',
  '026': 'Appeal for Rights',
  '027': 'Appeal for Economic Cooperation',
  '028': 'Appeal for Military Support',
  '030': 'Express Intent to Cooperate',
  '040': 'Consult',
  '050': 'Engage in Diplomatic Cooperation',
  '060': 'Engage in Material Cooperation',
  '070': 'Provide Aid',
  '080': 'Yield',
  '090': 'Investigate',
  '100': 'Demand',
  '110': 'Disapprove',
  '120': 'Reject',
  '130': 'Threaten',
  '140': 'Protest',
  '150': 'Exhibit Military Posture',
  '160': 'Reduce Relations',
  '170': 'Coerce',
  '180': 'Assault',
  '190': 'Fight',
  '200': 'Use Unconventional Mass Violence',
};

export const QUAD_CLASS_NAMES: Record<number, string> = {
  1: 'Verbal Cooperation',
  2: 'Material Cooperation',
  3: 'Verbal Conflict',
  4: 'Material Conflict',
};

export const QUAD_CLASS_ICONS: Record<number, string> = {
  1: '🤝',
  2: '📦',
  3: '⚡',
  4: '⚔️',
};

// Severity color mapping based on Goldstein scale
export function getSeverityLevel(goldstein: number): SeverityLevel {
  if (goldstein < -5) return 'critical';
  if (goldstein < 0) return 'warning';
  if (goldstein <= 5) return 'neutral';
  return 'positive';
}

export function getSeverityColor(goldstein: number): string {
  const level = getSeverityLevel(goldstein);
  const colors: Record<SeverityLevel, string> = {
    critical: '#EF4444',
    warning: '#F97316',
    neutral: '#FCD34D',
    positive: '#10B981',
  };
  return colors[level];
}

export function getSeverityLabel(goldstein: number): string {
  const level = getSeverityLevel(goldstein);
  const labels: Record<SeverityLevel, string> = {
    critical: 'Critical',
    warning: 'Warning',
    neutral: 'Neutral',
    positive: 'Positive',
  };
  return labels[level];
}

// Marker size based on mentions
export function getMarkerSize(numMentions: number): number {
  const baseSize = 8;
  const scale = Math.log(numMentions + 1) * 3;
  return Math.min(Math.max(baseSize + scale, 8), 24);
}

export function getEventTypeName(code: string): string {
  // Try exact match first
  if (CAMEO_CODES[code]) return CAMEO_CODES[code];
  
  // Try root code (first 2 digits)
  const rootCode = code.slice(0, 2) + '0';
  if (CAMEO_CODES[rootCode]) return CAMEO_CODES[rootCode];
  
  return `Event ${code}`;
}

export function getQuadClassName(quadClass: number): string {
  return QUAD_CLASS_NAMES[quadClass] || 'Unknown';
}

// Date utilities
export function formatEventDate(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    timeZone: 'UTC',
  }) + ' UTC';
}

export function formatShortDate(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function getRelativeTime(isoString: string): string {
  const date = new Date(isoString);
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffMins = Math.floor(diffMs / (1000 * 60));
  const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
  const diffDays = Math.floor(diffHours / 24);

  if (diffMins < 1) return 'Just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  if (diffHours < 24) return `${diffHours}h ago`;
  if (diffDays < 7) return `${diffDays}d ago`;
  return formatShortDate(isoString);
}

// Time range to date conversion
export function getDateRangeFromTimeRange(range: TimeRange): { start: string; end: string } {
  const now = new Date();
  const end = now.toISOString();
  let start: Date;

  switch (range) {
    case '24h':
      start = new Date(now.getTime() - 24 * 60 * 60 * 1000);
      break;
    case '3d':
      start = new Date(now.getTime() - 3 * 24 * 60 * 60 * 1000);
      break;
    case '7d':
      start = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
      break;
    default:
      start = new Date(now.getTime() - 24 * 60 * 60 * 1000);
  }

  return { start: start.toISOString(), end };
}

// Region bounds
export const REGION_BOUNDS: Record<Region, RegionBounds> = {
  global: {
    name: 'Global',
    bounds: { minLat: -60, maxLat: 75, minLon: -180, maxLon: 180 },
  },
  'north-america': {
    name: 'North America',
    bounds: { minLat: 15, maxLat: 72, minLon: -168, maxLon: -52 },
    countries: ['USA', 'CAN', 'MEX'],
  },
  emea: {
    name: 'EMEA',
    bounds: { minLat: -35, maxLat: 71, minLon: -25, maxLon: 60 },
  },
  apac: {
    name: 'Asia-Pacific',
    bounds: { minLat: -47, maxLat: 55, minLon: 60, maxLon: 180 },
  },
  latam: {
    name: 'Latin America',
    bounds: { minLat: -56, maxLat: 33, minLon: -118, maxLon: -34 },
  },
};

// Event statistics
export function calculateEventStats(events: GdeltEvent[]) {
  const total = events.length;
  
  const bySeverity = {
    critical: events.filter(e => e.goldstein_scale < -5).length,
    warning: events.filter(e => e.goldstein_scale >= -5 && e.goldstein_scale < 0).length,
    neutral: events.filter(e => e.goldstein_scale >= 0 && e.goldstein_scale <= 5).length,
    positive: events.filter(e => e.goldstein_scale > 5).length,
  };

  const byQuadClass = {
    1: events.filter(e => e.quad_class === 1).length,
    2: events.filter(e => e.quad_class === 2).length,
    3: events.filter(e => e.quad_class === 3).length,
    4: events.filter(e => e.quad_class === 4).length,
  };

  // Top countries by event count
  const countryCount: Record<string, number> = {};
  events.forEach(event => {
    const country = event.location?.country_code;
    if (country) {
      countryCount[country] = (countryCount[country] || 0) + 1;
    }
  });
  
  const topCountries = Object.entries(countryCount)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 5);

  // Average goldstein
  const avgGoldstein = events.length > 0
    ? events.reduce((sum, e) => sum + e.goldstein_scale, 0) / events.length
    : 0;

  return {
    total,
    bySeverity,
    byQuadClass,
    topCountries,
    avgGoldstein,
  };
}

// Check if event has valid coordinates
export function hasValidCoordinates(event: GdeltEvent): boolean {
  return (
    event.location !== undefined &&
    event.location !== null &&
    typeof event.location.lat === 'number' &&
    typeof event.location.lon === 'number' &&
    !isNaN(event.location.lat) &&
    !isNaN(event.location.lon) &&
    event.location.lat >= -90 &&
    event.location.lat <= 90 &&
    event.location.lon >= -180 &&
    event.location.lon <= 180
  );
}
