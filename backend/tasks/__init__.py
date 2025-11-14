from celery.utils.log import get_task_logger
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import asyncio
import json
from datetime import datetime, timedelta

from ..celery_app import celery_app
from ..database import AsyncSessionLocal
from ..models import AnalysisJob, InfluencerProfile, AnalysisResult
from ..services.scraping import ScrapingService
from ..services.analysis import AnalysisService
from ..services.report import ReportService

logger = get_task_logger(__name__)

@celery_app.task(bind=True, name='analyze_influencer')
def analyze_influencer(self, job_id: str, handle: str, platform: str):
    """
    Main analysis task that orchestrates the entire influencer analysis process
    """
    async def run_analysis():
        async with AsyncSessionLocal() as db:
            try:
                # Update job status
                job = await db.get(AnalysisJob, job_id)
                if not job:
                    raise ValueError(f"Job {job_id} not found")
                
                job.status = "processing"
                job.progress = 10
                await db.commit()
                
                logger.info(f"Starting analysis for {handle} on {platform}")
                
                # Step 1: Scrape social media data
                job.progress = 20
                await db.commit()
                
                scraping_service = ScrapingService()
                profile_data, posts_data = await scraping_service.scrape_profile(
                    handle, platform
                )
                
                # Store profile data
                profile = InfluencerProfile(
                    handle=handle,
                    platform=platform,
                    profile_data=profile_data,
                    followers_count=profile_data.get('followers_count'),
                    following_count=profile_data.get('following_count'),
                    posts_count=profile_data.get('posts_count'),
                    engagement_rate=profile_data.get('engagement_rate'),
                    bio=profile_data.get('biography'),
                    profile_image_url=profile_data.get('profile_pic_url'),
                    verified=profile_data.get('is_verified', False)
                )
                db.add(profile)
                await db.commit()
                
                # Step 2: Analyze engagement
                job.progress = 40
                await db.commit()
                
                analysis_service = AnalysisService()
                engagement_analysis = await analysis_service.analyze_engagement(
                    profile_data, posts_data
                )
                
                # Step 3: Analyze sentiment and psychographics
                job.progress = 60
                await db.commit()
                
                # Use new evidence-based sentiment analysis
                sentiment_analysis = await analysis_service.analyze_sentiment_with_evidence(
                    posts_data, profile_data
                )
                
                # Step 4: Analyze brand safety
                job.progress = 80
                await db.commit()
                
                # Use new evidence-based brand safety analysis
                brand_safety_analysis = await analysis_service.analyze_brand_safety_with_evidence(
                    posts_data, profile_data
                )
                
                # Step 5: Analyze niche credibility
                credibility_analysis = await analysis_service.analyze_credibility(
                    profile_data, posts_data, engagement_analysis
                )
                
                # Calculate overall scores
                overall_score = (
                    engagement_analysis['score'] * 0.25 +
                    sentiment_analysis['score'] * 0.25 +
                    brand_safety_analysis['score'] * 0.25 +
                    credibility_analysis['score'] * 0.25
                )
                
                # Generate recommendations
                recommendations = await analysis_service.generate_recommendations(
                    engagement_analysis,
                    sentiment_analysis,
                    brand_safety_analysis,
                    credibility_analysis
                )
                
                # Store analysis result
                result = AnalysisResult(
                    job_id=job_id,
                    handle=handle,
                    platform=platform,
                    engagement_score=engagement_analysis['score'],
                    sentiment_score=sentiment_analysis['score'],
                    brand_safety_score=brand_safety_analysis['score'],
                    credibility_score=credibility_analysis['score'],
                    overall_score=overall_score,
                    engagement_data=engagement_analysis,
                    sentiment_data=sentiment_analysis,
                    brand_safety_data=brand_safety_analysis,
                    credibility_data=credibility_analysis,
                    recommendations=recommendations
                )
                db.add(result)
                
                # Update job status
                job.status = "completed"
                job.progress = 100
                job.completed_at = datetime.utcnow()
                job.result = {
                    "overall_score": overall_score,
                    "engagement": engagement_analysis,
                    "sentiment": sentiment_analysis,
                    "brand_safety": brand_safety_analysis,
                    "credibility": credibility_analysis,
                    "recommendations": recommendations,
                    "profile": profile_data
                }
                await db.commit()
                
                logger.info(f"Analysis completed for {handle} on {platform}")
                
            except Exception as e:
                logger.error(f"Analysis failed for {handle}: {str(e)}")
                
                job = await db.get(AnalysisJob, job_id)
                if job:
                    job.status = "failed"
                    job.error_message = str(e)
                    job.progress = 0
                    await db.commit()
                
                raise
    
    # Run the async function in the Celery task
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(run_analysis())

@celery_app.task(name='cleanup_old_jobs')
def cleanup_old_jobs():
    """
    Clean up old completed/failed jobs and their associated data
    """
    async def cleanup():
        async with AsyncSessionLocal() as db:
            try:
                cutoff_date = datetime.utcnow() - timedelta(days=7)
                
                # Delete old jobs
                stmt = select(AnalysisJob).where(
                    AnalysisJob.created_at < cutoff_date,
                    AnalysisJob.status.in_(['completed', 'failed'])
                )
                result = await db.execute(stmt)
                old_jobs = result.scalars().all()
                
                for job in old_jobs:
                    await db.delete(job)
                
                await db.commit()
                logger.info(f"Cleaned up {len(old_jobs)} old jobs")
                
            except Exception as e:
                logger.error(f"Cleanup failed: {str(e)}")
                await db.rollback()
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(cleanup())