#!/bin/bash

# Production readiness checker

echo "🔍 Checking production readiness..."

ERRORS=0

# Check Python virtual environment
if [ ! -d ".venv" ]; then
    echo "❌ Python virtual environment not found"
    ERRORS=$((ERRORS + 1))
else
    echo "✅ Python virtual environment exists"
fi

# Check Node modules
if [ ! -d "web/node_modules" ]; then
    echo "❌ Node modules not installed"
    ERRORS=$((ERRORS + 1))
else
    echo "✅ Node modules installed"
fi

# Check artifacts
if [ ! -d "artifacts/prod" ]; then
    echo "❌ Production artifacts not found"
    ERRORS=$((ERRORS + 1))
else
    echo "✅ Production artifacts exist"
fi

# Check forecasts
if [ ! -f "artifacts/prod/forecasts/summary.json" ]; then
    echo "❌ Forecast summary not found"
    ERRORS=$((ERRORS + 1))
else
    echo "✅ Forecasts generated"
fi

# Check environment variables
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found (optional)"
else
    echo "✅ .env file exists"
    
    # Check critical env vars
    if grep -q "GOOGLE_MAPS_API_KEY" .env; then
        echo "✅ Google Maps API key configured"
    else
        echo "⚠️  Google Maps API key not set (hospitals will use OSM)"
    fi
    
    if grep -q "OPENAI_API_KEY" .env; then
        echo "✅ OpenAI API key configured"
    else
        echo "⚠️  OpenAI API key not set (will use rule-based guidance)"
    fi
fi

# Check ports
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 8000 already in use"
fi

if lsof -Pi :3000 -sTCP:LISTEN -t >/dev/null ; then
    echo "⚠️  Port 3000 already in use"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ $ERRORS -eq 0 ]; then
    echo "✅ Production ready! Run: ./scripts/start.sh"
else
    echo "❌ Found $ERRORS critical issues. Please fix before deployment."
    exit 1
fi
