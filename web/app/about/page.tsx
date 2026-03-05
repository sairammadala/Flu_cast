'use client'

import Link from 'next/link'
import { ArrowLeft, Activity, Database, Brain, Shield } from 'lucide-react'

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-slate-900 text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/95 backdrop-blur-sm sticky top-0 z-40">
        <div className="container mx-auto px-4 py-4">
          <Link href="/" className="flex items-center gap-2 text-slate-400 hover:text-slate-100 transition-colors">
            <ArrowLeft className="w-5 h-5" />
            <span>Back to Dashboard</span>
          </Link>
        </div>
      </header>

      <main className="container mx-auto px-4 py-12 max-w-4xl">
        {/* Hero */}
        <div className="mb-12 text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-purple-500 bg-clip-text text-transparent">
            About FluCast
          </h1>
          <p className="text-xl text-slate-300">
            Real-time flu forecasting for all 50 US states + DC
          </p>
        </div>

        {/* Overview */}
        <section className="glass-card p-8 mb-8">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <Activity className="w-6 h-6 text-blue-400" />
            What is FluCast?
          </h2>
          <p className="text-slate-300 mb-4">
            FluCast is a production-ready flu forecasting platform that provides next-week predictions of influenza-like illness (ILI) rates across all US states. Using machine learning and historical data, we help public health officials, healthcare providers, and individuals stay informed about flu activity in their area.
          </p>
          <p className="text-slate-300">
            Our predictions are based on a sophisticated XGBoost model trained on CDC surveillance data, weather patterns, and seasonal trends from 2016-2025.
          </p>
        </section>

        {/* Data Sources */}
        <section className="glass-card p-8 mb-8">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <Database className="w-6 h-6 text-emerald-400" />
            Data Sources
          </h2>
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-lg mb-2">CDC/Delphi FluView</h3>
              <p className="text-slate-300 text-sm">
                Weekly surveillance data on influenza-like illness from the CDC's FluView system, accessed through Carnegie Mellon's Delphi Research Group API.
              </p>
            </div>
            <div>
              <h3 className="font-semibold text-lg mb-2">Open-Meteo Weather API</h3>
              <p className="text-slate-300 text-sm">
                7-day weather forecasts (temperature, precipitation) used as predictive features. Historical weather data from Meteostat.
              </p>
            </div>
            <div>
              <h3 className="font-semibold text-lg mb-2">OpenStreetMap</h3>
              <p className="text-slate-300 text-sm">
                Hospital and medical facility locations via Overpass API, updated continuously by OSM contributors.
              </p>
            </div>
          </div>
        </section>

        {/* Methodology */}
        <section className="glass-card p-8 mb-8">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <Brain className="w-6 h-6 text-purple-400" />
            Methodology
          </h2>
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-lg mb-2">Model Architecture</h3>
              <p className="text-slate-300 text-sm mb-2">
                We use an ensemble approach with XGBoost as the primary model:
              </p>
              <ul className="list-disc list-inside text-slate-300 text-sm space-y-1">
                <li>XGBoost gradient boosting with hyperparameter tuning (Optuna)</li>
                <li>LSTM neural network for sequential patterns</li>
                <li>Weighted stacking ensemble</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-lg mb-2">Features</h3>
              <ul className="list-disc list-inside text-slate-300 text-sm space-y-1">
                <li>Lagged %WILI (1-4 weeks back)</li>
                <li>3-week moving average</li>
                <li>Weather variables (temperature, precipitation)</li>
                <li>Seasonality encoding (sin/cos)</li>
                <li>Holiday indicators (Thanksgiving, Christmas, New Year)</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold text-lg mb-2">Validation</h3>
              <p className="text-slate-300 text-sm">
                Rolling-origin cross-validation with 52-week test splits. Model retrained weekly with latest data.
              </p>
            </div>
          </div>
        </section>

        {/* Accuracy */}
        <section className="glass-card p-8 mb-8">
          <h2 className="text-2xl font-bold mb-4">Model Performance</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-slate-800/50 p-4 rounded-lg">
              <p className="text-sm text-slate-400 mb-1">Mean Absolute Error</p>
              <p className="text-3xl font-bold text-emerald-400">±0.20%</p>
            </div>
            <div className="bg-slate-800/50 p-4 rounded-lg">
              <p className="text-sm text-slate-400 mb-1">Root Mean Squared Error</p>
              <p className="text-3xl font-bold text-amber-400">±0.47%</p>
            </div>
            <div className="bg-slate-800/50 p-4 rounded-lg">
              <p className="text-sm text-slate-400 mb-1">R² Score</p>
              <p className="text-3xl font-bold text-blue-400">0.964</p>
            </div>
          </div>
          <p className="text-slate-400 text-sm mt-4">
            Risk classification (Low/Medium/High) achieves 95.6% balanced accuracy.
          </p>
        </section>

        {/* Disclaimers */}
        <section className="glass-card p-8 mb-8 border-2 border-amber-500/30">
          <h2 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <Shield className="w-6 h-6 text-amber-400" />
            Important Disclaimers
          </h2>
          <div className="space-y-3 text-slate-300 text-sm">
            <p>
              ⚠️ <strong>This tool is for informational purposes only</strong> and does not provide medical advice. Always consult qualified healthcare professionals for medical decisions.
            </p>
            <p>
              ⚠️ <strong>Predictions are statistical estimates</strong> based on historical patterns and may not reflect real-time outbreaks or novel flu strains.
            </p>
            <p>
              ⚠️ <strong>Model accuracy varies</strong> depending on data quality, seasonal patterns, and unexpected events.
            </p>
            <p>
              ⚠️ <strong>Not a substitute for public health guidance</strong>. Follow CDC and local health department recommendations.
            </p>
          </div>
        </section>

        {/* Tech Stack */}
        <section className="glass-card p-8">
          <h2 className="text-2xl font-bold mb-4">Technology</h2>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <h3 className="font-semibold mb-2">Backend</h3>
              <ul className="text-sm text-slate-300 space-y-1">
                <li>Python 3.11+</li>
                <li>FastAPI</li>
                <li>XGBoost</li>
                <li>PyTorch</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-2">Frontend</h3>
              <ul className="text-sm text-slate-300 space-y-1">
                <li>Next.js 14</li>
                <li>React 18</li>
                <li>TypeScript</li>
                <li>Tailwind CSS</li>
              </ul>
            </div>
            <div>
              <h3 className="font-semibold mb-2">APIs</h3>
              <ul className="text-sm text-slate-300 space-y-1">
                <li>OpenAI GPT-4</li>
                <li>Open-Meteo</li>
                <li>OSM Overpass</li>
                <li>Nominatim</li>
              </ul>
            </div>
          </div>
        </section>

        {/* Footer CTA */}
        <div className="mt-12 text-center">
          <Link href="/" className="btn-primary inline-block">
            View Dashboard
          </Link>
        </div>
      </main>
    </div>
  )
}
