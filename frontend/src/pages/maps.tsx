import { useEffect, useState } from 'react';
import MapView from '@/components/MapView';
import { api, Hotspot, Restaurant } from '@/lib/api';

export default function MapsPage() {
  const [hotspots, setHotspots] = useState<Hotspot[]>([]);
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [view, setView] = useState<'hotspots' | 'highrisk'>('hotspots');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getHotspots(), api.getRestaurants('limit=200')])
      .then(([h, r]) => {
        setHotspots(h.hotspots);
        setRestaurants(r);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="text-slate-500">Loading map data...</p>;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Geographic Analysis</h2>
          <p className="text-slate-500">Violation hotspots and high-risk restaurant locations</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setView('hotspots')}
            className={`rounded-lg px-4 py-2 text-sm font-medium ${
              view === 'hotspots'
                ? 'bg-primary-600 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            Violation Hotspots
          </button>
          <button
            onClick={() => setView('highrisk')}
            className={`rounded-lg px-4 py-2 text-sm font-medium ${
              view === 'highrisk'
                ? 'bg-primary-600 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
            }`}
          >
            High-Risk Restaurants
          </button>
        </div>
      </div>

      <MapView
        hotspots={hotspots}
        restaurants={restaurants}
        showHighRisk={view === 'highrisk'}
      />

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="card flex items-center gap-3">
          <div className="h-4 w-4 rounded-full bg-risk-low" />
          <span className="text-sm">Low violation density</span>
        </div>
        <div className="card flex items-center gap-3">
          <div className="h-4 w-4 rounded-full bg-risk-medium" />
          <span className="text-sm">Medium violation density</span>
        </div>
        <div className="card flex items-center gap-3">
          <div className="h-4 w-4 rounded-full bg-risk-high" />
          <span className="text-sm">High violation density / High risk</span>
        </div>
      </div>

      {view === 'hotspots' && (
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Top Hotspot Areas</h3>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Zip</th>
                  <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">City</th>
                  <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Restaurants</th>
                  <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Violations</th>
                  <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Per Restaurant</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {hotspots.slice(0, 10).map((h, i) => (
                  <tr key={i}>
                    <td className="px-4 py-3">{h.zip_code}</td>
                    <td className="px-4 py-3">{h.city}</td>
                    <td className="px-4 py-3">{h.restaurant_count}</td>
                    <td className="px-4 py-3">{h.total_violations}</td>
                    <td className="px-4 py-3">{h.violations_per_restaurant}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
