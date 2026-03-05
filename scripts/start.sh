#!/bin/bash

# Production startup script for FluCast

echo "🚀 Starting FluCast Production Environment..."

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
echo "📁 Project root: $PROJECT_ROOT"
cd "$PROJECT_ROOT"

# Check prerequisites
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found"
    exit 1
fi

if [ ! -d "web/node_modules" ]; then
    echo "❌ Node modules not found"
    exit 1
fi

# Create logs directory
mkdir -p logs

# Clean up any existing processes
echo "🧹 Cleaning up existing processes..."
lsof -ti:8000 2>/dev/null | xargs kill -9 2>/dev/null || true
lsof -ti:3000 2>/dev/null | xargs kill -9 2>/dev/null || true
sleep 2

# Start backend
echo "🐍 Starting FastAPI backend..."
source .venv/bin/activate
nohup uvicorn fastapi_app:app --host 0.0.0.0 --port 8000 > logs/backend.log 2>&1 &
BACKEND_PID=$!
echo "✅ Backend started (PID: $BACKEND_PID)"

# Wait for backend (better timeout handling)
echo "⏳ Waiting for backend to be ready..."
BACKEND_READY=0
for i in {1..20}; do
    sleep 1
    if curl -f -s http://localhost:8000/api/health > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        BACKEND_READY=1
        break
    fi
    printf "."
done
echo ""

if [ $BACKEND_READY -eq 0 ]; then
    echo "❌ Backend failed to start. Logs:"
    tail -30 logs/backend.log
    exit 1
fi

# Start frontend
echo "🎨 Starting Next.js frontend..."
cd web
nohup npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "✅ Frontend started (PID: $FRONTEND_PID)"
cd ..

# Wait for frontend (better timeout handling)
echo "⏳ Waiting for frontend to be ready..."
FRONTEND_READY=0
for i in {1..40}; do
    sleep 1
    if curl -f -s http://localhost:3000 > /dev/null 2>&1; then
        echo "✅ Frontend is ready!"
        FRONTEND_READY=1
        break
    fi
    printf "."
done
echo ""

if [ $FRONTEND_READY -eq 0 ]; then
    echo "❌ Frontend failed to start. Logs:"
    tail -30 logs/frontend.log
    exit 1
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ FluCast is running!"
echo ""
echo "🌐 Frontend: http://localhost:3000"
echo "🔌 Backend:  http://localhost:8000"
echo "📊 Health:   http://localhost:8000/api/health"
echo ""
echo "📝 Logs:"
echo "   Backend:  tail -f logs/backend.log"
echo "   Frontend: tail -f logs/frontend.log"
echo ""
echo "🛑 To stop: ./scripts/stop.sh"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
