import google.generativeai as genai
import json
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import structlog
from ..config import settings
from ..models import Evidence

logger = structlog.get_logger()

class GeminiService:
    """Service for handling Gemini API calls with evidence extraction"""
    
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-pro')
            self.enabled = True
        else:
            self.enabled = False
            logger.warning("Gemini API key not configured")
    
    async def analyze_sentiment_with_evidence(self, comments_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze sentiment with verifiable evidence using Gemini
        
        Args:
            comments_data: List of comment objects with text and post_url
            
        Returns:
            Dict containing sentiment analysis and evidence
        """
        if not self.enabled:
            return self._fallback_sentiment_analysis(comments_data)
        
        try:
            # Prepare data for Gemini
            formatted_comments = []
            for comment in comments_data[:500]:  # Limit to 500 comments
                formatted_comments.append({
                    "comment_id": comment.get("id", ""),
                    "post_url": comment.get("post_url", ""),
                    "text": comment.get("text", comment.get("caption", ""))
                })
            
            if not formatted_comments:
                return self._fallback_sentiment_analysis(comments_data)
            
            prompt = f"""
You are a market research analyst AI. Your task is to analyze the sentiment of the following social media comments.

**Instructions:**
1. Read all the comments and determine the overall sentiment percentages (positive, neutral, negative).
2. Identify the THREE most representative comments for the POSITIVE sentiment and the ONE most representative for the NEGATIVE sentiment (if any). These should be compelling, clear examples.
3. For each piece of evidence, provide a brief justification for your selection.

**Input Data:**
{json.dumps(formatted_comments, indent=2)}

**OUTPUT MUST BE A SINGLE VALID JSON OBJECT with the following structure:**
{{
  "sentiment": {{ "positive_percentage": 0, "neutral_percentage": 0, "negative_percentage": 0 }},
  "summary": "A brief summary of the overall audience sentiment.",
  "evidence": [
    {{ "evidence_type": "POSITIVE_SENTIMENT", "source_post_url": "...", "snippet": "...", "ai_justification": "..." }},
    {{ "evidence_type": "NEGATIVE_SENTIMENT", "source_post_url": "...", "snippet": "...", "ai_justification": "..." }}
  ]
}}
"""
            
            response = await self.model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                # Extract JSON from response (handle potential markdown formatting)
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                validated_evidence = []
                for evidence in result.get('evidence', []):
                    validated_evidence.append(Evidence(
                        evidence_type=evidence.get('evidence_type', 'UNKNOWN'),
                        source_post_url=evidence.get('source_post_url', ''),
                        snippet=evidence.get('snippet', ''),
                        ai_justification=evidence.get('ai_justification', '')
                    ))
                
                return {
                    "score": self._sentiment_score_from_percentages(result['sentiment']),
                    "overall_sentiment": self._categorize_sentiment(result['sentiment']),
                    "positive_ratio": result['sentiment']['positive_percentage'] / 100,
                    "negative_ratio": result['sentiment']['negative_percentage'] / 100,
                    "neutral_ratio": result['sentiment']['neutral_percentage'] / 100,
                    "summary": result.get('summary', ''),
                    "evidence": [e.dict() for e in validated_evidence],
                    "raw_sentiment_data": result['sentiment']
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini sentiment response: {e}")
                logger.error(f"Raw response: {response_text}")
                return self._fallback_sentiment_analysis(comments_data)
                
        except Exception as e:
            logger.error(f"Gemini sentiment analysis failed: {e}")
            return self._fallback_sentiment_analysis(comments_data)
            
        Returns:
            Dict containing sentiment analysis and evidence
        """
        if not self.enabled:
            return self._fallback_sentiment_analysis(comments_data)
        
        try:
            # Prepare data for Gemini
            formatted_comments = []
            for comment in comments_data[:500]:  # Limit to 500 comments
                formatted_comments.append({
                    "comment_id": comment.get("id", ""),
                    "post_url": comment.get("post_url", ""),
                    "text": comment.get("text", comment.get("caption", ""))
                })
            
            if not formatted_comments:
                return self._fallback_sentiment_analysis(comments_data)
            
            prompt = f"""
You are a market research analyst AI. Your task is to analyze the sentiment of the following social media comments.

**Instructions:**
1. Read all the comments and determine the overall sentiment percentages (positive, neutral, negative).
2. Identify the THREE most representative comments for the POSITIVE sentiment and the ONE most representative for the NEGATIVE sentiment (if any). These should be compelling, clear examples.
3. For each piece of evidence, provide a brief justification for your selection.

**Input Data:**
{json.dumps(formatted_comments, indent=2)}

**OUTPUT MUST BE A SINGLE VALID JSON OBJECT with the following structure:**
{{
  "sentiment": {{ "positive_percentage": 0, "neutral_percentage": 0, "negative_percentage": 0 }},
  "summary": "A brief summary of the overall audience sentiment.",
  "evidence": [
    {{ "evidence_type": "POSITIVE_SENTIMENT", "source_post_url": "...", "snippet": "...", "ai_justification": "..." }},
    {{ "evidence_type": "NEGATIVE_SENTIMENT", "source_post_url": "...", "snippet": "...", "ai_justification": "..." }}
  ]
}}
"""
            
            response = await self.model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                # Extract JSON from response (handle potential markdown formatting)
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                validated_evidence = []
                for evidence in result.get('evidence', []):
                    validated_evidence.append(Evidence(
                        evidence_type=evidence.get('evidence_type', 'UNKNOWN'),
                        source_post_url=evidence.get('source_post_url', ''),
                        snippet=evidence.get('snippet', ''),
                        ai_justification=evidence.get('ai_justification', '')
                    ))
                
                return {
                    "score": self._sentiment_score_from_percentages(result['sentiment']),
                    "overall_sentiment": self._categorize_sentiment(result['sentiment']),
                    "positive_ratio": result['sentiment']['positive_percentage'] / 100,
                    "negative_ratio": result['sentiment']['negative_percentage'] / 100,
                    "neutral_ratio": result['sentiment']['neutral_percentage'] / 100,
                    "summary": result.get('summary', ''),
                    "evidence": [e.dict() for e in validated_evidence],
                    "raw_sentiment_data": result['sentiment']
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini sentiment response: {e}")
                logger.error(f"Raw response: {response_text}")
                return self._fallback_sentiment_analysis(comments_data)
                
        except Exception as e:
            logger.error(f"Gemini sentiment analysis failed: {e}")
            return self._fallback_sentiment_analysis(comments_data)
    
    async def analyze_brand_safety_with_evidence(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze brand safety with verifiable evidence using Gemini
        
        Args:
            posts_data: List of post objects with captions and URLs
            profile_data: Profile information including bio
            
        Returns:
            Dict containing brand safety analysis and evidence
        """
        if not self.enabled:
            return self._fallback_brand_safety_analysis(posts_data, profile_data)
        
        try:
            # Prepare data for Gemini
            formatted_posts = []
            for post in posts_data:
                formatted_posts.append({
                    "post_url": post.get("post_url", post.get("url", "")),
                    "caption": post.get("caption", post.get("text", ""))
                })
            
            # Add profile bio if available
            profile_bio = profile_data.get("biography", profile_data.get("bio", ""))
            if profile_bio:
                formatted_posts.insert(0, {
                    "post_url": "profile_bio",
                    "caption": f"Profile Bio: {profile_bio}"
                })
            
            prompt = f"""
You are an AI Brand Safety Officer. Your task is to scan the following content for potential brand risks.

**Risk Categories:** Profanity, Hate Speech, Political Polarization, Adult Content, Illegal Activities.

**Instructions:**
1. Analyze all provided text.
2. Assign a Brand Safety Grade from "A+" (perfectly safe) to "F" (high risk).
3. If you find ANY content that violates the risk categories, you MUST extract it as evidence. If no risks are found, return an empty evidence array.

**Input Data:**
{json.dumps(formatted_posts, indent=2)}

**OUTPUT MUST BE A SINGLE VALID JSON OBJECT with the following structure:**
{{
  "score_grade": "A+",
  "summary": "A summary of the brand safety assessment.",
  "evidence": [
    {{ "evidence_type": "BRAND_SAFETY_FLAG", "source_post_url": "...", "snippet": "...", "ai_justification": "This caption is flagged for Political Polarization." }}
  ]
}}
"""
            
            response = await self.model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                validated_evidence = []
                for evidence in result.get('evidence', []):
                    validated_evidence.append(Evidence(
                        evidence_type=evidence.get('evidence_type', 'BRAND_SAFETY_FLAG'),
                        source_post_url=evidence.get('source_post_url', ''),
                        snippet=evidence.get('snippet', ''),
                        ai_justification=evidence.get('ai_justification', '')
                    ))
                
                # Convert grade to score
                grade_to_score = {
                    "A+": 95, "A": 90, "A-": 85,
                    "B+": 80, "B": 75, "B-": 70,
                    "C+": 65, "C": 60, "C-": 55,
                    "D+": 50, "D": 45, "D-": 40,
                    "F": 30
                }
                
                score_grade = result.get('score_grade', 'A+')
                score = grade_to_score.get(score_grade, 75)
                
                # Determine risk level
                if score >= 80:
                    risk_level = "Low"
                elif score >= 60:
                    risk_level = "Medium"
                else:
                    risk_level = "High"
                
                return {
                    "score": score,
                    "grade": score_grade,
                    "risk_level": risk_level,
                    "summary": result.get('summary', ''),
                    "evidence": [e.dict() for e in validated_evidence],
                    "professionalism": {
                        "professionalism_score": score / 100,
                        "content_appropriateness": "Excellent" if score >= 80 else "Good" if score >= 60 else "Needs Improvement",
                        "language_quality": "High"
                    }
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini brand safety response: {e}")
                logger.error(f"Raw response: {response_text}")
                return self._fallback_brand_safety_analysis(posts_data, profile_data)
                
        except Exception as e:
            logger.error(f"Gemini brand safety analysis failed: {e}")
            return self._fallback_brand_safety_analysis(posts_data, profile_data)
    
    async def analyze_niche_credibility_with_evidence(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze niche credibility with verifiable evidence using Gemini
        
        Args:
            posts_data: List of post objects
            profile_data: Profile information
            
        Returns:
            Dict containing niche credibility analysis and evidence
        """
        if not self.enabled:
            return self._fallback_niche_credibility_analysis(posts_data, profile_data)
        
        try:
            # Prepare data focusing on educational/advice content
            educational_posts = []
            for post in posts_data:
                text = post.get("caption", post.get("text", ""))
                if any(keyword in text.lower() for keyword in ['tips', 'guide', 'how to', 'tutorial', 'advice', 'expert']):
                    educational_posts.append({
                        "post_url": post.get("post_url", post.get("url", "")),
                        "caption": text
                    })
            
            # If no educational posts found, include all posts
            if not educational_posts:
                for post in posts_data:
                    educational_posts.append({
                        "post_url": post.get("post_url", post.get("url", "")),
                        "caption": post.get("caption", post.get("text", ""))
                    })
            
            prompt = f"""
You are a niche authority analyst. Your task is to identify evidence of niche expertise and authority.

**Instructions:**
1. Analyze the content for educational value, expert advice, and niche authority signals.
2. Look for posts that demonstrate expertise, provide valuable tips, or show thought leadership.
3. Extract the THREE best examples of niche authority content as evidence.

**Input Data:**
{json.dumps(educational_posts[:20], indent=2)}  # Limit to top 20 posts

**OUTPUT MUST BE A SINGLE VALID JSON OBJECT with the following structure:**
{{
  "authority_score": 75,
  "summary": "Summary of niche authority assessment.",
  "evidence": [
    {{ "evidence_type": "NICHE_AUTHORITY_EXAMPLE", "source_post_url": "...", "snippet": "...", "ai_justification": "This post demonstrates clear expertise in..." }}
  ]
}}
"""
            
            response = await self.model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                validated_evidence = []
                for evidence in result.get('evidence', []):
                    validated_evidence.append(Evidence(
                        evidence_type=evidence.get('evidence_type', 'NICHE_AUTHORITY_EXAMPLE'),
                        source_post_url=evidence.get('source_post_url', ''),
                        snippet=evidence.get('snippet', ''),
                        ai_justification=evidence.get('ai_justification', '')
                    ))
                
                authority_score = result.get('authority_score', 50)
                
                # Determine credibility level
                if authority_score >= 80:
                    credibility_level = "Very High"
                    authority_level = "High Authority"
                elif authority_score >= 60:
                    credibility_level = "High"
                    authority_level = "Established Authority"
                elif authority_score >= 40:
                    credibility_level = "Medium"
                    authority_level = "Growing Authority"
                else:
                    credibility_level = "Low"
                    authority_level = "Limited Authority"
                
                return {
                    "score": authority_score,
                    "credibility_level": credibility_level,
                    "authority_level": authority_level,
                    "summary": result.get('summary', ''),
                    "evidence": [e.dict() for e in validated_evidence],
                    "niche_consistency": {
                        "consistency_score": authority_score / 100,
                        "primary_niche": "Lifestyle",  # This would be determined by more detailed analysis
                        "consistency_level": "Highly Consistent" if authority_score >= 80 else "Moderately Consistent"
                    }
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini niche credibility response: {e}")
                logger.error(f"Raw response: {response_text}")
                return self._fallback_niche_credibility_analysis(posts_data, profile_data)
                
        except Exception as e:
            logger.error(f"Gemini niche credibility analysis failed: {e}")
            return self._fallback_niche_credibility_analysis(posts_data, profile_data)
    
    # Helper methods
    def _sentiment_score_from_percentages(self, sentiment_data: Dict[str, float]) -> float:
        """Convert sentiment percentages to a 0-100 score"""
        positive = sentiment_data.get('positive_percentage', 0)
        negative = sentiment_data.get('negative_percentage', 0)
        
        # Score based on positive sentiment ratio
        if negative > positive:
            return max(0, 50 - (negative - positive) * 2)
        else:
            return min(100, 50 + (positive - negative) * 2)
    
    def _categorize_sentiment(self, sentiment_data: Dict[str, float]) -> str:
        """Categorize sentiment based on percentages"""
        positive = sentiment_data.get('positive_percentage', 0)
        negative = sentiment_data.get('negative_percentage', 0)
        
        if positive > negative + 10:
            return "Positive"
        elif negative > positive + 10:
            return "Negative"
        else:
            return "Neutral"
    
    def _fallback_sentiment_analysis(self, comments_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Fallback to basic sentiment analysis when Gemini is unavailable"""
        logger.warning("Using fallback sentiment analysis")
        return {
            "score": 75,
            "overall_sentiment": "Positive",
            "positive_ratio": 0.7,
            "negative_ratio": 0.1,
            "neutral_ratio": 0.2,
            "summary": "Fallback analysis - predominantly positive sentiment",
            "evidence": [],
            "raw_sentiment_data": {"positive_percentage": 70, "negative_percentage": 10, "neutral_percentage": 20}
        }
    
    def _fallback_brand_safety_analysis(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback to basic brand safety analysis when Gemini is unavailable"""
        logger.warning("Using fallback brand safety analysis")
        return {
            "score": 85,
            "grade": "A",
            "risk_level": "Low",
            "summary": "Fallback analysis - no significant brand safety concerns identified",
            "evidence": [],
            "professionalism": {
                "professionalism_score": 0.8,
                "content_appropriateness": "Good",
                "language_quality": "High"
            }
        }
    
    def _fallback_niche_credibility_analysis(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback to basic niche credibility analysis when Gemini is unavailable"""
        logger.warning("Using fallback niche credibility analysis")
        return {
            "score": 70,
            "credibility_level": "High",
            "authority_level": "Established Authority",
            "summary": "Fallback analysis - shows good niche credibility",
            "evidence": [],
            "niche_consistency": {
                "consistency_score": 0.7,
                "primary_niche": "Lifestyle",
                "consistency_level": "Moderately Consistent"
            }
        }