interface KPICardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  trend?: 'up' | 'down' | 'neutral';
  color?: 'blue' | 'green' | 'red' | 'amber';
}

const colorMap = {
  blue: 'border-l-primary-500',
  green: 'border-l-risk-low',
  red: 'border-l-risk-high',
  amber: 'border-l-risk-medium',
};

export default function KPICard({ title, value, subtitle, color = 'blue' }: KPICardProps) {
  return (
    <div className={`card border-l-4 ${colorMap[color]}`}>
      <p className="text-sm font-medium text-slate-500">{title}</p>
      <p className="mt-2 text-3xl font-bold text-slate-900">{value}</p>
      {subtitle && <p className="mt-1 text-xs text-slate-400">{subtitle}</p>}
    </div>
  );
}
