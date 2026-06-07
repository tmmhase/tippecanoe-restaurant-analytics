const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchAPI<T>(endpoint: string): Promise<T> {
  const res = await fetch(`${API_URL}${endpoint}`);
  if (!res.ok) {
    throw new Error(`API error: ${res.status} ${res.statusText}`);
  }
  return res.json();
}

export interface KPIs {
  open_restaurants: number;
  total_inspections: number;
  overall_pass_rate: number;
  critical_violations: number;
  avg_risk_score: number | null;
  high_risk_count: number;
  repeat_offenders: number;
}

export interface PassRates {
  overall_pass_rate: number;
  overall_failure_rate: number;
  total_inspections: number;
  total_passes: number;
  total_failures: number;
  by_city: Array<{ city: string; total_inspections: number; passes: number; pass_rate: number }>;
  by_category: Array<{ category: string; total_inspections: number; passes: number; pass_rate: number }>;
}

export interface Restaurant {
  restaurant_id: number;
  name: string;
  address: string;
  city: string;
  state: string;
  zip_code: string | null;
  category: string | null;
  status: string;
  latitude: number | null;
  longitude: number | null;
  total_inspections: number;
  pass_rate: number | null;
  risk_score: number | null;
  risk_level: string | null;
  last_inspection_date: string | null;
}

export interface RiskScore {
  risk_score_id: number;
  restaurant_id: number;
  risk_score: number;
  risk_level: string;
  restaurant_name: string | null;
  city: string | null;
}

export interface Prediction {
  prediction_id: number;
  restaurant_id: number;
  failure_probability: number;
  predicted_result: string;
  model_name: string;
  restaurant_name: string | null;
  city: string | null;
  risk_score: number | null;
  risk_level: string | null;
}

export interface Hotspot {
  zip_code: string;
  city: string;
  latitude: number | null;
  longitude: number | null;
  restaurant_count: number;
  total_violations: number;
  critical_violations: number;
  violations_per_restaurant: number;
}

export const api = {
  getKPIs: () => fetchAPI<KPIs>('/analytics/kpis'),
  getPassRates: () => fetchAPI<PassRates>('/analytics/pass-rates'),
  getTopViolations: () => fetchAPI<{ violations: Array<{ description: string; count: number; critical_count: number }>; total_violations: number }>('/analytics/top-violations'),
  getTrends: () => fetchAPI<{ trends: Array<{ period: string; total_inspections: number; pass_rate: number }> }>('/analytics/trends'),
  getHotspots: () => fetchAPI<{ hotspots: Hotspot[] }>('/analytics/hotspots'),
  getRestaurants: (params?: string) => fetchAPI<Restaurant[]>(`/restaurants${params ? `?${params}` : ''}`),
  getRiskScores: () => fetchAPI<RiskScore[]>('/risk-scores'),
  getPredictions: () => fetchAPI<Prediction[]>('/predictions'),
  getViolations: () => fetchAPI<Array<{ violation_id: number; violation_description: string; critical_flag: boolean; restaurant_name: string | null }>>('/violations?limit=50'),
};
