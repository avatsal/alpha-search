"use client";

import { useEffect, useState, useRef, useCallback } from "react";
import { Network, ChevronRight, Target, Shield, TrendingUp } from "lucide-react";

const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function authHeaders(): HeadersInit {
  try {
    const token = typeof window !== "undefined" ? localStorage.getItem("alpha_token") : null;
    if (token) return { Authorization: `Bearer ${token}` };
  } catch {}
  return {};
}

// ─── Types ────────────────────────────────────────────────────────────────────

interface GraphNode {
  id: string;
  node_type: string;
  label: string;
  properties: string;
  family_id: string;
}

interface GraphEdge {
  id: number;
  source_id: string;
  target_id: string;
  edge_type: string;
  weight: number;
}

interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
  family_name: string;
}

interface EstateGap {
  item: string;
  points_if_fixed: number;
}

interface EstateScore {
  score: number;
  max: number;
  grade: string;
  gaps: EstateGap[];
}

interface ExposureBreakdown {
  entity: string;
  entity_type: string;
  amount_cr: number;
  sources: { asset: string; type: string; amount: number }[];
}

interface ExposureData {
  total_exposure_cr: number;
  dimension: string;
  value: string;
  breakdown: ExposureBreakdown[];
}

// ─── Node colors ──────────────────────────────────────────────────────────────

const NODE_COLORS: Record<string, string> = {
  family: "var(--gold)",
  individual: "#3b82f6",
  legal_entity: "#8b5cf6",
  holding: "#06b6d4",
  equity: "#22c55e",
  pms: "#f97316",
  aif: "#ec4899",
  fd: "#84cc16",
  insurance: "#64748b",
  goal: "#a78bfa",
};

const EDGE_COLORS: Record<string, string> = {
  member_of: "#3b82f6",
  owns: "#22c55e",
  trustee_of: "#8b5cf6",
  beneficiary_of: "#a78bfa",
  nominee_of: "#f97316",
  poa_holder: "#06b6d4",
  has_goal: "#a78bfa",
};

// ─── SVG Graph ────────────────────────────────────────────────────────────────

function getNodePosition(
  index: number,
  total: number,
  radius: number,
  cx: number,
  cy: number
): { x: number; y: number } {
  if (total === 1) return { x: cx, y: cy };
  const angle = (2 * Math.PI * index) / total - Math.PI / 2;
  return { x: cx + radius * Math.cos(angle), y: cy + radius * Math.sin(angle) };
}

interface SVGGraphProps {
  data: GraphData;
  onNodeClick: (node: GraphNode) => void;
  selectedNodeId: string | null;
}

