'use client';

import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

interface Slice { category: string; value: number; pct: number }

const COLORS = ['#8b5cf6', '#3b82f6', '#14b8a6', '#f0b429', '#22c55e', '#6b7280'];

function CustomTooltip({ active, payload }: { active?: boolean; payload?: { name: string; value: number; payload: Slice }[] }) {
  if (!active || !payload?.length) return null;
  const d = payload[0];
  return (
    <div className="px-3 py-2 rounded-lg text-sm shadow-xl"
         style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', color: 'var(--text-primary)' }}>
      <div className="font-medium">{d.name}</div>
      <div style={{ color: 'var(--gold)' }}>₹{d.value.toFixed(1)} Cr</div>
      <div style={{ color: 'var(--text-secondary)' }}>{d.payload.pct.toFixed(1)}%</div>
    </div>
  );
}

function CustomLabel(props: Record<string, number>) {
  const { cx, cy, midAngle, innerRadius, outerRadius, pct } = props;
  if (!pct || pct < 5) return null;
  const RADIAN = Math.PI / 180;
  const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
  const x = cx + radius * Math.cos(-midAngle * RADIAN);
  const y = cy + radius * Math.sin(-midAngle * RADIAN);
  return (
    <text x={x} y={y} fill="#e8eaf6" textAnchor="middle" dominantBaseline="central" fontSize={11} fontWeight={500}>
      {pct.toFixed(0)}%
    </text>
  );
}

export default function AllocationChart({ data }: { data: Slice[] }) {
  return (
    <ResponsiveContainer width="100%" height={220}>
      <PieChart>
        <Pie data={data} cx="50%" cy="50%" innerRadius={55} outerRadius={85}
             dataKey="value" nameKey="category" paddingAngle={2} labelLine={false}
             label={(props) => <CustomLabel {...(props as unknown as Record<string, number>)} />}>
          {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} stroke="transparent" />)}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend iconType="circle" iconSize={8}
          formatter={(v) => <span style={{ color: 'var(--text-secondary)', fontSize: 11 }}>{v}</span>} />
      </PieChart>
    </ResponsiveContainer>
  );
}
