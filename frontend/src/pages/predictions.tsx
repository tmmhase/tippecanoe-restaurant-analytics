import { useEffect, useState } from 'react';
import { RiskDistributionPie, RiskScoreBarChart } from '@/components/Charts';
import RiskBadge from '@/components/RiskBadge';
import { api, Prediction, RiskScore } from '@/lib/api';

export default function PredictionsPage() {
  const [predictions, setPredictions] = useState<Prediction[]>([]);
  const [riskScores, setRiskScores] = useState<RiskScore[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.getPredictions(), api.getRiskScores()])
      .then(([p, r]) => {
        setPredictions(p);
        setRiskScores(r);
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p className="text-slate-500">Loading predictions...</p>;

  const riskDistribution = ['Low Risk', 'Medium Risk', 'High Risk'].map((level) => ({
    name: level,
    value: riskScores.filter((r) => r.risk_level === level).length,
  }));

  const riskChartData = riskScores
    .sort((a, b) => a.risk_score - b.risk_score)
    .slice(0, 15)
    .map((r) => ({
      name: (r.restaurant_name || `ID ${r.restaurant_id}`).slice(0, 20),
      score: Number(r.risk_score),
      level: r.risk_level,
    }));

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Predictions & Risk Scores</h2>
        <p className="text-slate-500">ML-powered failure predictions and risk assessments</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Risk Level Distribution</h3>
          <RiskDistributionPie data={riskDistribution} />
        </div>
        <div className="card">
          <h3 className="mb-4 text-lg font-semibold">Lowest Risk Scores</h3>
          <RiskScoreBarChart data={riskChartData} />
        </div>
      </div>

      <div className="card">
        <h3 className="mb-4 text-lg font-semibold">Failure Predictions</h3>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200">
            <thead className="bg-slate-50">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Restaurant</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">City</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Failure Prob.</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Predicted</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Risk Level</th>
                <th className="px-4 py-3 text-left text-xs font-medium uppercase text-slate-500">Model</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {predictions.slice(0, 25).map((p) => (
                <tr key={p.prediction_id} className="hover:bg-slate-50">
                  <td className="px-4 py-3 font-medium">{p.restaurant_name}</td>
                  <td className="px-4 py-3 text-sm">{p.city}</td>
                  <td className="px-4 py-3">
                    <span
                      className={
                        Number(p.failure_probability) > 0.5
                          ? 'font-semibold text-red-600'
                          : 'text-green-600'
                      }
                    >
                      {(Number(p.failure_probability) * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm">{p.predicted_result}</td>
                  <td className="px-4 py-3">
                    <RiskBadge level={p.risk_level} />
                  </td>
                  <td className="px-4 py-3 text-xs text-slate-400">{p.model_name}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
