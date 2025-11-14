from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
import uuid

app = FastAPI(title="SponsorScope AI Test API")

# Mock data storage
mock_jobs = {}
mock_data = {}

class InfluencerRequest(BaseModel):
    handle: str
    platform: str

@app.get("/")
async def root():
    return {"message": "SponsorScope AI API - Test Version", "status": "operational"}

@app.post("/api/analyze")
async def analyze_influencer(request: InfluencerRequest):
    job_id = str(uuid.uuid4())
    
    # Store mock job
    mock_jobs[job_id] = {
        "job_id": job_id,
        "handle": request.handle,
        "platform": request.platform.lower(),
        "status": "completed",
        "created_at": datetime.utcnow()
    }
    
    # Store mock analysis
    mock_data[job_id] = {
        "job_id": job_id,
        "handle": request.handle,
        "platform": request.platform.lower(),
        "analysis": {
            "overallScore": 78.5,
            "trueEngagement": {"score": 82, "rate": 0.042, "authenticity": "High"},
            "audienceSentiment": {"score": 85, "positive": 0.78, "brandAlignment": "Excellent"},
            "brandSafety": {"score": 88, "grade": "A-", "riskLevel": "Low"},
            "nicheCredibility": {"score": 75, "authorityLevel": "Advanced", "niche": "Lifestyle"}
        },
        "recommendations": {
            "goNoGo": "GO",
            "executiveSummary": "Strong influencer with excellent engagement and brand safety profile.",
            "overallScore": 78.5
        }
    }
    
    return {
        "job_id": job_id,
        "status": "completed",
        "message": f"Analysis completed for {request.handle}",
        "data": {"task_id": job_id}
    }

@app.get("/api/job/{job_id}/status")
async def get_job_status(job_id: str):
    if job_id not in mock_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = mock_jobs[job_id]
    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "progress": 100,
        "result": {"overall_score": 78.5},
        "error": None,
        "created_at": job["created_at"],
        "updated_at": job["created_at"]
    }

@app.get("/api/job/{job_id}/result")
async def get_job_result(job_id: str):
    if job_id not in mock_jobs or job_id not in mock_data:
        raise HTTPException(status_code=404, detail="Job or results not found")
    
    job = mock_jobs[job_id]
    data = mock_data[job_id]
    
    return {
        "job_id": job_id,
        "status": "completed",
        "handle": job["handle"],
        "platform": job["platform"],
        "analysis": data["analysis"],
        "recommendations": data["recommendations"],
        "created_at": job["created_at"],
        "completed_at": job["created_at"]
    }

@app.get("/api/platforms")
async def get_platforms():
    return {
        "platforms": [
            {"id": "instagram", "name": "Instagram", "supported": True},
            {"id": "tiktok", "name": "TikTok", "supported": True},
            {"id": "youtube", "name": "YouTube", "supported": True},
            {"id": "twitter", "name": "Twitter/X", "supported": True}
        ]
    }