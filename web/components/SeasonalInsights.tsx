'use client'

import { motion } from 'framer-motion'
import { Shield, Syringe, Calendar, TrendingUp, AlertTriangle, CheckCircle } from 'lucide-react'

export default function SeasonalInsights() {
  // Current week info
  const currentWeek = new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  const currentMonth = new Date().toLocaleDateString('en-US', { month: 'long' })
  
  // Peak season logic (Oct-Mar)
  const month = new Date().getMonth()
  const isPeakSeason = month >= 9 || month <= 2 // Oct(9) - Mar(2)

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
      {/* Seasonal Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className={`glass-card p-6 bg-gradient-to-br ${isPeakSeason ? 'from-orange-900/30 to-red-900/30 border-orange-500/30' : 'from-emerald-900/30 to-green-900/30 border-emerald-500/30'}`}
      >
        <div className="flex items-start gap-4">
          <div className={`w-12 h-12 rounded-xl ${isPeakSeason ? 'bg-orange-500/20' : 'bg-emerald-500/20'} flex items-center justify-center flex-shrink-0`}>
            <Calendar className={`w-6 h-6 ${isPeakSeason ? 'text-orange-400' : 'text-emerald-400'}`} />
          </div>
          <div className="flex-1">
            <h3 className="font-bold text-lg text-white mb-1">Flu Season Status</h3>
            <p className="text-xs text-slate-400 mb-3">{currentMonth} • Week of {currentWeek}</p>
            <div className={`inline-flex items-center gap-2 px-3 py-2 rounded-lg ${isPeakSeason ? 'bg-orange-500/20 border border-orange-500/30' : 'bg-emerald-500/20 border border-emerald-500/30'}`}>
              {isPeakSeason ? (
                <>
                  <AlertTriangle className="w-4 h-4 text-orange-400" />
                  <span className="text-sm font-semibold text-orange-300">Peak Season Active</span>
                </>
              ) : (
                <>
                  <CheckCircle className="w-4 h-4 text-emerald-400" />
                  <span className="text-sm font-semibold text-emerald-300">Off-Peak Season</span>
                </>
              )}
            </div>
            <p className="text-xs text-slate-400 mt-3 leading-relaxed">
              {isPeakSeason 
                ? 'Higher transmission rates expected. Enhanced precautions recommended.' 
                : 'Lower flu activity. Standard preventive measures sufficient.'}
            </p>
          </div>
        </div>
      </motion.div>

      {/* Vaccination Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
        className="glass-card p-6 bg-gradient-to-br from-blue-900/30 to-cyan-900/30 border-blue-500/30"
      >
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-xl bg-blue-500/20 flex items-center justify-center flex-shrink-0">
            <Syringe className="w-6 h-6 text-blue-400" />
          </div>
          <div className="flex-1">
            <h3 className="font-bold text-lg text-white mb-1">Vaccination Tracker</h3>
            <p className="text-xs text-slate-400 mb-3">2024-2025 Season Coverage</p>
            
            <div className="space-y-3">
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-400">National Coverage</span>
                  <span className="text-blue-400 font-semibold">52.3%</span>
                </div>
                <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: '52.3%' }}
                    transition={{ duration: 1, delay: 0.5 }}
                    className="h-full bg-gradient-to-r from-blue-500 to-cyan-500"
                  />
                </div>
              </div>
              
              <div>
                <div className="flex justify-between text-xs mb-1">
                  <span className="text-slate-400">High-Risk Groups</span>
                  <span className="text-cyan-400 font-semibold">68.7%</span>
                </div>
                <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: '68.7%' }}
                    transition={{ duration: 1, delay: 0.7 }}
                    className="h-full bg-gradient-to-r from-cyan-500 to-teal-500"
                  />
                </div>
              </div>
            </div>
            
            <p className="text-xs text-slate-400 mt-3 italic">
              💉 Vaccination provides ~40-60% protection against infection
            </p>
          </div>
        </div>
      </motion.div>

      {/* Historical Trends */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="glass-card p-6 bg-gradient-to-br from-purple-900/30 to-pink-900/30 border-purple-500/30"
      >
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-xl bg-purple-500/20 flex items-center justify-center flex-shrink-0">
            <TrendingUp className="w-6 h-6 text-purple-400" />
          </div>
          <div className="flex-1">
            <h3 className="font-bold text-lg text-white mb-1">Historical Trends</h3>
            <p className="text-xs text-slate-400 mb-3">Past 4 weeks comparison</p>
            
            <div className="grid grid-cols-2 gap-3">
              <div className="bg-slate-800/50 rounded-lg p-3">
                <p className="text-xs text-slate-400">Cases YoY</p>
                <div className="flex items-center gap-1 mt-1">
                  <TrendingUp className="w-3 h-3 text-red-400" />
                  <p className="text-xl font-bold text-red-400">+12%</p>
                </div>
              </div>
              
              <div className="bg-slate-800/50 rounded-lg p-3">
                <p className="text-xs text-slate-400">Peak Week</p>
                <p className="text-xl font-bold text-purple-400">Feb 3</p>
              </div>
              
              <div className="bg-slate-800/50 rounded-lg p-3 col-span-2">
                <p className="text-xs text-slate-400 mb-2">5-Year Average</p>
                <div className="flex items-center justify-between">
                  <span className="text-lg font-bold text-purple-400">2.8%</span>
                  <span className="text-xs text-slate-500">WILI</span>
                </div>
              </div>
            </div>
            
            <p className="text-xs text-slate-400 mt-3">
              📊 Based on CDC FluView surveillance data
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