function SVGGraph({ data, onNodeClick, selectedNodeId }: SVGGraphProps) {
  const [tooltip, setTooltip] = useState<{ x: number; y: number; node: GraphNode } | null>(null);
  const svgRef = useRef<SVGSVGElement>(null);

  const W = 700;
  const H = 500;
  const CX = W / 2;
  const CY = H / 2;

  // Layout: family center, entities ring 1 (r=150), assets ring 2 (r=280)
  const nodeTypes = ["family", "individual", "legal_entity", "goal"];
  const assetTypes = ["holding", "equity", "pms", "aif", "fd", "insurance"];

  const centerNodes = data.nodes.filter((n) => n.node_type === "family");
  const ring1Nodes = data.nodes.filter((n) => ["individual", "legal_entity", "goal"].includes(n.node_type));
  const ring2Nodes = data.nodes.filter((n) => assetTypes.includes(n.node_type));

  const positions = new Map<string, { x: number; y: number }>();
  centerNodes.forEach((n, i) => positions.set(n.id, getNodePosition(i, centerNodes.length, 0, CX, CY)));
  ring1Nodes.forEach((n, i) => positions.set(n.id, getNodePosition(i, ring1Nodes.length, 150, CX, CY)));
  ring2Nodes.forEach((n, i) => positions.set(n.id, getNodePosition(i, ring2Nodes.length, 270, CX, CY)));

  const getNodeRadius = (type: string) => {
    if (type === "family") return 22;
    if (["individual", "legal_entity"].includes(type)) return 16;
    return 11;
  };

  return (
    <div className="relative w-full" style={{ height: H }}>
      <svg ref={svgRef} width="100%" height={H} viewBox={`0 0 ${W} ${H}`}>
        {/* Edges */}
        {data.edges.map((edge) => {
          const src = positions.get(edge.source_id);
          const tgt = positions.get(edge.target_id);
          if (!src || !tgt) return null;
          const color = EDGE_COLORS[edge.edge_type] ?? "#334155";
          const isHighlighted =
            selectedNodeId === edge.source_id || selectedNodeId === edge.target_id;
          return (
            <g key={edge.id}>
              <line
                x1={src.x} y1={src.y} x2={tgt.x} y2={tgt.y}
                stroke={isHighlighted ? color : "rgba(255,255,255,0.1)"}
                strokeWidth={isHighlighted ? 2 : 1}
                strokeDasharray={edge.edge_type === "beneficiary_of" ? "4 3" : undefined}
              />
              {/* Edge label */}
              {isHighlighted && (
                <text
                  x={(src.x + tgt.x) / 2}
                  y={(src.y + tgt.y) / 2 - 4}
                  textAnchor="middle"
                  fontSize={8}
                  fill={color}
                  opacity={0.8}
                >
                  {edge.edge_type.replace(/_/g, " ")}
                </text>
              )}
            </g>
          );
        })}

        {/* Nodes */}
        {data.nodes.map((node) => {
          const pos = positions.get(node.id);
          if (!pos) return null;
          const color = NODE_COLORS[node.node_type] ?? "#94a3b8";
          const r = getNodeRadius(node.node_type);
          const isSelected = selectedNodeId === node.id;
          const shortLabel = node.label.length > 14 ? node.label.slice(0, 13) + "…" : node.label;

          return (
            <g
              key={node.id}
              style={{ cursor: "pointer" }}
              onClick={() => onNodeClick(node)}
              onMouseEnter={(e) => {
                const rect = svgRef.current?.getBoundingClientRect();
                if (rect) setTooltip({ x: pos.x, y: pos.y, node });
              }}
              onMouseLeave={() => setTooltip(null)}
            >
              {isSelected && (
                <circle cx={pos.x} cy={pos.y} r={r + 5} fill="transparent"
                  stroke={color} strokeWidth={2} opacity={0.5} />
              )}
              <circle
                cx={pos.x} cy={pos.y} r={r}
                fill={`${color}22`}
                stroke={color}
                strokeWidth={isSelected ? 2.5 : 1.5}
              />
              <text
                x={pos.x} y={pos.y + r + 12}
                textAnchor="middle"
                fontSize={9}
                fill="rgba(255,255,255,0.7)"
              >
                {shortLabel}
              </text>
              {/* Type icon text */}
              <text x={pos.x} y={pos.y + 4} textAnchor="middle" fontSize={9} fill={color} fontWeight="bold">
                {node.node_type[0].toUpperCase()}
              </text>
            </g>
          );
        })}
      </svg>

      {/* Tooltip */}
      {tooltip && (
        <div
          className="absolute pointer-events-none px-2.5 py-1.5 rounded-lg text-xs z-10"
          style={{
            left: (tooltip.x / W) * 100 + "%",
            top: (tooltip.y / H) * 100 + "%",
            transform: "translate(-50%, -120%)",
            background: "var(--bg-card)",
            border: "1px solid var(--border)",
            color: "var(--text-primary)",
            minWidth: 120,
          }}
        >
          <div className="font-semibold">{tooltip.node.label}</div>
          <div style={{ color: "var(--text-muted)" }} className="capitalize">{tooltip.node.node_type.replace(/_/g, " ")}</div>
        </div>
      )}
    </div>
  );
}

// ─── Legend ───────────────────────────────────────────────────────────────────

function GraphLegend() {
  const items = [
    { type: "family", label: "Family" },
    { type: "individual", label: "Individual" },
    { type: "legal_entity", label: "Legal Entity" },
    { type: "holding", label: "MF Holding" },
    { type: "equity", label: "Direct Equity" },
    { type: "pms", label: "PMS" },
    { type: "aif", label: "AIF" },
    { type: "fd", label: "Fixed Deposit" },
    { type: "goal", label: "Goal" },
  ];
  return (
    <div className="flex flex-wrap gap-2 px-4 pb-3">
      {items.map(({ type, label }) => (
        <span key={type} className="flex items-center gap-1.5 text-[10px]" style={{ color: "var(--text-muted)" }}>
          <span className="w-2.5 h-2.5 rounded-full" style={{ background: NODE_COLORS[type] ?? "#94a3b8" }} />
          {label}
        </span>
      ))}
    </div>
  );
}

// ─── Estate score gauge ───────────────────────────────────────────────────────

