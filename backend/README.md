# SponsorScope.ai Backend Setup Guide

## Prerequisites

1. **Python 3.8+** installed
2. **PostgreSQL** database server
3. **Redis** server for Celery
4. **OpenAI API** key for AI analysis
5. **Apify API** key for social media scraping (optional, falls back to mock data)

## Installation

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your actual API keys and database credentials
   ```

5. **Set up PostgreSQL database:**
   ```bash
   # Create database
   createdb sponsorscope_db
   
   # Create user
   createuser sponsorscope_user --pwprompt
   
   # Grant privileges
   psql -c "GRANT ALL PRIVILEGES ON DATABASE sponsorscope_db TO sponsorscope_user;"
   ```

6. **Set up Redis:**
   ```bash
   # Install Redis (varies by OS)
   # Start Redis server
   redis-server
   ```

## Running the Application

1. **Start the FastAPI server:**
   ```bash
   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Start Celery worker (in separate terminal):**
   ```bash
   celery -A backend.celery_app worker --loglevel=info --concurrency=4
   ```

3. **Start Celery beat scheduler (optional, for cleanup tasks):**
   ```bash
   celery -A backend.celery_app beat --loglevel=info
   ```

## API Endpoints

### Health Check
- `GET /health` - Check if the service is running

### Analysis
- `POST /api/analyze` - Start influencer analysis
- `GET /api/analysis/{job_id}` - Get analysis results
- `GET /api/analysis/{job_id}/report` - Download PDF report

### Platforms
- `GET /api/platforms` - Get supported platforms

## Environment Variables

### Required
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `OPENAI_API_KEY` - OpenAI API key for AI analysis
- `SECRET_KEY` - Secret key for JWT tokens

### Optional
- `APIFY_API_KEY` - Apify API key for social media scraping
- `DEBUG` - Enable debug mode (default: False)
- `MAX_CONCURRENT_ANALYSES` - Max concurrent analyses (default: 5)

## Database Schema

The backend uses SQLAlchemy with the following main tables:

1. **analysis_jobs** - Stores analysis job information
2. **influencer_profiles** - Stores scraped profile data
3. **analysis_results** - Stores final analysis results

## Monitoring

- **Prometheus metrics** available at `/metrics` (if enabled)
- **Structured logging** with structlog
- **Celery monitoring** through Flower (optional)

## Production Deployment

1. **Use environment variables for sensitive data**
2. **Set up proper PostgreSQL and Redis instances**
3. **Use a process manager like systemd or supervisor**
4. **Set up reverse proxy with nginx**
5. **Enable SSL/TLS encryption**
6. **Set up monitoring and alerting**

## Troubleshooting

### Common Issues

1. **Database connection errors:**
   - Check PostgreSQL is running
   - Verify connection string in .env
   - Check user permissions

2. **Redis connection errors:**
   - Ensure Redis server is running
   - Check Redis connection string
   - Verify Redis is accessible

3. **Analysis job failures:**
   - Check Celery worker logs
   - Verify OpenAI API key is valid
   - Check social media scraping limits

4. **PDF generation errors:**
   - Verify all dependencies installed
   - Check available memory
   - Review report data format

### Logs

- **Application logs:** Check console output or configured log files
- **Celery logs:** Check worker output
- **Database logs:** Check PostgreSQL logs

## Support

For issues and questions:
1. Check the logs for error messages
2. Verify all services are running
3. Ensure API keys are valid
4. Check database connectivity