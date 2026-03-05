'use client'

import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { fetchBatchForecast, type BatchForecastItem } from '@/lib/api'
import { getRiskColor, cn } from '@/lib/utils'
import { Loader2 } from 'lucide-react'

interface ChoroplethMapProps {
  onStateClick?: (stateAbbr: string) => void
}

export default function ChoroplethMap({ onStateClick }: ChoroplethMapProps) {
  const canvasRef = useRef<HTMLDivElement>(null)
  const [hoveredState, setHoveredState] = useState<string | null>(null)
  const [tooltipPos, setTooltipPos] = useState({ x: 0, y: 0 })

  const { data: forecasts, isLoading, error } = useQuery({
    queryKey: ['batch-forecast'],
    queryFn: () => fetchBatchForecast(),
    staleTime: 600000, // 10 minutes
  })

  // Create a map of state_abbr -> forecast
  const forecastMap = new Map<string, BatchForecastItem>()
  forecasts?.forEach((f: BatchForecastItem) => forecastMap.set(f.state_abbr, f))

  // Simplified SVG-based US map (in production, use proper GeoJSON + D3 or Mapbox)
  // For this MVP, we'll show a grid of state cards as a fallback
  
  if (isLoading) {
    return (
      <div className="w-full h-full flex items-center justify-center bg-slate-800/30 rounded-lg">
        <div className="text-center">
          <Loader2 className="w-12 h-12 animate-spin text-blue-500 mx-auto mb-4" />
          <p className="text-slate-400">Loading US flu risk map...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="w-full h-full flex items-center justify-center bg-slate-800/30 rounded-lg">
        <div className="text-center">
          <p className="text-red-400 mb-2">Failed to load map data</p>
          <p className="text-sm text-slate-500">{(error as Error).message}</p>
        </div>
      </div>
    )
  }

  return (
    <div ref={canvasRef} className="w-full h-full relative bg-slate-900 rounded-lg overflow-hidden">
      <div className="absolute top-4 left-4 glass-card px-4 py-2 z-10">
        <p className="text-xs text-slate-400">Showing all 50 states + DC</p>
        <p className="text-sm font-semibold text-slate-100">
          {forecasts?.length || 0} regions forecasted
        </p>
      </div>

      {/* Simplified grid view of states - in production, use proper choropleth */}
      <div className="w-full h-full overflow-auto p-6">
        <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 xl:grid-cols-10 gap-3">
          {forecasts?.map((forecast: BatchForecastItem) => (
            <button
              key={forecast.state_abbr}
              onClick={() => onStateClick?.(forecast.state_abbr)}
              onMouseEnter={(e: React.MouseEvent<HTMLButtonElement>) => {
                setHoveredState(forecast.state_abbr)
                setTooltipPos({ x: e.clientX, y: e.clientY })
              }}
              onMouseLeave={() => setHoveredState(null)}
              className={cn(
                'aspect-square rounded-lg font-bold text-white transition-all duration-200',
                'hover:scale-110 hover:shadow-2xl hover:z-10',
                'flex flex-col items-center justify-center text-center p-2'
              )}
              style={{
                backgroundColor: getRiskColor(forecast.risk),
                boxShadow: hoveredState === forecast.state_abbr 
                  ? `0 0 20px ${getRiskColor(forecast.risk)}` 
                  : undefined
              }}
            >
              <div className="text-lg font-bold">{forecast.state_abbr}</div>
              <div className="text-xs opacity-90">{forecast.risk}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Tooltip */}
      {hoveredState && forecastMap.has(hoveredState) && (
        <div
          className="fixed glass-card px-4 py-3 z-50 pointer-events-none"
          style={{
            left: tooltipPos.x + 10,
            top: tooltipPos.y + 10,
          }}
        >
          {(() => {
            const forecast = forecastMap.get(hoveredState)!
            return (
              <>
                <p className="font-bold text-sm mb-1">{forecast.state_name}</p>
                <div className="flex items-center gap-2 mb-1">
                  <span className={`risk-badge-${forecast.risk.toLowerCase()}`}>
                    {forecast.risk}
                  </span>
                </div>
                <p className="text-xs text-slate-400">
                  %WILI: {forecast.wili_pred.toFixed(2)}%
                </p>
                <p className="text-xs text-blue-400 mt-1">Click to view details →</p>
              </>
            )
          })()}
        </div>
      )}
    </div>
  )
}
