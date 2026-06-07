export default function RiskBadge({ level }: { level: string | null }) {
  if (!level) return <span className="text-slate-400">—</span>;

  const className =
    level === 'Low Risk'
      ? 'badge-low'
      : level === 'Medium Risk'
        ? 'badge-medium'
        : 'badge-high';

  return <span className={className}>{level}</span>;
}
