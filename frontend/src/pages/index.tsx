import { useEffect, useState } from 'react';
import KPICard from '@/components/KPICard';
import { PassRateBarChart, TrendLineChart } from '@/components/Charts';
import { api, KPIs, PassRates } from '@/lib/api';

export default function Dashboard() {
  const [kpis, setKpis] = useState<KPIs | null>(null);
  const [passRates, setPassRates] = useState<PassRates | null>(null);
  const [trends, setTrends] = useState<Array<{ period: string; pass_rate: number; total_inspections: number }>>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([api.getKPIs(), api.getPassRates(), api.getTrends()])
      .then(([k, p, t]) => {
        setKpis(k);
        setPassRates(p);
        setTrends(t.trends);
      })
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <div className="text-center text-slate-500">Loading dashboard...</div>;
  }

  if (error) {
    return (
      <div className="card border-l-4 border-l-risk-high">
        <h2 className="text-lg font-semibold text-red-700">Unable to load dashboard</h2>
        <p className="mt-2 text-sm text-slate-600">{error}</p>
        <p className="mt-2 text-xs text-slate-400">
          Ensure the backend API is running at {process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Dashboard Overview</h2>
        <p className="text-slate-500">Tippecanoe County restaurant health inspection analytics</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KPICard title="Open Restaurants" value={kpis?.open_restaurants ?? 0} color="blue" />
        <KPICard
          title="Pass Rate"
          value={`${kpis?.overall_pass_rate ?? 0}%`}
          subtitle={`${passRates?.total_passes ?? 0} of ${passRates?.total_inspections ?? 0} inspections`}
          color="green"
        />
        <KPICard title="Critical Violations" value={kpis?.critical_violations ?? 0} color="red" />
        <KPICard
          title="High Risk Restaurants"
          value={kpis?.high_risk_count ?? 0}
          subtitle={`Avg risk score: ${kpis?.avg_risk_score ?? 'N/A'}`}
          color="amber"
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Pass Rate by City</h3>
          {passRates?.by_city && passRates.by_city.length > 0 ? (
            <PassRateBarChart data={passRates.by_city} />
          ) : (
            <p className="text-slate-400">No data available</p>
          )}
        </div>
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Inspection Trends</h3>
          {trends.length > 0 ? (
            <TrendLineChart data={trends} />
          ) : (
            <p className="text-slate-400">No data available</p>
          )}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <KPICard title="Total Inspections" value={kpis?.total_inspections ?? 0} color="blue" />
        <KPICard
          title="Failure Rate"
          value={`${passRates?.overall_failure_rate ?? 0}%`}
          color="red"
        />
        <KPICard title="Repeat Offenders" value={kpis?.repeat_offenders ?? 0} color="amber" />
      </div>
    </div>
  );
}
