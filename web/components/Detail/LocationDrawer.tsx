'use client'

import { motion } from 'framer-motion'
import { X, MapPin, Activity, Phone, ExternalLink, Loader2, Cloud, Thermometer } from 'lucide-react'
import { useQuery } from '@tanstack/react-query'
import { fetchHospitals, fetchAIGuidance, type ForecastData } from '@/lib/api'
import { formatDistance, formatPhone } from '@/lib/utils'
import AIInsightsPanels from '@/components/AIInsightsPanels'
import PredictiveTrends from '@/components/PredictiveTrends'

interface LocationDrawerProps {
  stateAbbr: string
  forecastData?: ForecastData
  onClose: () => void
}

export default function LocationDrawer({ stateAbbr, forecastData, onClose }: LocationDrawerProps) {
  // Get coordinates from forecast data
  const lat = forecastData?.resolved_location?.lat
  const lon = forecastData?.resolved_location?.lon

  const { data: hospitalsData, isLoading: hospitalsLoading, error: hospitalsError } = useQuery({
    queryKey: ['hospitals', lat, lon],
    queryFn: () => fetchHospitals(lat!, lon!),
    enabled: lat !== undefined && lon !== undefined,
  })

  // Debug logging
  console.log('LocationDrawer debug:', {
    stateAbbr,
    hasLocation: !!forecastData?.resolved_location,
    lat,
    lon,
    enabled: lat !== undefined && lon !== undefined,
    hospitalsData,
    hospitalsLoading,
    hospitalsError: hospitalsError?.message
  })

  // Format temperature context for AI
  const tempContext = forecastData?.temp_context
    ? `Avg ${forecastData.temp_context.avg_f}°F (${forecastData.temp_context.min_f}° - ${forecastData.temp_context.max_f}°) last 7 days`
    : undefined

  const { data: aiGuidance } = useQuery({
    queryKey: ['ai-guidance', forecastData?.risk, tempContext],
    queryFn: () => fetchAIGuidance({
      risk: forecastData!.risk,
      wili_pred: forecastData!.wili_pred,
      location: {
        state_abbr: stateAbbr,
        city: forecastData!.resolved_location?.city,
      },
      temperature_context: tempContext,
    }),
    enabled: !!forecastData,
  })

  return (
    <motion.div
      initial={{ x: '100%', opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      exit={{ x: '100%', opacity: 0 }}
      transition={{ type: 'spring', damping: 25, stiffness: 200 }}
      className="fixed right-0 top-0 h-full w-full md:w-96 lg:w-[520px] bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900 border-l border-slate-700/50 shadow-2xl backdrop-blur-xl z-50 overflow-y-auto"
      style={{
        boxShadow: '0 0 80px rgba(0,0,0,0.5), inset 0 0 60px rgba(100,150,255,0.05)',
      }}
    >
      {/* Header */}
      <div className="sticky top-0 bg-slate-900/95 backdrop-blur-lg border-b border-slate-700/50 p-5 flex items-center justify-between z-10">
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <h2 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
            {stateAbbr}
          </h2>
          <p className="text-sm text-slate-400">Real-time Flu Intelligence</p>
        </motion.div>
        <motion.button
          onClick={onClose}
          className="btn-secondary p-2 hover:bg-slate-700 transition-all hover:scale-110"
          whileHover={{ rotate: 90 }}
          whileTap={{ scale: 0.9 }}
        >
          <X className="w-5 h-5" />
        </motion.button>
      </div>

      {!forecastData ? (
        <div className="p-8 text-center">
          <Loader2 className="w-8 h-8 animate-spin text-blue-500 mx-auto mb-4" />
          <p className="text-slate-400">Loading forecast data...</p>
        </div>
      ) : (
        <div className="p-5 space-y-5">
          {/* Risk Card - Premium */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.15 }}
            className="relative glass-card p-6 backdrop-blur-xl bg-gradient-to-br from-slate-800/80 to-slate-900/80 border border-slate-700/50 overflow-hidden"
          >
            {/* Animated background glow */}
            <motion.div
              className="absolute inset-0 bg-gradient-to-r from-blue-500/10 via-purple-500/10 to-pink-500/10"
              animate={{
                x: ['-100%', '100%'],
              }}
              transition={{
                duration: 3,
                repeat: Infinity,
                ease: 'linear',
              }}
            />
            
            <div className="relative z-10">
              <div className="flex items-center justify-between mb-4">
                <span className={`risk-badge-${forecastData.risk.toLowerCase()} text-lg px-4 py-2 shadow-lg`}>
                  {forecastData.risk} Risk
                </span>
                <Activity className="w-6 h-6 text-blue-400" />
              </div>
              <p className="text-4xl font-bold mb-2 bg-gradient-to-r from-white to-slate-300 bg-clip-text text-transparent">
                {forecastData.wili_pred.toFixed(2)}%
              </p>
              <p className="text-sm text-slate-400">Predicted %WILI for next week</p>
              {forecastData.last_updated_epiweek && (
                <p className="text-xs text-slate-500 mt-2 flex items-center gap-1">
                  <span className="inline-block w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                  Updated: EW {forecastData.last_updated_epiweek}
                </p>
              )}
            </div>
          </motion.div>

          {/* Temperature Context - Premium */}
          {forecastData.temp_context && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="glass-card p-6 backdrop-blur-xl bg-gradient-to-br from-orange-900/20 to-blue-900/20 border border-orange-500/20"
            >
              <h3 className="font-semibold mb-4 flex items-center gap-2">
                <Thermometer className="w-5 h-5 text-orange-400" />
                Weather Context
              </h3>
              <div className="grid grid-cols-3 gap-4">
                <motion.div
                  className="text-center p-3 rounded-lg bg-blue-500/10 border border-blue-500/20"
                  whileHover={{ scale: 1.05 }}
                >
                  <p className="text-xs text-slate-400 mb-1">Min</p>
                  <p className="text-3xl font-bold text-blue-400">{forecastData.temp_context.min_f}°</p>
                  <p className="text-xs text-slate-500">{forecastData.temp_context.min_c}°C</p>
                </motion.div>
                <motion.div
                  className="text-center p-3 rounded-lg bg-slate-700/30 border border-slate-600/30"
                  whileHover={{ scale: 1.05 }}
                >
                  <p className="text-xs text-slate-400 mb-1">Avg</p>
                  <p className="text-3xl font-bold text-slate-200">{forecastData.temp_context.avg_f}°</p>
                  <p className="text-xs text-slate-500">{forecastData.temp_context.avg_c}°C</p>
                </motion.div>
                <motion.div
                  className="text-center p-3 rounded-lg bg-orange-500/10 border border-orange-500/20"
                  whileHover={{ scale: 1.05 }}
                >
                  <p className="text-xs text-slate-400 mb-1">Max</p>
                  <p className="text-3xl font-bold text-orange-400">{forecastData.temp_context.max_f}°</p>
                  <p className="text-xs text-slate-500">{forecastData.temp_context.max_c}°C</p>
                </motion.div>
              </div>
              <div className="mt-4 flex items-center gap-2 text-xs text-slate-400 bg-slate-800/30 p-2 rounded">
                <Cloud className="w-4 h-4" />
                <span>Last 7 days average temperatures</span>
              </div>
            </motion.div>
          )}

          {/* AI Insights Panels */}
          {forecastData && (
            <>
              <AIInsightsPanels 
                risk={forecastData.risk}
                wiliPred={forecastData.wili_pred}
                stateName={forecastData.resolved_location?.state_abbr}
              />
              <PredictiveTrends
                risk={forecastData.risk}
                wiliPred={forecastData.wili_pred}
                stateName={forecastData.resolved_location?.state_abbr}
              />
            </>
          )}

          {/* AI Guidance - Enhanced */}
          {aiGuidance ? (
            <div className="glass-card p-6 backdrop-blur-xl bg-gradient-to-br from-purple-900/20 to-blue-900/20 border border-purple-500/20">
              <h3 className="font-semibold mb-4 flex items-center gap-2 text-lg">
                <Activity className="w-6 h-6 text-purple-400" />
                Health Guidance
                <span className="text-xs px-2 py-1 bg-purple-500/20 rounded-full text-purple-300 ml-auto">
                  {aiGuidance.source === 'openai' ? 'AI-Powered' : 'Expert Rules'}
                </span>
              </h3>
              <div className="text-sm text-slate-200 space-y-3 guidance-content">
                <div 
                  dangerouslySetInnerHTML={{ 
                    __html: aiGuidance.guidance
                      .replace(/\*\*(.*?)\*\*/g, '<strong class="text-white font-semibold">$1</strong>')
                      .replace(/##\s+(.*?)(\n|$)/g, '<h4 class="text-base font-bold text-white mt-4 mb-2">$1</h4>')
                      .replace(/###\s+(.*?)(\n|$)/g, '<h5 class="text-sm font-semibold text-slate-300 mt-3 mb-1">$1</h5>')
                      .replace(/^- (.*?)$/gm, '<li class="ml-4 text-slate-300">$1</li>')
                      .replace(/\n\n/g, '<div class="h-2"></div>')
                      .replace(/\n/g, '<br />')
                  }} 
                />
              </div>
              <div className="mt-4 pt-4 border-t border-slate-700">
                <p className="text-xs text-slate-400 italic flex items-center gap-2">
                  <span>ℹ️</span>
                  {aiGuidance.disclaimer}
                </p>
              </div>
            </div>
          ) : (
            <div className="glass-card p-6 animate-pulse">
              <div className="h-6 bg-slate-700 rounded w-1/2 mb-4"></div>
              <div className="space-y-2">
                <div className="h-4 bg-slate-800 rounded"></div>
                <div className="h-4 bg-slate-800 rounded w-5/6"></div>
                <div className="h-4 bg-slate-800 rounded w-4/6"></div>
              </div>
            </div>
          )}

          {/* Nearby Hospitals - Premium */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass-card p-6 backdrop-blur-xl bg-gradient-to-br from-red-900/20 to-pink-900/20 border border-red-500/20"
          >
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
              Nearby Medical Facilities
              {hospitalsData && hospitalsData.count > 0 && (
                <span className="text-xs px-2 py-1 bg-red-500/20 rounded-full text-red-300 ml-auto">
                  {hospitalsData.count} found
                </span>
              )}
            </h3>
            {hospitalsError ? (
              <div className="text-center py-6">
                <MapPin className="w-12 h-12 text-red-500 mx-auto mb-3" />
                <p className="text-sm text-red-400 mb-2">Failed to load facilities</p>
                <p className="text-xs text-slate-500">{(hospitalsError as Error).message}</p>
              </div>
            ) : (lat === undefined || lon === undefined) ? (
              <div className="text-center py-6">
                <MapPin className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                <p className="text-sm text-slate-400 mb-2">Location unavailable</p>
                <p className="text-xs text-slate-500">State coordinates not found</p>
              </div>
            ) : hospitalsLoading ? (
              <div className="space-y-3">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="animate-pulse">
                    <div className="h-4 bg-slate-700 rounded w-3/4 mb-2"></div>
                    <div className="h-3 bg-slate-800 rounded w-1/2"></div>
                  </div>
                ))}
              </div>
            ) : !hospitalsData || hospitalsData.count === 0 ? (
              <div className="text-center py-6">
                <MapPin className="w-12 h-12 text-slate-600 mx-auto mb-3" />
                <p className="text-sm text-slate-400 mb-2">No facilities found nearby</p>
                <p className="text-xs text-slate-500">Try expanding your search radius</p>
              </div>
            ) : (
              <div className="space-y-3 max-h-96 overflow-y-auto scrollbar-thin scrollbar-thumb-slate-700 scrollbar-track-transparent">
                {hospitalsData.facilities.slice(0, 10).map((hospital, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.05 }}
                    className="border-b border-slate-700/50 pb-3 last:border-0 hover:bg-slate-800/50 rounded-lg p-3 transition-all hover:shadow-lg hover:scale-[1.02]"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-sm truncate">{hospital.name}</p>
                        <div className="flex items-center gap-2 mt-1 flex-wrap">
                          <span className="text-xs text-slate-400 capitalize px-2 py-0.5 bg-slate-700/50 rounded">
                            {hospital.type}
                          </span>
                          <span className="text-xs font-semibold text-emerald-400">
                            {formatDistance(hospital.distance_km)}
                          </span>
                          {hospital.rating && (
                            <span className="text-xs font-semibold text-yellow-400 flex items-center gap-1">
                              ⭐ {hospital.rating.toFixed(1)}
                              {hospital.user_ratings_total && (
                                <span className="text-slate-500">({hospital.user_ratings_total})</span>
                              )}
                            </span>
                          )}
                          {hospital.open_now !== undefined && (
                            <span className={`text-xs px-1.5 py-0.5 rounded ${hospital.open_now ? 'bg-green-500/20 text-green-400' : 'bg-red-500/20 text-red-400'}`}>
                              {hospital.open_now ? 'Open' : 'Closed'}
                            </span>
                          )}
                        </div>
                        {hospital.address && (
                          <p className="text-xs text-slate-500 mt-1 truncate">{hospital.address}</p>
                        )}
                        {hospital.phone && (
                          <p className="text-xs text-blue-400 mt-1 flex items-center gap-1">
                            <Phone className="w-3 h-3" />
                            {formatPhone(hospital.phone)}
                          </p>
                        )}
                      </div>
                      <a
                        href={`https://www.google.com/maps/dir/?api=1&destination=${hospital.lat},${hospital.lon}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex-shrink-0 px-3 py-1.5 text-xs bg-blue-600 hover:bg-blue-500 text-white rounded-lg flex items-center gap-1 transition-colors"
                      >
                        Directions <ExternalLink className="w-3 h-3" />
                      </a>
                    </div>
                  </motion.div>
                ))}
              </div>
            )}
          </motion.div>
        </div>
      )}
    </motion.div>
  )
}