function EstateScorePanel({ score }: { score: EstateScore }) {
  const pct = (score.score / score.max) * 100;
  const gradeColor = score.grade === "A" ? "#22c55e" : score.grade === "B" ? "var(--gold)" : "#ef4444";
  return (
    <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
      <div className="flex items-center gap-2 mb-3">
        <Shield size={14} style={{ color: "var(--gold)" }} />
        <span className="text-xs font-semibold" style={{ color: "var(--text-primary)" }}>Estate Readiness</span>
      </div>
      <div className="flex items-end gap-3 mb-3">
        <div className="text-3xl font-bold" style={{ color: gradeColor }}>{score.score}</div>
        <div className="text-sm pb-0.5" style={{ color: "var(--text-muted)" }}>/ {score.max}</div>
        <div
          className="ml-auto text-lg font-black px-2 py-0.5 rounded"
          style={{ color: gradeColor, background: `${gradeColor}15`, border: `1px solid ${gradeColor}40` }}
        >
          {score.grade}
        </div>
      </div>
      {/* Progress bar */}
      <div className="w-full h-1.5 rounded-full mb-3" style={{ background: "var(--bg-surface)" }}>
        <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, background: gradeColor }} />
      </div>
      <div className="space-y-1.5">
        {score.gaps.slice(0, 3).map((gap, i) => (
          <div key={i} className="flex items-start gap-2 text-[10px]" style={{ color: "var(--text-muted)" }}>
            <span className="flex-shrink-0 mt-0.5 px-1 rounded" style={{ background: "rgba(239,68,68,0.1)", color: "#ef4444" }}>
              +{gap.points_if_fixed}
            </span>
            <span>{gap.item}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

// ─── Exposure panel ───────────────────────────────────────────────────────────

function ExposurePanel({ familyId }: { familyId: string }) {
  const [dimension, setDimension] = useState<"market_cap" | "sector">("market_cap");
  const [value, setValue] = useState("mid");
  const [data, setData] = useState<ExposureData | null>(null);
  const [loading, setLoading] = useState(false);

  const run = async () => {
    setLoading(true);
    try {
      const res = await fetch(
        `${BASE}/api/graph/${familyId}/exposure?dimension=${dimension}&value=${encodeURIComponent(value)}`,
        { headers: authHeaders() }
      );
      if (res.ok) setData(await res.json());
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
      <div className="flex items-center gap-2 mb-3">
        <TrendingUp size={14} style={{ color: "var(--gold)" }} />
        <span className="text-xs font-semibold" style={{ color: "var(--text-primary)" }}>Exposure Analysis</span>
      </div>
      <div className="flex gap-2 mb-3">
        <select
          value={dimension}
          onChange={(e) => setDimension(e.target.value as "market_cap" | "sector")}
          className="flex-1 text-xs rounded-lg px-2 py-1.5"
          style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", color: "var(--text-primary)" }}
        >
          <option value="market_cap">Market Cap</option>
          <option value="sector">Sector</option>
        </select>
        <input
          value={value}
          onChange={(e) => setValue(e.target.value)}
          placeholder={dimension === "market_cap" ? "mid / large / small" : "IT / Banking"}
          className="flex-1 text-xs rounded-lg px-2 py-1.5"
          style={{ background: "var(--bg-surface)", border: "1px solid var(--border)", color: "var(--text-primary)" }}
        />
        <button
          onClick={run}
          disabled={loading}
          className="px-3 py-1.5 rounded-lg text-xs font-semibold transition-opacity hover:opacity-80"
          style={{ background: "var(--gold-dim)", color: "var(--gold)", border: "1px solid rgba(240,180,41,0.3)" }}
        >
          {loading ? "…" : "Run"}
        </button>
      </div>
      {data && (
        <div>
          <div className="text-sm font-bold mb-2" style={{ color: "var(--text-primary)" }}>
            Total: ₹{data.total_exposure_cr.toFixed(2)} Cr
          </div>
          <div className="space-y-2">
            {data.breakdown.map((b, i) => (
              <div key={i} className="text-[10px] p-2 rounded-lg" style={{ background: "var(--bg-surface)", border: "1px solid var(--border)" }}>
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium" style={{ color: "var(--text-primary)" }}>{b.entity}</span>
                  <span style={{ color: "var(--gold)" }}>₹{b.amount_cr.toFixed(2)} Cr</span>
                </div>
                <div style={{ color: "var(--text-muted)" }}>
                  {b.sources.map((s, j) => (
                    <span key={j} className="mr-2">{s.asset} ({s.type === "mf_lookahead" ? "look-through" : "direct"})</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

// ─── Main component ───────────────────────────────────────────────────────────

export default function GraphClient({ familyId }: { familyId: string }) {
  const [graphData, setGraphData] = useState<GraphData | null>(null);
  const [estateScore, setEstateScore] = useState<EstateScore | null>(null);
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      try {
        const [gRes, eRes] = await Promise.all([
          fetch(`${BASE}/api/graph/${familyId}`, { headers: authHeaders() }),
          fetch(`${BASE}/api/graph/${familyId}/estate_score`, { headers: authHeaders() }),
        ]);
        if (gRes.ok) setGraphData(await gRes.json());
        else setError("Graph data not available for this family");
        if (eRes.ok) setEstateScore(await eRes.json());
      } catch {
        setError("Failed to load graph data");
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [familyId]);

  const handleNodeClick = useCallback((node: GraphNode) => {
    setSelectedNode(prev => prev?.id === node.id ? null : node);
  }, []);

  const nodeProps = selectedNode ? JSON.parse(selectedNode.properties || "{}") : null;

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-sm animate-pulse" style={{ color: "var(--text-muted)" }}>Loading knowledge graph…</div>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4 p-6" style={{ maxWidth: 1200 }}>
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: "var(--gold-dim)", border: "1px solid rgba(240,180,41,0.3)" }}>
          <Network size={20} style={{ color: "var(--gold)" }} />
        </div>
        <div>
          <h1 className="text-lg font-bold" style={{ color: "var(--text-primary)" }}>
            Knowledge Graph
          </h1>
          <p className="text-xs" style={{ color: "var(--text-muted)" }}>
            {graphData?.family_name ?? familyId} · {graphData?.nodes.length ?? 0} nodes · {graphData?.edges.length ?? 0} edges
          </p>
        </div>
      </div>

      {error && (
        <div className="rounded-xl p-4 text-sm" style={{ background: "rgba(239,68,68,0.1)", border: "1px solid rgba(239,68,68,0.2)", color: "#f87171" }}>
          {error} — Graph nodes are only seeded for Sharma and Oberoi families.
        </div>
      )}

      <div className="flex gap-4">
        {/* Graph canvas */}
        <div className="flex-1 rounded-xl overflow-hidden" style={{ background: "var(--bg-card)", border: "1px solid var(--border)" }}>
          {graphData && graphData.nodes.length > 0 ? (
            <>
              <SVGGraph
                data={graphData}
                onNodeClick={handleNodeClick}
                selectedNodeId={selectedNode?.id ?? null}
              />
              <GraphLegend />
            </>
          ) : (
            <div className="flex items-center justify-center h-64 text-sm" style={{ color: "var(--text-muted)" }}>
              No graph data for this family. Detailed graphs are available for Sharma and Oberoi families.
            </div>
          )}
        </div>

        {/* Right panels */}
        <div className="w-72 flex flex-col gap-4">
          {/* Node detail */}
          {selectedNode && (
            <div className="rounded-xl p-4" style={{ background: "var(--bg-card)", border: "1px solid rgba(240,180,41,0.25)" }}>
              <div className="flex items-center gap-2 mb-3">
                <div className="w-3 h-3 rounded-full" style={{ background: NODE_COLORS[selectedNode.node_type] ?? "#94a3b8" }} />
                <span className="text-xs font-semibold capitalize" style={{ color: "var(--text-primary)" }}>
                  {selectedNode.node_type.replace(/_/g, " ")}
                </span>
              </div>
              <div className="text-sm font-bold mb-2" style={{ color: "var(--text-primary)" }}>{selectedNode.label}</div>
              {nodeProps && Object.keys(nodeProps).length > 0 && (
                <div className="space-y-1">
                  {Object.entries(nodeProps).map(([k, v]) => (
                    <div key={k} className="flex items-center justify-between text-[10px]">
                      <span style={{ color: "var(--text-muted)" }} className="capitalize">{k.replace(/_/g, " ")}</span>
                      <span style={{ color: "var(--text-secondary)" }}>{String(v)}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Estate score */}
          {estateScore && <EstateScorePanel score={estateScore} />}

          {/* Exposure analysis */}
          {graphData && graphData.nodes.length > 0 && <ExposurePanel familyId={familyId} />}
        </div>
      </div>
    </div>
  );
}
