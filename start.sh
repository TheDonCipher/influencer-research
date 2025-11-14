#!/bin/bash

# SponsorScope.ai Startup Script
# This script starts all services for the application

set -e

echo "🚀 Starting SponsorScope.ai..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if a service is running
check_service() {
    local service=$1
    local port=$2
    
    if curl -s "http://localhost:$port/health" > /dev/null 2>&1; then
        echo -e "${GREEN}✅ $service is running${NC}"
        return 0
    else
        echo -e "${RED}❌ $service is not running${NC}"
        return 1
    fi
}

# Function to wait for a service to be ready
wait_for_service() {
    local service=$1
    local port=$2
    local max_attempts=30
    local attempt=0
    
    echo -e "${YELLOW}⏳ Waiting for $service to start...${NC}"
    
    while [ $attempt -lt $max_attempts ]; do
        if check_service "$service" "$port"; then
            return 0
        fi
        attempt=$((attempt + 1))
        sleep 2
    done
    
    echo -e "${RED}❌ $service failed to start after $max_attempts attempts${NC}"
    return 1
}

# Check if we're in the right directory
if [ ! -f "package.json" ] || [ ! -d "backend" ]; then
    echo -e "${RED}❌ Please run this script from the project root directory${NC}"
    exit 1
fi

# Check for required tools
echo -e "${YELLOW}🔍 Checking prerequisites...${NC}"

if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed${NC}"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed${NC}"
    exit 1
fi

if ! command -v redis-server &> /dev/null; then
    echo -e "${RED}❌ Redis is not installed${NC}"
    echo -e "${YELLOW}Please install Redis: https://redis.io/download${NC}"
    exit 1
fi

if ! command -v psql &> /dev/null; then
    echo -e "${RED}❌ PostgreSQL is not installed${NC}"
    echo -e "${YELLOW}Please install PostgreSQL: https://www.postgresql.org/download/${NC}"
    exit 1
fi

echo -e "${GREEN}✅ All prerequisites found${NC}"

# Start Redis
echo -e "${YELLOW}🔄 Starting Redis...${NC}"
if ! redis-server --daemonize yes; then
    echo -e "${YELLOW}⚠️  Redis might already be running${NC}"
fi

# Setup backend Python environment
echo -e "${YELLOW}🐍 Setting up Python backend...${NC}"
cd backend

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating Python virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}📦 Installing Python dependencies...${NC}"
pip install -r requirements.txt

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  No .env file found. Copying from .env.example${NC}"
    cp .env.example .env
    echo -e "${RED}⚠️  Please edit backend/.env with your API keys before continuing${NC}"
    echo -e "${YELLOW}Required: OPENAI_API_KEY${NC}"
    echo -e "${YELLOW}Optional: APIFY_API_KEY${NC}"
    exit 1
fi

# Start backend server
echo -e "${YELLOW}🚀 Starting FastAPI server...${NC}"
nohup python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000 > backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID > backend.pid

# Start Celery worker
echo -e "${YELLOW}🚀 Starting Celery worker...${NC}"
nohup celery -A backend.celery_app worker --loglevel=info --concurrency=2 > celery.log 2>&1 &
CELERY_PID=$!
echo $CELERY_PID > celery.pid

# Start Celery beat (optional)
echo -e "${YELLOW}🚀 Starting Celery beat...${NC}"
nohup celery -A backend.celery_app beat --loglevel=info > celery_beat.log 2>&1 &
CELERY_BEAT_PID=$!
echo $CELERY_BEAT_PID > celery_beat.pid

cd ..

# Install frontend dependencies
echo -e "${YELLOW}📦 Installing frontend dependencies...${NC}"
npm install

# Start frontend
echo -e "${YELLOW}🚀 Starting frontend...${NC}"
nohup npm run dev > frontend.log 2>&1 &
FRONTEND_PID=$!
echo $FRONTEND_PID > frontend.pid

# Wait for services to start
echo -e "${YELLOW}⏳ Waiting for services to start...${NC}"

if wait_for_service "Backend API" "8000"; then
    echo -e "${GREEN}✅ Backend API is ready${NC}"
else
    echo -e "${RED}❌ Backend API failed to start${NC}"
    echo -e "${YELLOW}Check backend.log for details${NC}"
fi

# Check frontend
sleep 5
if curl -s "http://localhost:5173" > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is ready${NC}"
else
    echo -e "${YELLOW}⚠️  Frontend might still be starting${NC}"
fi

# Display status
echo ""
echo -e "${GREEN}🎉 SponsorScope.ai is starting up!${NC}"
echo ""
echo "📊 Services Status:"
echo "  • Frontend: http://localhost:5173"
echo "  • Backend API: http://localhost:8000"
echo "  • API Docs: http://localhost:8000/docs"
echo "  • Redis: localhost:6379"
echo ""
echo "📁 Log Files:"
echo "  • Backend: backend/backend.log"
echo "  • Celery: backend/celery.log"
echo "  • Frontend: frontend.log"
echo ""
echo -e "${YELLOW}⚠️  Make sure to configure your API keys in backend/.env${NC}"
echo ""
echo "To stop all services, run: ./stop.sh"
echo ""

# Save PIDs for cleanup
cat > stop.sh << 'EOF'
#!/bin/bash
echo "🛑 Stopping SponsorScope.ai..."

# Kill processes
[ -f backend.pid ] && kill $(cat backend.pid) 2>/dev/null
[ -f celery.pid ] && kill $(cat celery.pid) 2>/dev/null
[ -f celery_beat.pid ] && kill $(cat celery_beat.pid) 2>/dev/null
[ -f frontend.pid ] && kill $(cat frontend.pid) 2>/dev/null

# Clean up PID files
rm -f backend.pid celery.pid celery_beat.pid frontend.pid

echo "✅ All services stopped"
EOF

chmod +x stop.sh

echo -e "${GREEN}✅ Startup complete!${NC}"