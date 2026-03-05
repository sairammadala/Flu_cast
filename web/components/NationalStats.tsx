'use client'

import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { fetchBatchForecast } from '@/lib/api'
import { TrendingUp, TrendingDown, Activity } from 'lucide-react'

export default function NationalStats() {
  const { data: forecasts } = useQuery({
    queryKey: ['batch-forecast'],
    queryFn: () => fetchBatchForecast(),
    staleTime: 600000,
  })

  if (!forecasts || forecasts.length === 0) return null

  // Calculate risk distribution
  const lowCount = forecasts.filter(f => f.risk === 'Low').length
  const medCount = forecasts.filter(f => f.risk === 'Med').length
  const highCount = forecasts.filter(f => f.risk === 'High').length
  const total = forecasts.length

  // Calculate average WILI
  const avgWili = forecasts.reduce((sum, f) => sum + f.wili_pred, 0) / total

  // Find hotspots (top 3 highest risk states)
  const hotspots = [...forecasts]
    .sort((a, b) => b.wili_pred - a.wili_pred)
    .slice(0, 3)

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2 }}
      className="glass-card p-6 mb-6 bg-gradient-to-br from-slate-800/80 to-slate-900/80 border-slate-600/30"
    >
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="text-lg font-bold flex items-center gap-2">
            <Activity className="w-5 h-5 text-blue-400" />
            <span className="gradient-text">National Flu Intelligence</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1">Real-time snapshot • {total} states monitored</p>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 bg-blue-500/10 rounded-lg border border-blue-500/20">
          <TrendingUp className="w-4 h-4 text-blue-400" />
          <span className="text-sm font-semibold text-blue-300">
            Avg WILI: {avgWili.toFixed(2)}%
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Risk Distribution */}
        <div className="space-y-3">
          <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Risk Distribution</h4>
          
          <div className="flex items-center justify-between p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/20 hover:bg-emerald-500/15 transition-all">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-emerald-500"></div>
              <span className="text-sm font-medium text-emerald-300">Low Risk</span>
            </div>
            <div className="text-right">
              <p className="text-xl font-bold text-emerald-400">{lowCount}</p>
              <p className="text-xs text-slate-500">{((lowCount/total)*100).toFixed(0)}%</p>
            </div>
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-amber-500/10 border border-amber-500/20 hover:bg-amber-500/15 transition-all">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-amber-500"></div>
              <span className="text-sm font-medium text-amber-300">Med Risk</span>
            </div>
            <div className="text-right">
              <p className="text-xl font-bold text-amber-400">{medCount}</p>
              <p className="text-xs text-slate-500">{((medCount/total)*100).toFixed(0)}%</p>
            </div>
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg bg-red-500/10 border border-red-500/20 hover:bg-red-500/15 transition-all">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-red-500"></div>
              <span className="text-sm font-medium text-red-300">High Risk</span>
            </div>
            <div className="text-right">
              <p className="text-xl font-bold text-red-400">{highCount}</p>
              <p className="text-xs text-slate-500">{((highCount/total)*100).toFixed(0)}%</p>
            </div>
          </div>
        </div>

        {/* Hotspots */}
        <div className="md:col-span-2">
          <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">🔥 Top Hotspots</h4>
          <div className="space-y-2">
            {hotspots.map((state, i) => (
              <motion.div
                key={state.state_abbr}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.1 * i }}
                className="flex items-center justify-between p-3 rounded-lg bg-slate-800/50 border border-slate-700/50 hover:bg-slate-700/50 transition-all group cursor-pointer"
              >
                <div className="flex items-center gap-3">
                  <div className="w-8 h-8 rounded-full bg-gradient-to-br from-red-500 to-orange-500 flex items-center justify-center text-white font-bold text-sm">
                    #{i + 1}
                  </div>
                  <div>
                    <p className="font-semibold text-slate-100 group-hover:text-white transition-colors">
                      {state.state_name}
                    </p>
                    <p className="text-xs text-slate-500">{state.state_abbr}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-lg font-bold text-red-400">{state.wili_pred.toFixed(2)}%</p>
                  <span className={`risk-badge-${state.risk.toLowerCase()} text-xs px-2 py-0.5`}>
                    {state.risk}
                  </span>
                </div>
              </motion.div>
            ))}
          </div>
          <p className="text-xs text-slate-500 mt-3 italic">💡 Click any state on the map for detailed analysis</p>
        </div>
      </div>
    </motion.div>
  )
}
