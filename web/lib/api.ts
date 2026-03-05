/**
 * API client for FluCast backend
 */

const API_BASE = process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000/api'

export interface Metadata {
  model_info: {
    built_at_utc: string
    states: string[]
    epi_from: string
    epi_to: string
  }
  supported_regions: number
  supported_states: number
  states: Array<{
    abbr: string
    name: string
    city: string
  }>
  last_trained_epiweek: string
  metrics?: {
    MAE: number
    RMSE: number
    R2: number
  }
}

export interface ForecastData {
  region: string
  epiweek: number
  wili_pred: number
  risk: 'Low' | 'Med' | 'High'
  risk_score_pct?: number
  risk_thresholds?: {
    low_hi?: number
    med_hi?: number
  }
  resolved_location?: {
    city?: string
    state_abbr?: string
    lat?: number
    lon?: number
    formatted_address?: string
  }
  weekly_weather?: {
    tavgC?: number
    tminC?: number
    tmaxC?: number
    prcp_mm?: number
  }
  daily?: Array<{
    date: string
    tavgC?: number | null
    tminC?: number | null
    tmaxC?: number | null
    prcp_mm?: number | null
  }>
  last_updated_epiweek?: string
  temp_context?: {
    avg_c: number
    min_c: number
    max_c: number
    avg_f: number
    min_f: number
    max_f: number
  }
}

export interface BatchForecastItem {
  state_abbr: string
  state_name: string
  city: string
  wili_pred: number
  risk: 'Low' | 'Med' | 'High'
  risk_score_pct: number
  epiweek: number
}

export interface Hospital {
  name: string
  type: string
  lat: number
  lon: number
  distance_km: number
  address?: string
  phone?: string
  website?: string
  rating?: number
  user_ratings_total?: number
  place_id?: string
  open_now?: boolean
}

export interface GeocodingResult {
  query: string
  lat: number
  lon: number
  city?: string
  state_abbr?: string
  zip?: string
  formatted_address?: string
  provider: string
}

export interface AIGuidance {
  guidance: string
  disclaimer: string
  source: 'openai' | 'rule-based'
}

export async function fetchMetadata(): Promise<Metadata> {
  const res = await fetch(`${API_BASE}/metadata`, {
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('Failed to fetch metadata')
  return res.json()
}

export async function fetchForecast(params: {
  region?: string
  state?: string
  zip?: string
  lat?: number
  lon?: number
  use_forecast_temps?: boolean
}): Promise<ForecastData> {
  const res = await fetch(`${API_BASE}/forecast`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ use_forecast_temps: true, ...params }),
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('Failed to fetch forecast')
  return res.json()
}

export async function fetchBatchForecast(params?: {
  states?: string[]
  use_forecast_temps?: boolean
}): Promise<BatchForecastItem[]> {
  const res = await fetch(`${API_BASE}/batch_forecast`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params || {}),
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('Failed to fetch batch forecast')
  return res.json()
}

export async function fetchHospitals(
  lat: number,
  lon: number,
  radius_km: number = 25
): Promise<{ count: number; facilities: Hospital[] }> {
  const res = await fetch(
    `${API_BASE}/hospitals?lat=${lat}&lon=${lon}&radius_km=${radius_km}`,
    { cache: 'no-store' }
  )
  if (!res.ok) throw new Error('Failed to fetch hospitals')
  return res.json()
}

export async function fetchGeocode(query: string): Promise<GeocodingResult> {
  const res = await fetch(
    `${API_BASE}/search?q=${encodeURIComponent(query)}`,
    { cache: 'no-store' }
  )
  if (!res.ok) throw new Error('Failed to geocode query')
  return res.json()
}

export async function fetchAIGuidance(params: {
  risk: string
  wili_pred: number
  location: {
    city?: string
    state_abbr?: string
  }
  audience?: string
  temperature_context?: string
}): Promise<AIGuidance> {
  const res = await fetch(`${API_BASE}/ai/guidance`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
    cache: 'no-store',
  })
  if (!res.ok) throw new Error('Failed to fetch AI guidance')
  return res.json()
}
