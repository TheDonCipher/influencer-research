# SponsorScope.ai - Complete Setup Guide

## Overview

SponsorScope.ai is an AI-powered influencer analysis platform with a React frontend and Python FastAPI backend. The system analyzes influencers across four key pillars: True Engagement Rate, Audience Sentiment & Psychographics, Brand Safety & Professionalism, and Niche Market Credibility.

## Architecture

- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS
- **Backend**: Python FastAPI + SQLAlchemy + Celery + Redis
- **Database**: PostgreSQL
- **AI Analysis**: OpenAI GPT models
- **Social Media Scraping**: Apify API (with fallback to mock data)
- **Task Queue**: Celery with Redis broker
- **PDF Reports**: ReportLab

## Prerequisites

### System Requirements
- Node.js 18+ 
- Python 3.8+
- PostgreSQL 12+
- Redis 6+
- Git

### API Keys Required
- **OpenAI API Key** (for AI analysis)
- **Apify API Key** (optional, for real social media scraping)

## Quick Start

### 1. Clone and Setup Frontend
```bash
git clone <repository-url>
cd influencer-research
npm install
```

### 2. Setup Python Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Environment Variables

#### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

#### Backend (backend/.env)
```
DATABASE_URL=postgresql://sponsorscope_user:sponsorscope_password@localhost/sponsorscope_db
REDIS_URL=redis://localhost:6379/0
OPENAI_API_KEY=your_openai_api_key_here
APIFY_API_KEY=your_apify_api_key_here  # Optional
SECRET_KEY=your_secret_key_here_change_this_in_production
DEBUG=False
```

### 4. Setup Database
```bash
# Create PostgreSQL database
createdb sponsorscope_db
createuser sponsorscope_user --pwprompt

# Grant privileges
psql -c "GRANT ALL PRIVILEGES ON DATABASE sponsorscope_db TO sponsorscope_user;"

# Run database migrations
cd backend
python setup_db.py
```

### 5. Start Services

#### Start Redis
```bash
redis-server
```

#### Start Backend Services
```bash
# Terminal 1: FastAPI server
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python main.py

# Terminal 2: Celery worker
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
celery -A backend.celery_app worker --loglevel=info --concurrency=4

# Terminal 3: Celery beat (optional)
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
celery -A backend.celery_app beat --loglevel=info
```

#### Start Frontend
```bash
# Terminal 4: Frontend
cd influencer-research
npm run dev
```

## Development Mode

### Frontend Development
```bash
npm run dev        # Start development server
npm run build      # Build for production
npm run preview    # Preview production build
npm run test       # Run tests
```

### Backend Development
```bash
# Start with auto-reload
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run tests
python -m pytest tests/

# Database migrations
alembic revision --autogenerate -m "Description"
alembic upgrade head
```

## Production Deployment

### Frontend (Vercel)
```bash
npm run build
vercel --prod
```

### Backend (Docker)
```bash
# Build Docker image
docker build -t sponsorscope-backend .

# Run with Docker Compose
docker-compose up -d
```

### Environment Setup
```bash
# Production environment variables
export DATABASE_URL="postgresql://user:pass@host:5432/sponsorscope_db"
export REDIS_URL="redis://host:6379/0"
export OPENAI_API_KEY="your_production_key"
export SECRET_KEY="your_production_secret"
export DEBUG="False"
```

## API Documentation

### Base URL
- Development: `http://localhost:8000`
- Production: `https://your-domain.com`

### Endpoints

#### Health Check
```http
GET /health
```

#### Start Analysis
```http
POST /api/analyze
Content-Type: application/json

{
  "handle": "influencer_username",
  "platform": "instagram"
}
```

#### Get Results
```http
GET /api/analysis/{job_id}
```

#### Download PDF Report
```http
GET /api/analysis/{job_id}/report
```

#### Get Supported Platforms
```http
GET /api/platforms
```

## Configuration

### Backend Configuration
The backend uses environment variables for configuration. Key settings:

- `MAX_CONCURRENT_ANALYSES`: Maximum concurrent analysis jobs (default: 5)
- `ANALYSIS_TIMEOUT`: Timeout for analysis jobs in seconds (default: 600)
- `RATE_LIMIT_PER_MINUTE`: API rate limit per minute (default: 10)
- `RATE_LIMIT_PER_HOUR`: API rate limit per hour (default: 100)

### Frontend Configuration
Frontend configuration is in `vite.config.ts`:

- API URL configuration
- Build optimization settings
- Development server settings

## Monitoring

### Backend Monitoring
- **Prometheus metrics**: Available at `/metrics`
- **Structured logging**: Using structlog
- **Health checks**: Available at `/health`

### Frontend Monitoring
- **Console errors**: Check browser console
- **Network requests**: Use browser dev tools
- **Performance**: Use React DevTools

## Troubleshooting

### Common Issues

1. **Database connection errors**
   - Check PostgreSQL is running
   - Verify connection string
   - Check user permissions

2. **Redis connection errors**
   - Ensure Redis server is running
   - Check Redis connection string
   - Verify Redis is accessible

3. **Analysis job failures**
   - Check Celery worker logs
   - Verify OpenAI API key is valid
   - Check social media scraping limits

4. **PDF generation errors**
   - Verify all dependencies installed
   - Check available memory
   - Review report data format

### Logs
- **Backend logs**: Check console output
- **Celery logs**: Check worker output
- **Database logs**: Check PostgreSQL logs
- **Frontend logs**: Check browser console

## Security

### Backend Security
- JWT token authentication
- Rate limiting
- Input validation
- SQL injection protection
- CORS configuration

### Frontend Security
- Environment variable protection
- API key management
- XSS protection
- Secure headers

## Support

For issues and questions:
1. Check the logs for error messages
2. Verify all services are running
3. Ensure API keys are valid
4. Check database connectivity
5. Review configuration settings

## License

This project is for personal use as specified by the user.