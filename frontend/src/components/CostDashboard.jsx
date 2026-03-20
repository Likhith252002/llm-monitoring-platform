import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
} from 'recharts'
import { DollarSign, Hash, TrendingUp, Calendar, Loader2, Database } from 'lucide-react'
import { useMetrics } from '../hooks/useMetrics'
import { formatCurrency } from '../utils/formatters'

const COLORS = ['#3b82f6', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b', '#ef4444']

const CARD_STYLES = [
  {
    gradient: 'bg-gradient-to-br from-blue-900/30 to-blue-800/10 border-blue-700/40',
    icon: 'bg-blue-500/20', text: 'text-blue-400',
  },
  {
    gradient: 'bg-gradient-to-br from-purple-900/30 to-purple-800/10 border-purple-700/40',
    icon: 'bg-purple-500/20', text: 'text-purple-400',
  },
  {
    gradient: 'bg-gradient-to-br from-cyan-900/30 to-cyan-800/10 border-cyan-700/40',
    icon: 'bg-cyan-500/20', text: 'text-cyan-400',
  },
  {
    gradient: 'bg-gradient-to-br from-emerald-900/30 to-emerald-800/10 border-emerald-700/40',
    icon: 'bg-emerald-500/20', text: 'text-emerald-400',
  },
]

function SummaryCard({ icon: Icon, label, value, styleIdx }) {
  const s = CARD_STYLES[styleIdx]
  return (
    <div className={`rounded-xl p-5 border transition-all duration-300 hover:scale-[1.02] hover:shadow-xl ${s.gradient}`}>
      <div className="flex items-center gap-3 mb-3">
        <div className={`p-2 rounded-lg ${s.icon}`}>
          <Icon size={18} className={s.text} />
        </div>
        <span className="text-gray-400 text-sm">{label}</span>
      </div>
      <div className="font-mono text-2xl font-bold text-white">{value}</div>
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

export default function CostDashboard() {
  const { data: summary, loading: l1 } = useMetrics('/api/analytics/cost/summary')
  const { data: trends,  loading: l2 } = useMetrics('/api/analytics/cost/trends', { days: 30 })
  const { data: byModel, loading: l3 } = useMetrics('/api/analytics/cost/by-model')
  const { data: byProv,  loading: l4 } = useMetrics('/api/analytics/cost/by-provider')

  const today     = new Date().toISOString().split('T')[0]
  const todayCost = trends?.find(t => t.date === today)?.cost ?? 0

  // Empty state
  if (!l1 && summary?.total_requests === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-gray-400 gap-3">
        <Database size={48} className="text-gray-600" />
        <p className="text-lg font-medium">No data yet</p>
        <p className="text-sm">Make some LLM requests to see metrics!</p>
        <code className="mt-2 text-xs bg-gray-800 px-4 py-2 rounded-lg font-mono">
          POST /v1/chat/completions
        </code>
      </div>
    )
  }

  return (
    <div className="p-6 space-y-6 animate-fade-in">
      {/* Summary Cards */}
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {l1 ? <div className="col-span-4"><Spinner /></div> : (
          <>
            <SummaryCard icon={DollarSign}  label="Total Cost (30d)"   value={formatCurrency(summary?.total_cost)}           styleIdx={0} />
            <SummaryCard icon={Hash}        label="Total Requests"     value={summary?.total_requests?.toLocaleString() ?? '—'} styleIdx={1} />
            <SummaryCard icon={TrendingUp}  label="Avg Cost / Request" value={formatCurrency(summary?.avg_cost_per_request)}  styleIdx={2} />
            <SummaryCard icon={Calendar}    label="Today's Cost"       value={formatCurrency(todayCost)}                      styleIdx={3} />
          </>
        )}
      </div>

      {/* Cost Trends */}
      <ChartCard title="Cost Trends (Last 30 Days)" borderColor="border-l-blue-500" loading={l2}>
        <ResponsiveContainer width="100%" height={240}>
          <LineChart data={trends ?? []}>
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis
              dataKey="date"
              tick={{ fill: '#9ca3af', fontSize: 11 }}
              tickFormatter={d => { const [,m,day] = d.split('-'); return `${m}/${day}` }}
            />
            <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} tickFormatter={v => `$${v.toFixed(4)}`} />
            <Tooltip contentStyle={tooltipStyle} formatter={v => [formatCurrency(v), 'Cost']} />
            <Line type="monotone" dataKey="cost" stroke="#3b82f6" strokeWidth={2}
                  dot={{ fill: '#3b82f6', r: 4 }} activeDot={{ r: 6 }} />
          </LineChart>
        </ResponsiveContainer>
      </ChartCard>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Cost by Model */}
        <ChartCard title="Cost by Model" borderColor="border-l-purple-500" loading={l3}>
          <ResponsiveContainer width="100%" height={240}>
            <PieChart>
              <Pie
                data={byModel ?? []} dataKey="cost" nameKey="model"
                cx="50%" cy="50%" outerRadius={90} innerRadius={45}
                paddingAngle={3}
                label={({ name, percent }) =>
                  `${name.split('-').slice(-2).join('-')} ${(percent * 100).toFixed(0)}%`
                }
                labelLine={false}
              >
                {(byModel ?? []).map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip contentStyle={tooltipStyle} formatter={v => [formatCurrency(v), 'Cost']} />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>

        {/* Cost by Provider */}
        <ChartCard title="Cost by Provider" borderColor="border-l-cyan-500" loading={l4}>
          <ResponsiveContainer width="100%" height={240}>
            <BarChart data={byProv ?? []} barGap={4}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="provider" tick={{ fill: '#9ca3af', fontSize: 12 }} />
              <YAxis tick={{ fill: '#9ca3af', fontSize: 11 }} tickFormatter={v => `$${v.toFixed(2)}`} />
              <Tooltip
                contentStyle={tooltipStyle}
                formatter={(v, name) => [
                  name === 'cost' ? formatCurrency(v) : v.toLocaleString(),
                  name === 'cost' ? 'Cost' : 'Requests',
                ]}
              />
              <Legend wrapperStyle={{ color: '#9ca3af', fontSize: 12 }} />
              <Bar dataKey="cost"     fill="#3b82f6" radius={[4,4,0,0]} name="cost" />
              <Bar dataKey="requests" fill="#8b5cf6" radius={[4,4,0,0]} name="requests" />
            </BarChart>
          </ResponsiveContainer>

          {/* Provider % breakdown */}
          <div className="mt-4 space-y-2">
            {(byProv ?? []).map((p, i) => (
              <div key={p.provider} className="flex items-center gap-3 text-sm">
                <div className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: COLORS[i % COLORS.length] }} />
                <span className="text-gray-300 w-24 capitalize">{p.provider}</span>
                <div className="flex-1 bg-gray-700 rounded-full h-1.5">
                  <div
                    className="h-1.5 rounded-full transition-all duration-700"
                    style={{ width: `${p.percentage}%`, backgroundColor: COLORS[i % COLORS.length] }}
                  />
                </div>
                <span className="text-gray-400 font-mono w-12 text-right">{p.percentage.toFixed(1)}%</span>
              </div>
            ))}
          </div>
        </ChartCard>
      </div>
    </div>
  )
}
