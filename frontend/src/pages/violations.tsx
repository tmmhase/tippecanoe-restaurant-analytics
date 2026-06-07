import { useEffect, useState } from 'react';
import { ViolationsBarChart, TrendLineChart } from '@/components/Charts';
import { api } from '@/lib/api';

export default function ViolationsPage() {
  const [violations, setViolations] = useState<
    Array<{ description: string; count: number; critical_count: number }>
  >([]);
  const [trends, setTrends] = useState<Array<{ period: string; pass_rate: number; total_inspections: number }>>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getTopViolations(), api.getTrends()])
      .then(([v, t]) => {
        setViolations(v.violations);
        setTotal(v.total_violations);
        setTrends(t.trends);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="text-slate-500">Loading violations...</p>;

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Violations Analysis</h2>
        <p className="text-slate-500">{total} total violations recorded</p>
      </div>

      <div className="card">
        <h3 className="mb-4 text-lg font-semibold">Top Violations</h3>
        <ViolationsBarChart data={violations} />
      </div>

      <div className="card">
        <h3 className="mb-4 text-lg font-semibold">Compliance Trends</h3>
        <TrendLineChart data={trends} />
      </div>
    </div>
  );
}
