from sqlalchemy import create_engine, Column, String, DateTime, Integer, Text, JSON, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func
from datetime import datetime
import os
from typing import Generator

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/sponsorscope")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def init_db():
    Base.metadata.create_all(bind=engine)

class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(36), unique=True, index=True, nullable=False)
    handle = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)
    status = Column(String(50), default="queued")  # queued, processing, completed, failed
    progress = Column(Integer, default=0)
    result = Column(JSON, nullable=True)
    error = Column(Text, nullable=True)
    callback_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class InfluencerData(Base):
    __tablename__ = "influencer_data"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(36), unique=True, index=True, nullable=False)
    handle = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)
    profile_data = Column(JSON, nullable=False)
    analysis_data = Column(JSON, nullable=False)
    recommendations = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ScrapingCache(Base):
    __tablename__ = "scraping_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    handle = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)
    data = Column(JSON, nullable=False)
    cached_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)
    
class ApiUsage(Base):
    __tablename__ = "api_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(36), nullable=False)
    api_type = Column(String(50), nullable=False)  # apify, openai, brightdata
    endpoint = Column(String(255), nullable=False)
    tokens_used = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())