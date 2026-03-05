'use client'

import { useEffect, useRef, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import * as d3 from 'd3'
import * as topojson from 'topojson-client'
import { fetchBatchForecast, type BatchForecastItem } from '@/lib/api'
import { getRiskColor } from '@/lib/utils'
import { Loader2 } from 'lucide-react'

interface ChoroplethMapProps {
  onStateClick?: (stateAbbr: string) => void
}

const FIPS_TO_ABBR: Record<string, string> = {
  '01': 'AL', '02': 'AK', '04': 'AZ', '05': 'AR', '06': 'CA', '08': 'CO', '09': 'CT',
  '10': 'DE', '11': 'DC', '12': 'FL', '13': 'GA', '15': 'HI', '16': 'ID', '17': 'IL',
  '18': 'IN', '19': 'IA', '20': 'KS', '21': 'KY', '22': 'LA', '23': 'ME', '24': 'MD',
  '25': 'MA', '26': 'MI', '27': 'MN', '28': 'MS', '29': 'MO', '30': 'MT', '31': 'NE',
  '32': 'NV', '33': 'NH', '34': 'NJ', '35': 'NM', '36': 'NY', '37': 'NC', '38': 'ND',
  '39': 'OH', '40': 'OK', '41': 'OR', '42': 'PA', '44': 'RI', '45': 'SC', '46': 'SD',
  '47': 'TN', '48': 'TX', '49': 'UT', '50': 'VT', '51': 'VA', '53': 'WA', '54': 'WV',
  '55': 'WI', '56': 'WY'
}

export default function ChoroplethMap({ onStateClick }: ChoroplethMapProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const [hoveredState, setHoveredState] = useState<string | null>(null)
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 })

  const { data: forecasts, isLoading, error } = useQuery({
    queryKey: ['batch-forecast'],
    queryFn: () => fetchBatchForecast(),
    staleTime: 86400000, // 24 hours - ensures consistent data across app
  })

  const forecastMap = new Map<string, BatchForecastItem>()
  forecasts?.forEach((f: BatchForecastItem) => forecastMap.set(f.state_abbr, f))

  useEffect(() => {
    if (!containerRef.current || !forecasts || forecasts.length === 0) return

    const container = containerRef.current
    const width = container.clientWidth
    const height = container.clientHeight || 600

    d3.select(container).selectAll('svg').remove()

    const svg = d3.select(container)
      .append('svg')
      .attr('width', width)
      .attr('height', height)

    const projection = d3.geoAlbersUsa()
      .translate([width / 2, height / 2])
      .scale(Math.min(width, height) * 1.3)

    const path = d3.geoPath().projection(projection)

    d3.json('/us-states.json').then((topology: any) => {
      const states = topojson.feature(topology, topology.objects.states)

      svg.selectAll('path')
        .data((states as any).features)
        .enter()
        .append('path')
        .attr('d', path as any)
        .attr('fill', (d: any) => {
          const fips = d.id.toString().padStart(2, '0')
          const abbr = FIPS_TO_ABBR[fips]
          const forecast = abbr ? forecastMap.get(abbr) : null
          return forecast ? getRiskColor(forecast.risk, forecast.wili_pred) : '#334155'
        })
        .attr('stroke', '#1e293b')
        .attr('stroke-width', 0.5)
        .style('cursor', 'pointer')
        .on('mouseenter', function(event: any, d: any) {
          const fips = d.id.toString().padStart(2, '0')
          const abbr = FIPS_TO_ABBR[fips]
          if (abbr) {
            setHoveredState(abbr)
            d3.select(this)
              .attr('stroke', '#60a5fa')
              .attr('stroke-width', 2)
              .raise()
          }
        })
        .on('mousemove', function(event: MouseEvent) {
          const rect = container.getBoundingClientRect()
          setMousePos({
            x: event.clientX - rect.left,
            y: event.clientY - rect.top
          })
        })
        .on('mouseleave', function() {
          setHoveredState(null)
          d3.select(this)
            .attr('stroke', '#1e293b')
            .attr('stroke-width', 0.5)
        })
        .on('click', function(event: any, d: any) {
          event.stopPropagation()
          const fips = d.id.toString().padStart(2, '0')
          const abbr = FIPS_TO_ABBR[fips]
          if (abbr && onStateClick) {
            onStateClick(abbr)
          }
        })
    })

    const handleResize = () => {
      if (forecasts && forecasts.length > 0) {
        d3.select(container).selectAll('svg').remove()
        const newWidth = container.clientWidth
        const newHeight = container.clientHeight || 600
        
        const newSvg = d3.select(container)
          .append('svg')
          .attr('width', newWidth)
          .attr('height', newHeight)

        const newProjection = d3.geoAlbersUsa()
          .translate([newWidth / 2, newHeight / 2])
          .scale(Math.min(newWidth, newHeight) * 1.3)

        const newPath = d3.geoPath().projection(newProjection)

        d3.json('/us-states.json').then((topology: any) => {
          const states = topojson.feature(topology, topology.objects.states)
          newSvg.selectAll('path')
            .data((states as any).features)
            .enter()
            .append('path')
            .attr('d', newPath as any)
            .attr('fill', (d: any) => {
              const fips = d.id.toString().padStart(2, '0')
              const abbr = FIPS_TO_ABBR[fips]
              const forecast = abbr ? forecastMap.get(abbr) : null
              return forecast ? getRiskColor(forecast.risk, forecast.wili_pred) : '#334155'
            })
            .attr('stroke', '#1e293b')
            .attr('stroke-width', 0.5)
            .style('cursor', 'pointer')
        })
      }
    }

    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [forecasts, onStateClick])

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

  const hoveredForecast = hoveredState ? forecastMap.get(hoveredState) : null

  return (
    <div 
      ref={containerRef}
      className="w-full h-full relative bg-slate-900 rounded-lg overflow-hidden"
      style={{ minHeight: '600px' }}
    >
      <div className="absolute top-4 left-4 glass-card px-4 py-3 z-10 pointer-events-none">
        <p className="text-xs text-slate-400">Interactive US Map</p>
        <p className="text-sm font-semibold text-slate-100">
          {forecasts?.length || 0} states
        </p>
      </div>

      {/* Risk Legend */}
      <div className="absolute bottom-6 left-6 glass-card px-5 py-4 z-10 backdrop-blur-xl">
        <h4 className="text-xs font-bold text-slate-300 mb-3 uppercase tracking-wider">Flu Risk Legend</h4>
        <div className="space-y-2.5">
          <div className="flex items-center gap-3">
            <div className="w-12 h-3 rounded-full bg-gradient-to-r from-emerald-600 to-green-500 shadow-lg"></div>
            <span className="text-xs font-medium text-slate-200">Low (&lt; 2.0% WILI)</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-12 h-3 rounded-full bg-gradient-to-r from-amber-500 to-orange-500 shadow-lg"></div>
            <span className="text-xs font-medium text-slate-200">Med (2.0–4.0% WILI)</span>
          </div>
          <div className="flex items-center gap-3">
            <div className="w-12 h-3 rounded-full bg-gradient-to-r from-red-600 to-rose-500 shadow-lg"></div>
            <span className="text-xs font-medium text-slate-200">High (≥ 4.0% WILI)</span>
          </div>
        </div>
        <p className="text-xs text-slate-500 mt-3 italic">Click any state for details</p>
      </div>

      {hoveredState && hoveredForecast && (
        <div
          className="absolute glass-card px-3 py-2 z-50 pointer-events-none shadow-xl"
          style={{
            left: mousePos.x < (containerRef.current?.clientWidth || 0) / 2 ? mousePos.x + 15 : mousePos.x - 180,
            top: mousePos.y + 15,
          }}
        >
          <p className="font-bold text-sm mb-0.5">{hoveredForecast.state_name}</p>
          <div className="flex items-center gap-2 mb-0.5">
            <span className={`risk-badge-${hoveredForecast.risk.toLowerCase()} text-xs px-2 py-0.5`}>
              {hoveredForecast.risk}
            </span>
            <span className="text-xs font-semibold text-white">
              {hoveredForecast.wili_pred.toFixed(2)}%
            </span>
          </div>
          <p className="text-xs text-blue-400">Click for details →</p>
        </div>
      )}
    </div>
  )
}
