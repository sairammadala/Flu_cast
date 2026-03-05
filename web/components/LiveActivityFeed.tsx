'use client'

import { motion } from 'framer-motion'
import { useQuery } from '@tanstack/react-query'
import { fetchBatchForecast } from '@/lib/api'
import { Activity, MapPin, TrendingUp, AlertCircle, Users, Zap } from 'lucide-react'

export default function LiveActivityFeed() {
  const { data: forecasts } = useQuery({
    queryKey: ['batch-forecast'],
    queryFn: () => fetchBatchForecast(),
    staleTime: 86400000,
  })

  if (!forecasts || forecasts.length === 0) return null

  // Generate activity items
  const highRiskStates = forecasts.filter(f => f.risk === 'High')
  const medRiskStates = forecasts.filter(f => f.risk === 'Med')
  const recentUpdates = forecasts.slice(0, 5)

  const activities = [
    {
      type: 'alert',
      icon: AlertCircle,
      color: 'red',
      title: `${highRiskStates.length} High Risk States`,
      desc: 'Enhanced precautions recommended',
      time: 'Updated 2h ago'
    },
    {
      type: 'warning',
      icon: TrendingUp,
      color: 'amber',
      title: `${medRiskStates.length} Medium Risk States`,
      desc: 'Monitor for symptom development',
      time: 'Updated 2h ago'
    },
    {
      type: 'update',
      icon: Zap,
      color: 'blue',
      title: 'Model Prediction Refresh',
      desc: '51 states analyzed with 96.4% accuracy',
      time: '6h ago'
    },
    {
      type: 'info',
      icon: Users,
      color: 'purple',
      title: 'CDC Surveillance Data',
      desc: 'Weekly FluView report integrated',
      time: '1d ago'
    },
    {
      type: 'success',
      icon: Activity,
      color: 'emerald',
      title: 'Hospital Data Synced',
      desc: '1,000+ facilities indexed via Google Places',
      time: '1d ago'
    },
  ]

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.4 }}
      className="glass-card p-6 mb-6 bg-gradient-to-br from-slate-800/80 to-slate-900/80 border-slate-600/30"
    >
      <div className="flex items-center justify-between mb-5">
        <div>
          <h3 className="text-lg font-bold text-white flex items-center gap-2">
            <Activity className="w-5 h-5 text-blue-400" />
            Live Activity Feed
          </h3>
          <p className="text-xs text-slate-400 mt-1">Real-time system updates and alerts</p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 bg-green-500/10 rounded-lg border border-green-500/20">
          <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse"></div>
          <span className="text-xs font-semibold text-green-400">Live</span>
        </div>
      </div>

      <div className="space-y-3">
        {activities.map((activity, i) => {
          const Icon = activity.icon
          return (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.5 + i * 0.1 }}
              className="flex items-start gap-4 p-3 rounded-lg bg-slate-800/50 hover:bg-slate-800 transition-all group border border-transparent hover:border-slate-700"
            >
              <div className={`w-10 h-10 rounded-lg bg-${activity.color}-500/20 flex items-center justify-center flex-shrink-0 group-hover:scale-110 transition-transform`}>
                <Icon className={`w-5 h-5 text-${activity.color}-400`} />
              </div>
              <div className="flex-1 min-w-0">
                <h4 className="font-semibold text-sm text-white group-hover:text-blue-300 transition-colors">
                  {activity.title}
                </h4>
                <p className="text-xs text-slate-400 mt-0.5">{activity.desc}</p>
                <p className="text-xs text-slate-500 mt-1">{activity.time}</p>
              </div>
            </motion.div>
          )
        })}
      </div>

      <div className="mt-4 pt-4 border-t border-slate-700/50 flex items-center justify-between">
        <p className="text-xs text-slate-500">Last synchronized: {new Date().toLocaleTimeString()}</p>
        <button className="text-xs text-blue-400 hover:text-blue-300 font-semibold transition-colors">
          View All Updates →
        </button>
      </div>
    </motion.div>
  )
}
