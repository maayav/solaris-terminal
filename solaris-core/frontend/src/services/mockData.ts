export interface Event {
  id: string;
  title: string;
  date: string;
  goldstein_scale: number;
  num_mentions: number;
  location: {
    lat: number;
    lon: number;
    name: string;
  };
  summary: string;
  source_url: string;
  category: 'conflict' | 'political' | 'environmental' | 'trade' | 'social';
}

const conflictTitles = [
  "Military Forces Mobilize Near Border",
  "Ceasefire Negotiations Break Down",
  "Artillery Strikes Reported in Eastern Region",
  "Humanitarian Corridor Established",
  "International Sanctions Announced",
  "Refugee Crisis Intensifies",
  "Diplomatic Talks Suspended",
  "Strategic Infrastructure Targeted",
];

const politicalTitles = [
  "Opposition Leader Detained",
  "Parliament Dissolves Amid Crisis",
  "Mass Protests Erupt in Capital",
  "Emergency Powers Invoked",
  "Coalition Government Collapses",
  "Electoral Commission Under Fire",
  "International Observers Deployed",
  "Constitutional Amendment Proposed",
];

const environmentalTitles = [
  "Deforestation Rate Accelerates",
  "Indigenous Land Rights Violated",
  "Carbon Emissions Exceed Targets",
  "Illegal Mining Operations Discovered",
  "Water Resources Under Threat",
  "Climate Summit Commitments Questioned",
  "Biodiversity Loss Documented",
  "Environmental Activists Detained",
];

const tradeTitles = [
  "Trade Agreement Finalized",
  "Tariff Reduction Announced",
  "Supply Chain Partnership Formed",
  "Export Quotas Increased",
  "Investment Deal Signed",
  "Economic Corridor Launched",
  "Currency Stabilization Measures",
  "Market Access Expanded",
];

const regions = {
  ukraine: {
    center: { lat: 48.3794, lon: 31.1656 },
    radius: 3,
    name: "Ukraine",
    cities: ["Kyiv", "Kharkiv", "Odesa", "Dnipro", "Zaporizhzhia", "Lviv", "Mariupol", "Donetsk"],
    category: 'conflict' as const,
    goldsteinBias: -6,
  },
  taiwan: {
    center: { lat: 23.6978, lon: 120.9605 },
    radius: 1.5,
    name: "Taiwan Strait",
    cities: ["Taipei", "Kaohsiung", "Taichung", "Tainan", "Hsinchu", "Keelung"],
    category: 'political' as const,
    goldsteinBias: -3,
  },
  brazil: {
    center: { lat: -14.235, lon: -51.9253 },
    radius: 8,
    name: "Brazil",
    cities: ["Manaus", "Belém", "Santarém", "Porto Velho", "Rio Branco", "Cuiabá"],
    category: 'environmental' as const,
    goldsteinBias: -2,
  },
  singapore: {
    center: { lat: 1.3521, lon: 103.8198 },
    radius: 5,
    name: "Southeast Asia",
    cities: ["Singapore", "Jakarta", "Bangkok", "Kuala Lumpur", "Ho Chi Minh City", "Manila"],
    category: 'trade' as const,
    goldsteinBias: 5,
  },
  middleEast: {
    center: { lat: 29.3117, lon: 47.4818 },
    radius: 6,
    name: "Middle East",
    cities: ["Riyadh", "Dubai", "Tehran", "Baghdad", "Amman", "Beirut", "Damascus"],
    category: 'conflict' as const,
    goldsteinBias: -4,
  },
};

function randomInRange(min: number, max: number): number {
  return Math.random() * (max - min) + min;
}

function randomFromArray<T>(arr: T[]): T {
  return arr[Math.floor(Math.random() * arr.length)];
}

function generateId(): string {
  return `evt_${Math.random().toString(36).substring(2, 11)}`;
}

function generateDate(): string {
  const now = new Date();
  const daysAgo = Math.floor(Math.random() * 7);
  const hoursAgo = Math.floor(Math.random() * 24);
  now.setDate(now.getDate() - daysAgo);
  now.setHours(now.getHours() - hoursAgo);
  return now.toISOString();
}

function getTitlesByCategory(category: string): string[] {
  switch (category) {
    case 'conflict': return conflictTitles;
    case 'political': return politicalTitles;
    case 'environmental': return environmentalTitles;
    case 'trade': return tradeTitles;
    default: return conflictTitles;
  }
}

function generateEvent(region: typeof regions[keyof typeof regions]): Event {
  const lat = region.center.lat + randomInRange(-region.radius, region.radius);
  const lon = region.center.lon + randomInRange(-region.radius, region.radius);
  const goldstein = Math.max(-10, Math.min(10, region.goldsteinBias + randomInRange(-4, 4)));
  const titles = getTitlesByCategory(region.category);
  
  return {
    id: generateId(),
    title: randomFromArray(titles),
    date: generateDate(),
    goldstein_scale: Math.round(goldstein * 10) / 10,
    num_mentions: Math.floor(randomInRange(10, 5000)),
    location: {
      lat,
      lon,
      name: `${randomFromArray(region.cities)}, ${region.name}`,
    },
    summary: `Intelligence analysts report significant developments in the ${region.name} region. Multiple sources confirm escalating tensions with potential implications for regional stability. Monitoring continues as international stakeholders assess response options.`,
    source_url: "https://example.com/source",
    category: region.category,
  };
}

export function generateMockEvents(count: number = 500): Event[] {
  const events: Event[] = [];
  const regionKeys = Object.keys(regions) as (keyof typeof regions)[];
  
  // Distribution: 35% Ukraine, 20% Taiwan, 20% Brazil, 15% Singapore, 10% Middle East
  const distribution = {
    ukraine: Math.floor(count * 0.35),
    taiwan: Math.floor(count * 0.20),
    brazil: Math.floor(count * 0.20),
    singapore: Math.floor(count * 0.15),
    middleEast: Math.floor(count * 0.10),
  };
  
  for (const key of regionKeys) {
    const regionCount = distribution[key] || Math.floor(count / regionKeys.length);
    for (let i = 0; i < regionCount; i++) {
      events.push(generateEvent(regions[key]));
    }
  }
  
  // Sort by date descending
  return events.sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime());
}

export function getSeverityColor(goldstein: number): string {
  if (goldstein < -5) return '#EF4444'; // Red - Severe
  if (goldstein < 0) return '#F97316';  // Orange - Moderate
  if (goldstein <= 5) return '#FCD34D'; // Yellow - Neutral
  return '#10B981';                      // Green - Positive
}

export function getSeverityLabel(goldstein: number): string {
  if (goldstein < -5) return 'SEVERE NEGATIVE';
  if (goldstein < 0) return 'MODERATE NEGATIVE';
  if (goldstein <= 5) return 'NEUTRAL';
  return 'POSITIVE';
}

export function getSeverityClass(goldstein: number): string {
  if (goldstein < -5) return 'severity-severe';
  if (goldstein < 0) return 'severity-moderate';
  if (goldstein <= 5) return 'severity-neutral';
  return 'severity-positive';
}
