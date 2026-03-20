import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LineChart, Line, Cell,
} from 'recharts'
import { Loader2 } from 'lucide-react'
import { useMetrics } from '../hooks/useMetrics'
import { formatLatency } from '../utils/formatters'

const LATENCY_COLORS = ['#10b981', '#3b82f6', '#06b6d4', '#f59e0b', '#ef4444', '#dc2626']

const CARD_STYLES = [
  { gradient: 'bg-gradient-to-br from-emerald-900/30 to-emerald-800/10 border-emerald-700/40', text: 'text-emerald-400' },
  { gradient: 'bg-gradient-to-br from-yellow-900/30 to-yellow-800/10 border-yellow-700/40',   text: 'text-yellow-400'  },
  { gradient: 'bg-gradient-to-br from-red-900/30 to-red-800/10 border-red-700/40',            text: 'text-red-400'     },
]

function MetricCard({ label, value, sublabel, styleIdx }) {
  const s = CARD_STYLES[styleIdx]
  return (
    <div className={`rounded-xl p-6 border text-center transition-all duration-300 hover:scale-[1.02] hover:shadow-xl ${s.gradient}`}>
      <div className={`font-mono text-4xl font-bold mb-1 ${s.text}`}>{value}</div>
      <div className="text-white font-medium">{label}</div>
      {sublabel && <div className="text-gray-400 text-sm mt-1">{sublabel}</div>}
    </div>
  )
}

function Spinner() {
  return (
    <div className="flex items-center justify-center h-48">
      <Loader2 size={36} className="text-blue-400 animate-spin" />
    </div>
  )
}

function ChartCard({ title, children, borderColor = 'border-l-blue-500', loading }) {
  return (
    <div className={`bg-gray-800 rounded-xl p-5 border border-gray-700 border-l-4 ${borderColor}
                     hover:border-gray-600 transition-all duration-300`}>
      <h2 className="text-white font-semibold mb-4">{title}</h2>
      {loading ? <Spinner /> : children}
    </div>
  )
}

const tooltipStyle = {
  backgroundColor: '#1f2937',
  border: '1px solid #374151',
  borderRadius: '8px',
  color: '#f9fafb',
  fontSize: '13px',
}

export default function PerformancePanel() {
  const { data: latency, loading: l1 } = useMetrics('/api/analytics/performance/latency')
  const { data: volume,  loading: l2 } = useMetrics('/api/analytics/requests/volume', { hours: 24 })

  const latencyBarData = latency
    ? [
        { label: 'Min', ms: latency.min },
        { label: 'P50', ms: latency.p50 },
        { label: 'Avg', ms: Math.round(latency.avg) },
        { label: 'P95', ms: latency.p95 },
        { label: 'P99', ms: latency.p99 },
        { label: 'Max', ms: latency.max },
      ]
    : []

  return (
    <div className="p-6 space-y-6 animate-fade-in">
      {/* Percentile Cards */}
      {l1 ? <Spinner /> : (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <MetricCard label="P50 Latency" sublabel="Median"           value={formatLatency(latency?.p50)} styleIdx={0} />
          <MetricCard label="P95 Latency" sublabel="95th percentile"  value={formatLatency(latency?.p95)} styleIdx={1} />
          <MetricCard label="P99 Latency" sublabel="99th percentile"  value={formatLatency(latency?.p99)} styleIdx={2} />
        </div>
      )}

      {/* Stats row */}
      {!l1 && latency && (
        <div className="grid grid-cols-3 gap-3">
          {[
            { label: 'Min', value: formatLatency(latency.min) },
            { label: 'Average', value: `${Math.round(latency.avg).toLocaleString()}ms` },
            { label: 'Max', value: formatLatency(latency.max) },
          ].map(({ label, value }) => (
            <div key={label} className="bg-gray-800 border border-gray-700 rounded-lg p-3 text-center">
              <div className="text-gray-400 text-xs mb-1">{label}</div>
              <div className="text-white font-mono font-semibold text-sm">{value}</div>
            </div>
          ))}
        </div>
      )}

      {/* Latency Distribution */}
      <ChartCard title="Latency Distribution" borderColor="border-l-yellow-500" loading={l1}>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={latencyBarData} barSize={40}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis dataKey="label" tick={{ fill: '#9ca3af', fontSize: 12 }} />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} tickFormatter={v => `${v}ms`} />
            <Tooltip
              contentStyle={tooltipStyle}
              formatter={v => [`${v.toLocaleString()}ms`, 'Latency']}
            />
            <Bar dataKey="ms" radius={[4, 4, 0, 0]}>
              {latencyBarData.map((_, i) => (
                <Cell key={i} fill={LATENCY_COLORS[i]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </ChartCard>

      {/* Request Volume */}
      <ChartCard title="Request Volume (Last 24h)" borderColor="border-l-purple-500" loading={l2}>
        <ResponsiveContainer width="100%" height={220}>
          <LineChart data={volume ?? []}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="hour"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              tickFormatter={h => h.split(' ')[1]}
            />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} allowDecimals={false} />
            <Tooltip contentStyle={tooltipStyle} formatter={v => [v, 'Requests']} />
            <Line
              type="monotone" dataKey="requests" stroke="#8b5cf6"
              strokeWidth={2} dot={{ fill: '#8b5cf6', r: 4 }} activeDot={{ r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>
    </div>
  )
}
