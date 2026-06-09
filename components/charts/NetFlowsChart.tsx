'use client';

import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Cell, ReferenceLine } from 'recharts';

interface FlowPoint { month: string; net_flows: number }

function CustomTooltip({ active, payload, label }: { active?: boolean; payload?: { value: number }[]; label?: string }) {
  if (!active || !payload?.length) return null;
  const v = payload[0].value;
  return (
    <div className="px-3 py-2 rounded-lg text-sm shadow-xl"
         style={{ background: 'var(--bg-card)', border: '1px solid var(--border)' }}>
      <div className="font-medium mb-1" style={{ color: 'var(--text-secondary)' }}>{label}</div>
      <div className="font-semibold" style={{ color: v >= 0 ? '#22c55e' : '#ef4444' }}>
        {v >= 0 ? '+' : ''}₹{v.toFixed(1)} Cr
      </div>
    </div>
  );
}

export default function NetFlowsChart({ data }: { data: FlowPoint[] }) {
  return (
    <ResponsiveContainer width="100%" height={180}>
      <BarChart data={data} margin={{ top: 4, right: 4, left: -12, bottom: 0 }} barSize={16}>
        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
        <ReferenceLine y={0} stroke="rgba(255,255,255,0.1)" />
        <XAxis dataKey="month" tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} />
        <YAxis tick={{ fill: '#4a5568', fontSize: 11 }} tickLine={false} axisLine={false} tickFormatter={v => `${v}`} />
        <Tooltip content={<CustomTooltip />} cursor={{ fill: 'rgba(255,255,255,0.03)' }} />
        <Bar dataKey="net_flows" radius={[3, 3, 0, 0]}>
          {data.map((entry, i) => (
            <Cell key={i} fill={entry.net_flows >= 0 ? 'rgba(34,197,94,0.7)' : 'rgba(239,68,68,0.7)'} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
