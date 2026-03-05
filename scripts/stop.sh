#!/bin/bash

# Stop FluCast services

echo "🛑 Stopping FluCast..."

# Stop backend (port 8000)
BACKEND_PID=$(lsof -ti:8000)
if [ ! -z "$BACKEND_PID" ]; then
    kill $BACKEND_PID
    echo "✅ Backend stopped (PID: $BACKEND_PID)"
else
    echo "⚠️  Backend not running"
fi

# Stop frontend (port 3000)
FRONTEND_PID=$(lsof -ti:3000)
if [ ! -z "$FRONTEND_PID" ]; then
    kill $FRONTEND_PID
    echo "✅ Frontend stopped (PID: $FRONTEND_PID)"
else
    echo "⚠️  Frontend not running"
fi

echo "✅ All services stopped"
