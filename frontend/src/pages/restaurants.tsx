import { useEffect, useState } from 'react';
import RiskBadge from '@/components/RiskBadge';
import { api, Restaurant } from '@/lib/api';

export default function RestaurantsPage() {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([]);
  const [search, setSearch] = useState('');
  const [cityFilter, setCityFilter] = useState('');
  const [riskFilter, setRiskFilter] = useState('');
  const [loading, setLoading] = useState(true);

  const loadRestaurants = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (cityFilter) params.set('city', cityFilter);
    if (riskFilter) params.set('risk_level', riskFilter);
    params.set('limit', '100');

    api
      .getRestaurants(params.toString())
      .then(setRestaurants)
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadRestaurants();
  }, []);

  const cities = [...new Set(restaurants.map((r) => r.city))].sort();

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Restaurants</h2>
        <p className="text-slate-500">Search and filter food establishments</p>
      </div>

      <div className="card">
        <div className="flex flex-wrap gap-4">
          <input
            type="text"
            placeholder="Search name or address..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-1 focus:ring-primary-500"
          />
          <select
            value={cityFilter}
            onChange={(e) => setCityFilter(e.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm"
          >
            <option value="">All Cities</option>
            {cities.map((c) => (
              <option key={c} value={c}>
                {c}
              </option>
            ))}
          </select>
          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm"
          >
            <option value="">All Risk Levels</option>
            <option value="Low Risk">Low Risk</option>
            <option value="Medium Risk">Medium Risk</option>
            <option value="High Risk">High Risk</option>
          </select>
          <button
            onClick={loadRestaurants}
            className="rounded-lg bg-primary-600 px-6 py-2 text-sm font-medium text-white hover:bg-primary-700"
          >
            Search
          </button>
        </div>
      </div>

      {loading ? (
        <p className="text-slate-500">Loading...</p>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
          <table className="min-w-full divide-y divide-slate-200">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">Name</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">City</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">Category</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">Inspections</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">Pass Rate</th>
                <th className="px-6 py-3 text-left text-xs font-medium uppercase text-slate-500">Risk</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {restaurants.map((r) => (
                <tr key={r.restaurant_id} className="hover:bg-slate-50">
                  <td className="px-6 py-4">
                    <div className="font-medium text-slate-900">{r.name}</div>
                    <div className="text-xs text-slate-400">{r.address}</div>
                  </td>
                  <td className="px-6 py-4 text-sm">{r.city}</td>
                  <td className="px-6 py-4 text-sm">{r.category}</td>
                  <td className="px-6 py-4 text-sm">{r.total_inspections}</td>
                  <td className="px-6 py-4 text-sm">
                    {r.pass_rate != null ? `${r.pass_rate}%` : '—'}
                  </td>
                  <td className="px-6 py-4">
                    <RiskBadge level={r.risk_level} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
