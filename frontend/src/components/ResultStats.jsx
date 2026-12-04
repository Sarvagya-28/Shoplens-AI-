import { Clock, Database, Gauge, Layers3 } from 'lucide-react';

export default function ResultStats({ response }) {
  const stats = [
    { label: 'Latency', value: `${response.latency_ms} ms`, icon: Clock, color: 'text-teal' },
    { label: 'Results', value: response.results.length, icon: Layers3, color: 'text-coral' },
    { label: 'Index', value: response.index_backend, icon: Database, color: 'text-grape' },
    { label: 'Mode', value: response.mode, icon: Gauge, color: 'text-amber' },
  ];

  return (
    <div className="mb-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      {stats.map(({ label, value, icon: Icon, color }) => (
        <div key={label} className="rounded-md border border-slate-200 bg-white p-4">
          <div className="flex items-center justify-between gap-3">
            <span className="text-xs font-semibold uppercase text-slate-500">{label}</span>
            <Icon className={`h-4 w-4 ${color}`} />
          </div>
          <p className="mt-2 truncate text-lg font-semibold text-graphite" title={String(value)}>
            {value}
          </p>
        </div>
      ))}
    </div>
  );
}

