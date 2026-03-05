import { create } from 'zustand'
import type { ForecastData } from './api'

interface AppState {
  selectedState: string | null
  drawerOpen: boolean
  currentForecast: ForecastData | null
  searchQuery: string
  
  setSelectedState: (state: string | null) => void
  setDrawerOpen: (open: boolean) => void
  setCurrentForecast: (forecast: ForecastData | null) => void
  setSearchQuery: (query: string) => void
}

export const useAppStore = create<AppState>((set) => ({
  selectedState: null,
  drawerOpen: false,
  currentForecast: null,
  searchQuery: '',
  
  setSelectedState: (state) => set({ selectedState: state }),
  setDrawerOpen: (open) => set({ drawerOpen: open }),
  setCurrentForecast: (forecast) => set({ currentForecast: forecast }),
  setSearchQuery: (query) => set({ searchQuery: query }),
}))
