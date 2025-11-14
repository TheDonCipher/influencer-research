from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, HttpUrl
from typing import Optional, Dict, Any, List
from datetime import datetime
import uuid
import os
from dotenv import load_dotenv
import logging

from database import init_db, get_db
from models import AnalysisJob, InfluencerData
from celery_app import analyze_influencer_task
from auth import verify_token

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="SponsorScope AI API",
    description="AI-powered influencer analysis and credibility assessment",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

class InfluencerRequest(BaseModel):
    handle: str
    platform: str
    callback_url: Optional[HttpUrl] = None

class AnalysisResponse(BaseModel):
    job_id: str
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None

class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    progress: int
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime

@app.on_event("startup")
async def startup_event():
    await init_db()
    logger.info("SponsorScope AI API started")

@app.get("/")
async def root():
    return {
        "message": "SponsorScope AI API",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_influencer(
    request: InfluencerRequest,
    background_tasks: BackgroundTasks,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Submit an influencer for analysis. Returns immediately with job ID.
    Analysis runs in background via Celery.
    """
    try:
        # Verify token if provided
        if credentials:
            verify_token(credentials.credentials)
        
        # Generate unique job ID
        job_id = str(uuid.uuid4())
        
        # Create job in database
        job = AnalysisJob(
            job_id=job_id,
            handle=request.handle,
            platform=request.platform.lower(),
            callback_url=str(request.callback_url) if request.callback_url else None,
            status="queued"
        )
        
        db = next(get_db())
        db.add(job)
        db.commit()
        db.refresh(job)
        
        # Queue the analysis task
        task = analyze_influencer_task.delay(job_id, request.handle, request.platform.lower())
        
        logger.info(f"Analysis job {job_id} queued for {request.handle} on {request.platform}")
        
        return AnalysisResponse(
            job_id=job_id,
            status="queued",
            message=f"Analysis job queued for {request.handle}",
            data={"task_id": task.id}
        )
        
    except Exception as e:
        logger.error(f"Error creating analysis job: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create analysis job: {str(e)}")

@app.get("/api/job/{job_id}/status", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get the status and results of an analysis job.
    """
    try:
        # Verify token if provided
        if credentials:
            verify_token(credentials.credentials)
        
        db = next(get_db())
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return JobStatusResponse(
            job_id=job.job_id,
            status=job.status,
            progress=job.progress,
            result=job.result,
            error=job.error,
            created_at=job.created_at,
            updated_at=job.updated_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get job status: {str(e)}")

@app.get("/api/job/{job_id}/result")
async def get_job_result(
    job_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Get the complete analysis result for a completed job.
    """
    try:
        # Verify token if provided
        if credentials:
            verify_token(credentials.credentials)
        
        db = next(get_db())
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        if job.status != "completed":
            return {
                "job_id": job_id,
                "status": job.status,
                "message": f"Job is {job.status}. Results not available yet."
            }
        
        # Get influencer data
        influencer_data = db.query(InfluencerData).filter(InfluencerData.job_id == job_id).first()
        
        if not influencer_data:
            raise HTTPException(status_code=404, detail="Analysis results not found")
        
        return {
            "job_id": job_id,
            "status": "completed",
            "handle": job.handle,
            "platform": job.platform,
            "analysis": influencer_data.analysis_data,
            "recommendations": influencer_data.recommendations,
            "created_at": job.created_at,
            "completed_at": job.updated_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job result: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get job result: {str(e)}")

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint for monitoring.
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0"
    }

@app.get("/api/platforms")
async def get_supported_platforms():
    """
    Get list of supported social media platforms.
    """
    return {
        "platforms": [
            {"id": "instagram", "name": "Instagram", "supported": True},
            {"id": "tiktok", "name": "TikTok", "supported": True},
            {"id": "youtube", "name": "YouTube", "supported": True},
            {"id": "twitter", "name": "Twitter/X", "supported": True},
            {"id": "linkedin", "name": "LinkedIn", "supported": False},
            {"id": "facebook", "name": "Facebook", "supported": False}
        ]
    }