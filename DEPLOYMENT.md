# FluCast - Production Deployment Guide

## Quick Start (Development)

```bash
# Install dependencies
pip install -r requirements.txt
cd web && npm install

# Start both services
chmod +x scripts/start.sh
./scripts/start.sh
```

## Production Deployment Options

### Option 1: Vercel (Frontend) + Railway/Render (Backend)

**Frontend (Vercel):**
```bash
cd web
vercel --prod
```

**Backend (Railway):**
1. Connect GitHub repo to Railway
2. Add environment variables
3. Deploy from `main` branch

### Option 2: Docker Deployment

```bash
docker-compose up -d
```

### Option 3: Single Server

```bash
# Use PM2 for process management
npm install -g pm2

# Start backend
pm2 start "uvicorn fastapi_app:app --host 0.0.0.0 --port 8000" --name flucast-backend

# Build and start frontend
cd web
npm run build
pm2 start "npm start" --name flucast-frontend

# Save PM2 configuration
pm2 save
pm2 startup
```

## Environment Variables

### Backend (.env)
```
PORT=8000
OPENAI_API_KEY=your_key_here
GOOGLE_MAPS_API_KEY=your_key_here
```

### Frontend (web/.env.local)
```
NEXT_PUBLIC_API_BASE=https://your-backend-url.com/api
```

## Health Checks

- Frontend: `http://localhost:3000`
- Backend Health: `http://localhost:8000/api/health`
- API Docs: `http://localhost:8000/docs`

## Monitoring

View logs:
```bash
tail -f logs/backend.log
tail -f logs/frontend.log
```

## Stop Services

```bash
./scripts/stop.sh
```

## Production Checklist

- [ ] Environment variables configured
- [ ] API keys valid
- [ ] Model artifacts present in `artifacts/prod/`
- [ ] Forecasts generated in `artifacts/prod/forecasts/`
- [ ] SSL certificates configured
- [ ] CORS settings updated
- [ ] Analytics integrated (optional)
- [ ] Error tracking setup (Sentry)
