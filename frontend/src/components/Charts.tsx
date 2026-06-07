import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

const COLORS = ['#3b82f6', '#22c55e', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4'];

export function PassRateBarChart({
  data,
}: {
  data: Array<{ city?: string; category?: string; pass_rate: number }>;
}) {
  const chartData = data.slice(0, 10).map((d) => ({
    name: d.city || d.category || 'Unknown',
    passRate: d.pass_rate,
  }));

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={chartData}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="name" tick={{ fontSize: 12 }} angle={-20} textAnchor="end" height={60} />
        <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Bar dataKey="passRate" fill="#3b82f6" name="Pass Rate %" radius={[4, 4, 0, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function TrendLineChart({
  data,
}: {
  data: Array<{ period: string; pass_rate: number; total_inspections: number }>;
}) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="period" tick={{ fontSize: 11 }} />
        <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Legend />
        <Line
          type="monotone"
          dataKey="pass_rate"
          stroke="#22c55e"
          strokeWidth={2}
          name="Pass Rate %"
          dot={{ r: 3 }}
        />
        <Line
          type="monotone"
          dataKey="total_inspections"
          stroke="#3b82f6"
          strokeWidth={2}
          name="Inspections"
          dot={{ r: 3 }}
        />
      </LineChart>
    </ResponsiveContainer>
  );
}

export function ViolationsBarChart({
  data,
}: {
  data: Array<{ description: string; count: number; critical_count: number }>;
}) {
  const chartData = data.slice(0, 10).map((d) => ({
    name: d.description.length > 30 ? d.description.slice(0, 30) + '…' : d.description,
    count: d.count,
    critical: d.critical_count,
  }));

  return (
    <ResponsiveContainer width="100%" height={350}>
      <BarChart data={chartData} layout="vertical">
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis type="number" tick={{ fontSize: 12 }} />
        <YAxis dataKey="name" type="category" width={180} tick={{ fontSize: 11 }} />
        <Tooltip />
        <Legend />
        <Bar dataKey="count" fill="#3b82f6" name="Total" radius={[0, 4, 4, 0]} />
        <Bar dataKey="critical" fill="#ef4444" name="Critical" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

export function RiskDistributionPie({
  data,
}: {
  data: Array<{ name: string; value: number }>;
}) {
  return (
    <ResponsiveContainer width="100%" height={280}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          paddingAngle={3}
          dataKey="value"
          label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
        >
          {data.map((_, index) => (
            <Cell key={index} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip />
      </PieChart>
    </ResponsiveContainer>
  );
}

export function RiskScoreBarChart({
  data,
}: {
  data: Array<{ name: string; score: number; level: string }>;
}) {
  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data.slice(0, 15)}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
        <XAxis dataKey="name" tick={{ fontSize: 10 }} angle={-30} textAnchor="end" height={80} />
        <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
        <Tooltip />
        <Bar dataKey="score" name="Risk Score" radius={[4, 4, 0, 0]}>
          {data.slice(0, 15).map((entry, index) => (
            <Cell
              key={index}
              fill={
                entry.level === 'Low Risk'
                  ? '#22c55e'
                  : entry.level === 'Medium Risk'
                    ? '#f59e0b'
                    : '#ef4444'
              }
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
