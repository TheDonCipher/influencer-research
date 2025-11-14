from celery import Celery
from datetime import datetime
import logging
import os
from typing import Dict, Any

from .database import get_db
from .models import AnalysisJob, InfluencerData
from .scraping import scrape_social_media
from .ai_analysis import analyze_with_openai

logger = logging.getLogger(__name__)

# Configure Celery
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery("sponsorscope", broker=redis_url, backend=redis_url)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=1800,  # 30 minutes
    task_soft_time_limit=1500,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

@celery_app.task(bind=True, name="analyze_influencer")
def analyze_influencer_task(self, job_id: str, handle: str, platform: str) -> Dict[str, Any]:
    """Main Celery task for influencer analysis."""
    logger.info(f"Starting analysis for {handle} on {platform} (job: {job_id})")
    
    db = next(get_db())
    
    try:
        # Update job status
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        job.status = "processing"
        job.progress = 10
        db.commit()
        
        # Step 1: Scrape social media data
        logger.info(f"Scraping data for {handle} on {platform}")
        job.progress = 20
        db.commit()
        
        profile_data = scrape_social_media(handle, platform)
        
        if not profile_data:
            raise ValueError(f"Failed to scrape data for {handle} on {platform}")
        
        # Step 2: AI Analysis - Four Pillars
        logger.info(f"Running AI analysis for {handle}")
        job.progress = 40
        db.commit()
        
        analysis_data = analyze_with_openai(profile_data, platform)
        
        if not analysis_data:
            raise ValueError("AI analysis failed")
        
        # Step 3: Generate recommendations
        logger.info(f"Generating recommendations for {handle}")
        job.progress = 80
        db.commit()
        
        recommendations = generate_recommendations(analysis_data)
        
        # Step 4: Save results
        logger.info(f"Saving results for {handle}")
        job.progress = 90
        db.commit()
        
        influencer_data = InfluencerData(
            job_id=job_id,
            handle=handle,
            platform=platform,
            profile_data=profile_data,
            analysis_data=analysis_data,
            recommendations=recommendations
        )
        
        db.add(influencer_data)
        
        # Update job as completed
        job.status = "completed"
        job.progress = 100
        job.result = {
            "overall_score": analysis_data.get("overallScore", 0),
            "platform": platform,
            "handle": handle
        }
        
        db.commit()
        
        logger.info(f"Analysis completed for {handle} (job: {job_id})")
        
        return {
            "status": "completed",
            "job_id": job_id,
            "handle": handle,
            "platform": platform,
            "overall_score": analysis_data.get("overallScore", 0)
        }
        
    except Exception as e:
        logger.error(f"Analysis failed for {handle} (job: {job_id}): {str(e)}")
        
        # Update job as failed
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        if job:
            job.status = "failed"
            job.error = str(e)
            db.commit()
        
        raise

def generate_recommendations(analysis_data: Dict[str, Any]) -> Dict[str, Any]:
    """Generate business recommendations based on analysis results."""
    overall_score = analysis_data.get("overallScore", 0)
    
    if overall_score >= 80:
        go_no_go = "GO"
        executive_summary = "Excellent influencer with high credibility and engagement. Recommended for partnership."
    elif overall_score >= 60:
        go_no_go = "PROCEED WITH CAUTION"
        executive_summary = "Moderate influencer with some concerns. Consider additional vetting."
    else:
        go_no_go = "NO-GO"
        executive_summary = "Low credibility score. Not recommended for partnership."
    
    return {
        "goNoGo": go_no_go,
        "executiveSummary": executive_summary,
        "overallScore": overall_score,
        "keyFactors": [
            f"Engagement Rate: {analysis_data.get('trueEngagement', {}).get('rate', 0):.1%}",
            f"Audience Sentiment: {analysis_data.get('audienceSentiment', {}).get('positive', 0):.1%} positive",
            f"Brand Safety: {analysis_data.get('brandSafety', {}).get('grade', 'N/A')}",
            f"Niche Credibility: {analysis_data.get('nicheCredibility', {}).get('authorityLevel', 'N/A')}"
        ]
    }