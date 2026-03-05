'use client'

import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import dynamic from 'next/dynamic'
import { fetchMetadata, fetchForecast, type ForecastData } from '@/lib/api'
import { Activity, MapPin, Menu, Search, X } from 'lucide-react'
import { useAppStore } from '@/lib/store'

// Dynamic imports for client-only components
const ChoroplethMap = dynamic(() => import('@/components/Map/ChoroplethMap'), { ssr: false })
const LocationDrawer = dynamic(() => import('@/components/Detail/LocationDrawer'), { ssr: false })
const NationalStats = dynamic(() => import('@/components/NationalStats'), { ssr: false })
const SeasonalInsights = dynamic(() => import('@/components/SeasonalInsights'), { ssr: false })
const LiveActivityFeed = dynamic(() => import('@/components/LiveActivityFeed'), { ssr: false })

export default function HomePage() {
  const [searchOpen, setSearchOpen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  
  const { selectedState, setSelectedState, drawerOpen, setDrawerOpen } = useAppStore()

  const { data: metadata } = useQuery({
    queryKey: ['metadata'],
    queryFn: fetchMetadata,
  })

  const { data: forecastData, refetch: refetchForecast } = useQuery({
    queryKey: ['forecast', selectedState],
    queryFn: () => fetchForecast({ state: selectedState! }),
    enabled: !!selectedState,
  })

  const handleStateClick = async (stateAbbr: string) => {
    setSelectedState(stateAbbr)
    setDrawerOpen(true)
  }

  const handleSearch = async (query: string) => {
    if (!query.trim()) return
    
    try {
      // Step 1: Geocode the query
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000/api'}/search?q=${encodeURIComponent(query)}`)
      if (!response.ok) {
        console.error('Search failed:', response.statusText)
        return
      }
      
      const searchResult = await response.json()
      const stateAbbr = searchResult.state_abbr
      
      if (stateAbbr) {
        // Step 2: Open drawer with the state
        setSelectedState(stateAbbr)
        setDrawerOpen(true)
        setSearchQuery('') // Clear search
      }
    } catch (error) {
      console.error('Search error:', error)
    }
  }

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 relative overflow-hidden">
      {/* Animated Background */}
      <div className="fixed inset-0 z-0 opacity-30">
        <div className="absolute inset-0" style={{
          backgroundImage: 'radial-gradient(circle at 1px 1px, rgb(51 65 85 / 0.4) 1px, transparent 0)',
          backgroundSize: '40px 40px',
        }} />
        <motion.div
          className="absolute inset-0 bg-gradient-to-br from-blue-500/5 via-purple-500/5 to-pink-500/5"
          animate={{
            scale: [1, 1.2, 1],
            rotate: [0, 90, 0],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            ease: 'linear',
          }}
        />
      </div>
      
      <div className="relative z-10">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/95 backdrop-blur-sm sticky top-0 z-40">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            {/* Logo */}
            <div className="flex items-center gap-3">
              <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
                <Activity className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
                  FluCast
                </h1>
                <p className="text-xs text-slate-400">US Flu Risk Forecasting</p>
              </div>
            </div>

            {/* Search */}
            <div className="hidden md:flex items-center gap-2">
              <div className="relative">
                <input
                  type="text"
                  placeholder="Search ZIP or city..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') handleSearch(searchQuery)
                  }}
                  className="w-64 px-4 py-2 pl-10 bg-slate-800 border border-slate-700 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
              </div>
              <button 
                className="btn-secondary hover:bg-blue-600 transition-all"
                onClick={async () => {
                  if (!navigator.geolocation) {
                    alert('Geolocation not supported')
                    return
                  }
                  navigator.geolocation.getCurrentPosition(
                    async (position) => {
                      const { latitude, longitude } = position.coords
                      try {
                        const res = await fetch(`${process.env.NEXT_PUBLIC_API_BASE || 'http://127.0.0.1:8000/api'}/forecast`, {
                          method: 'POST',
                          headers: { 'Content-Type': 'application/json' },
                          body: JSON.stringify({ lat: latitude, lon: longitude })
                        })
                        const data = await res.json()
                        if (data.resolved_location?.state_abbr) {
                          setSelectedState(data.resolved_location.state_abbr)
                          setDrawerOpen(true)
                        }
                      } catch (err) {
                        console.error('Location fetch error:', err)
                      }
                    },
                    (err) => alert('Enable location access')
                  )
                }}
                title="Use my location"
              >
                <MapPin className="w-4 h-4" />
              </button>
            </div>

            {/* Mobile menu */}
            <button className="md:hidden btn-secondary">
              <Menu className="w-5 h-5" />
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-6">
        {/* KPI Banner */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid grid-cols-1 md:grid-cols-5 gap-4 mb-6"
        >
          <div className="glass-card p-4 bg-gradient-to-br from-blue-900/20 to-cyan-900/20 border-blue-500/20">
            <p className="text-sm text-slate-400 mb-1">🗺️ Coverage</p>
            <p className="text-2xl font-bold text-blue-400">{metadata?.supported_states || 51}</p>
            <p className="text-xs text-slate-500">US States</p>
          </div>
          <div className="glass-card p-4 bg-gradient-to-br from-emerald-900/20 to-green-900/20 border-emerald-500/20">
            <p className="text-sm text-slate-400 mb-1">🎯 Accuracy</p>
            <p className="text-2xl font-bold text-emerald-400">
              {metadata?.metrics ? `${(metadata.metrics.R2 * 100).toFixed(1)}%` : '96.4%'}
            </p>
            <p className="text-xs text-slate-500">R² Score</p>
          </div>
          <div className="glass-card p-4 bg-gradient-to-br from-purple-900/20 to-pink-900/20 border-purple-500/20">
            <p className="text-sm text-slate-400 mb-1">⚡ Precision</p>
            <p className="text-2xl font-bold text-purple-400">
              {metadata?.metrics ? `±${metadata.metrics.MAE.toFixed(2)}%` : '±0.20%'}
            </p>
            <p className="text-xs text-slate-500">Mean Error</p>
          </div>
          <div className="glass-card p-4 bg-gradient-to-br from-amber-900/20 to-orange-900/20 border-amber-500/20">
            <p className="text-sm text-slate-400 mb-1">📅 Updated</p>
            <p className="text-2xl font-bold text-amber-400">
              {metadata?.last_trained_epiweek ? `Week ${metadata.last_trained_epiweek}` : 'Latest'}
            </p>
            <p className="text-xs text-slate-500">Epiweek</p>
          </div>
          <div className="glass-card p-4 bg-gradient-to-br from-slate-800/50 to-slate-900/50 border-slate-600/20">
            <p className="text-sm text-slate-400 mb-1">🤖 Model</p>
            <p className="text-xl font-bold text-slate-100">XGBoost</p>
            <p className="text-xs text-slate-500">ML Engine</p>
          </div>
        </motion.div>

        {/* Seasonal Insights - New Premium Feature */}
        <SeasonalInsights />

        {/* Map Container */}
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3 }}
          className="glass-card overflow-hidden mb-6"
          style={{ height: '70vh', minHeight: '500px' }}
        >
          <ChoroplethMap onStateClick={handleStateClick} />
        </motion.div>

        {/* National Statistics Dashboard - Below Map */}
        <NationalStats />

        {/* Live Activity Feed */}
        <LiveActivityFeed />

        {/* About Link */}
        <div className="mt-6 text-center">
          <a href="/about" className="text-sm text-slate-400 hover:text-slate-100 transition-colors">
            Learn more about our methodology →
          </a>
        </div>
      </main>

      {/* Location Detail Drawer */}
      <AnimatePresence>
        {drawerOpen && selectedState && (
          <LocationDrawer
            stateAbbr={selectedState}
            forecastData={forecastData}
            onClose={() => setDrawerOpen(false)}
          />
        )}
      </AnimatePresence>

      {/* Footer */}
      <footer className="border-t border-slate-800 mt-12 py-6">
        <div className="container mx-auto px-4 text-center text-sm text-slate-500">
          <p>© {new Date().getFullYear()} FluCast • Powered by XGBoost, CDC Data & Open-Meteo</p>
          <p className="mt-2">
            Model Performance: MAE ≈ {metadata?.metrics?.MAE.toFixed(2) || '0.20'}, 
            RMSE ≈ {metadata?.metrics?.RMSE.toFixed(2) || '0.47'}, 
            R² ≈ {metadata?.metrics?.R2.toFixed(2) || '0.96'}
          </p>
        </div>
      </footer>
      </div>
    </div>
  )
}
