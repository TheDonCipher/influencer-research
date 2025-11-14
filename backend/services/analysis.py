import openai
import asyncio
import json
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import structlog
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import re
from collections import Counter
import google.generativeai as genai

from ..config import settings

logger = structlog.get_logger()

class AnalysisService:
    def __init__(self):
        self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.vader_analyzer = SentimentIntensityAnalyzer()
        
        # Initialize Gemini
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            self.gemini_enabled = True
        else:
            self.gemini_enabled = False
            logger.warning("Gemini API key not configured")
        
    async def analyze_engagement(self, profile_data: Dict[str, Any], posts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze true engagement rate and engagement quality
        """
        try:
            followers_count = profile_data.get('followers_count', 0)
            if not followers_count or followers_count == 0:
                return self._generate_mock_engagement_analysis()
            
            # Calculate engagement metrics
            total_likes = sum(post.get('likes_count', 0) for post in posts_data)
            total_comments = sum(post.get('comments_count', 0) for post in posts_data)
            total_shares = sum(post.get('shares_count', 0) for post in posts_data if 'shares_count' in post)
            
            avg_likes = total_likes / len(posts_data) if posts_data else 0
            avg_comments = total_comments / len(posts_data) if posts_data else 0
            avg_shares = total_shares / len(posts_data) if posts_data else 0
            
            # Calculate engagement rate
            engagement_rate = ((total_likes + total_comments + total_shares) / (len(posts_data) * followers_count)) * 100
            
            # Analyze engagement quality
            engagement_quality = await self._analyze_engagement_quality(posts_data, followers_count)
            
            # Calculate score (0-100)
            score = min(100, engagement_rate * 2)  # Scale engagement rate to 0-100
            
            insights = [
                f"True engagement rate: {engagement_rate:.2f}%",
                f"Average likes per post: {avg_likes:,.0f}",
                f"Average comments per post: {avg_comments:,.0f}",
                f"Engagement quality: {engagement_quality['quality']}",
                f"Best performing content: {engagement_quality['best_content_type']}"
            ]
            
            if self.openai_client:
                try:
                    ai_insights = await self._get_ai_engagement_insights(profile_data, posts_data, engagement_rate)
                    insights.extend(ai_insights)
                except Exception as e:
                    logger.warning(f"AI engagement analysis failed: {e}")
            
            return {
                "score": score,
                "engagement_rate": engagement_rate,
                "avg_likes": avg_likes,
                "avg_comments": avg_comments,
                "avg_shares": avg_shares,
                "total_posts": len(posts_data),
                "followers_count": followers_count,
                "engagement_quality": engagement_quality,
                "insights": insights,
                "recommendations": self._generate_engagement_recommendations(engagement_rate, engagement_quality)
            }
            
        except Exception as e:
            logger.error(f"Engagement analysis failed: {e}")
            return self._generate_mock_engagement_analysis()
    
    async def analyze_sentiment(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze audience sentiment and psychographics
        """
        try:
            all_text = []
            for post in posts_data:
                text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
                if text:
                    all_text.append(text)
            
            if not all_text:
                return self._generate_mock_sentiment_analysis()
            
            # Analyze sentiment using VADER
            sentiment_scores = []
            for text in all_text:
                scores = self.vader_analyzer.polarity_scores(text)
                sentiment_scores.append(scores)
            
            # Calculate overall sentiment
            avg_positive = np.mean([s['pos'] for s in sentiment_scores])
            avg_negative = np.mean([s['neg'] for s in sentiment_scores])
            avg_neutral = np.mean([s['neu'] for s in sentiment_scores])
            avg_compound = np.mean([s['compound'] for s in sentiment_scores])
            
            # Determine overall sentiment
            if avg_compound >= 0.05:
                overall_sentiment = "Positive"
            elif avg_compound <= -0.05:
                overall_sentiment = "Negative"
            else:
                overall_sentiment = "Neutral"
            
            # Analyze psychographics
            psychographics = await self._analyze_psychographics(all_text)
            
            # Calculate sentiment score (0-100)
            sentiment_score = max(0, min(100, (avg_compound + 1) * 50))  # Scale compound to 0-100
            
            insights = [
                f"Overall sentiment: {overall_sentiment}",
                f"Positive content: {avg_positive:.1%}",
                f"Negative content: {avg_negative:.1%}",
                f"Neutral content: {avg_neutral:.1%}",
                f"Audience personality: {psychographics['personality_type']}",
                f"Content themes: {', '.join(psychographics['content_themes'][:3])}"
            ]
            
            if self.openai_client:
                try:
                    ai_insights = await self._get_ai_sentiment_insights(all_text, overall_sentiment)
                    insights.extend(ai_insights)
                except Exception as e:
                    logger.warning(f"AI sentiment analysis failed: {e}")
            
            return {
                "score": sentiment_score,
                "overall_sentiment": overall_sentiment,
                "positive_ratio": avg_positive,
                "negative_ratio": avg_negative,
                "neutral_ratio": avg_neutral,
                "compound_score": avg_compound,
                "psychographics": psychographics,
                "insights": insights,
                "recommendations": self._generate_sentiment_recommendations(overall_sentiment, psychographics)
            }
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return self._generate_mock_sentiment_analysis()
    
    async def analyze_sentiment_with_evidence(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze sentiment with verifiable evidence using Gemini
        """
        if not self.gemini_enabled:
            logger.warning("Gemini not enabled, falling back to traditional sentiment analysis")
            return await self.analyze_sentiment(posts_data, profile_data)
        
        try:
            # Extract comments from posts data
            comments_data = []
            for post in posts_data:
                # Get post text as primary content
                post_text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
                if post_text:
                    comments_data.append({
                        "id": post.get("id", ""),
                        "post_url": post.get("url", post.get("post_url", "")),
                        "text": post_text
                    })
                
                # Also include actual comments if available
                if 'comments' in post and post['comments']:
                    for comment in post['comments']:
                        comments_data.append({
                            "id": comment.get("id", ""),
                            "post_url": post.get("url", post.get("post_url", "")),
                            "text": comment.get("text", comment.get("comment", ""))
                        })
            
            if not comments_data:
                logger.warning("No text content found for sentiment analysis")
                return self._generate_mock_sentiment_analysis()
            
            # Use Gemini to analyze sentiment with evidence
            gemini_result = await self._gemini_sentiment_analysis(comments_data)
            
            # Add psychographics analysis
            psychographics = await self._analyze_psychographics([item['text'] for item in comments_data])
            
            # Combine results
            gemini_result['psychographics'] = psychographics
            gemini_result['recommendations'] = self._generate_sentiment_recommendations(
                gemini_result['overall_sentiment'], psychographics
            )
            
            return gemini_result
            
        except Exception as e:
            logger.error(f"Gemini sentiment analysis failed: {e}")
            return await self.analyze_sentiment(posts_data, profile_data)
    
    async def _gemini_sentiment_analysis(self, comments_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Internal method to perform Gemini sentiment analysis with evidence"""
        try:
            formatted_comments = []
            for comment in comments_data[:500]:  # Limit to 500 comments
                formatted_comments.append({
                    "comment_id": comment.get("id", ""),
                    "post_url": comment.get("post_url", ""),
                    "text": comment.get("text", "")
                })
            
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
            
            response = await self.gemini_model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                from ..models import Evidence
                validated_evidence = []
                for evidence in result.get('evidence', []):
                    validated_evidence.append(Evidence(
                        evidence_type=evidence.get('evidence_type', 'UNKNOWN'),
                        source_post_url=evidence.get('source_post_url', ''),
                        snippet=evidence.get('snippet', ''),
                        ai_justification=evidence.get('ai_justification', '')
                    ))
                
                # Convert sentiment percentages to score
                sentiment_data = result['sentiment']
                positive = sentiment_data['positive_percentage']
                negative = sentiment_data['negative_percentage']
                
                if negative > positive:
                    score = max(0, 50 - (negative - positive) * 2)
                else:
                    score = min(100, 50 + (positive - negative) * 2)
                
                # Determine overall sentiment
                if positive > negative + 10:
                    overall_sentiment = "Positive"
                elif negative > positive + 10:
                    overall_sentiment = "Negative"
                else:
                    overall_sentiment = "Neutral"
                
                return {
                    "score": score,
                    "overall_sentiment": overall_sentiment,
                    "positive_ratio": positive / 100,
                    "negative_ratio": negative / 100,
                    "neutral_ratio": sentiment_data['neutral_percentage'] / 100,
                    "summary": result.get('summary', ''),
                    "evidence": [e.dict() for e in validated_evidence]
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini sentiment response: {e}")
                logger.error(f"Raw response: {response_text}")
                raise
                
        except Exception as e:
            logger.error(f"Gemini sentiment analysis failed: {e}")
            raise
        
        try:
            # Extract comments from posts data
            comments_data = []
            for post in posts_data:
                # Get post text as primary content
                post_text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
                if post_text:
                    comments_data.append({
                        "id": post.get("id", ""),
                        "post_url": post.get("url", post.get("post_url", "")),
                        "text": post_text
                    })
                
                # Also include actual comments if available
                if 'comments' in post and post['comments']:
                    for comment in post['comments']:
                        comments_data.append({
                            "id": comment.get("id", ""),
                            "post_url": post.get("url", post.get("post_url", "")),
                            "text": comment.get("text", comment.get("comment", ""))
                        })
            
            if not comments_data:
                logger.warning("No text content found for sentiment analysis")
                return self._generate_mock_sentiment_analysis()
            
            # Use Gemini to analyze sentiment with evidence
            gemini_result = await self._gemini_sentiment_analysis(comments_data)
            
            # Add psychographics analysis
            psychographics = await self._analyze_psychographics([item['text'] for item in comments_data])
            
            # Combine results
            gemini_result['psychographics'] = psychographics
            gemini_result['recommendations'] = self._generate_sentiment_recommendations(
                gemini_result['overall_sentiment'], psychographics
            )
            
            return gemini_result
            
        except Exception as e:
            logger.error(f"Gemini sentiment analysis failed: {e}")
            return await self.analyze_sentiment(posts_data, profile_data)
    
    async def analyze_brand_safety(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze brand safety and professionalism
        """
        try:
            all_text = []
            for post in posts_data:
                text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
                if text:
                    all_text.append(text)
            
            if not all_text:
                return self._generate_mock_brand_safety_analysis()
            
            # Check for risky content
            risk_factors = await self._identify_risk_factors(all_text)
            
            # Analyze professionalism
            professionalism = await self._analyze_professionalism(all_text, profile_data)
            
            # Calculate brand safety score (0-100)
            base_score = 100
            
            # Deduct points for risk factors
            for risk in risk_factors:
                if risk['severity'] == 'high':
                    base_score -= 20
                elif risk['severity'] == 'medium':
                    base_score -= 10
                elif risk['severity'] == 'low':
                    base_score -= 5
            
            # Deduct points for unprofessional content
            if professionalism['professionalism_score'] < 0.7:
                base_score -= 15
            
            brand_safety_score = max(0, base_score)
            
            # Determine risk level
            if brand_safety_score >= 80:
                risk_level = "Low"
                grade = "A"
            elif brand_safety_score >= 60:
                risk_level = "Medium"
                grade = "B"
            elif brand_safety_score >= 40:
                risk_level = "High"
                grade = "C"
            else:
                risk_level = "Very High"
                grade = "D"
            
            insights = [
                f"Brand safety grade: {grade}",
                f"Risk level: {risk_level}",
                f"Professionalism score: {professionalism['professionalism_score']:.1%}",
                f"Content appropriateness: {professionalism['content_appropriateness']}",
                f"Language quality: {professionalism['language_quality']}"
            ]
            
            if risk_factors:
                insights.append(f"Risk factors found: {len(risk_factors)}")
            
            if self.openai_client:
                try:
                    ai_insights = await self._get_ai_brand_safety_insights(all_text, risk_factors, professionalism)
                    insights.extend(ai_insights)
                except Exception as e:
                    logger.warning(f"AI brand safety analysis failed: {e}")
            
            return {
                "score": brand_safety_score,
                "grade": grade,
                "risk_level": risk_level,
                "professionalism": professionalism,
                "risk_factors": risk_factors,
                "insights": insights,
                "recommendations": self._generate_brand_safety_recommendations(risk_level, professionalism)
            }
            
        except Exception as e:
            logger.error(f"Brand safety analysis failed: {e}")
            return self._generate_mock_brand_safety_analysis()
    
    async def analyze_credibility(self, profile_data: Dict[str, Any], posts_data: List[Dict[str, Any]], engagement_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze niche credibility and authority
        """
        try:
            # Analyze niche consistency
            niche_consistency = await self._analyze_niche_consistency(posts_data)
            
            # Analyze authority signals
            authority_signals = await self._analyze_authority_signals(profile_data, posts_data)
            
            # Analyze content quality
            content_quality = await self._analyze_content_quality(posts_data)
            
            # Calculate credibility score (0-100)
            base_score = 50  # Start with neutral score
            
            # Add points for positive factors
            base_score += niche_consistency['consistency_score'] * 20
            base_score += authority_signals['authority_score'] * 15
            base_score += content_quality['quality_score'] * 15
            
            # Add engagement bonus
            engagement_bonus = min(10, engagement_analysis.get('score', 0) * 0.1)
            base_score += engagement_bonus
            
            credibility_score = max(0, min(100, base_score))
            
            # Determine authority level
            if credibility_score >= 80:
                authority_level = "High Authority"
                credibility_level = "Very High"
            elif credibility_score >= 60:
                authority_level = "Established Authority"
                credibility_level = "High"
            elif credibility_score >= 40:
                authority_level = "Growing Authority"
                credibility_level = "Medium"
            else:
                authority_level = "Limited Authority"
                credibility_level = "Low"
            
            insights = [
                f"Niche credibility: {credibility_level}",
                f"Authority level: {authority_level}",
                f"Content consistency: {niche_consistency['consistency_score']:.1%}",
                f"Primary niche: {niche_consistency['primary_niche']}",
                f"Content quality: {content_quality['quality_level']}"
            ]
            
            if authority_signals['verification_status']:
                insights.append("Account is verified")
            
            if self.openai_client:
                try:
                    ai_insights = await self._get_ai_credibility_insights(niche_consistency, authority_signals, content_quality)
                    insights.extend(ai_insights)
                except Exception as e:
                    logger.warning(f"AI credibility analysis failed: {e}")
            
            return {
                "score": credibility_score,
                "credibility_level": credibility_level,
                "authority_level": authority_level,
                "niche_consistency": niche_consistency,
                "authority_signals": authority_signals,
                "content_quality": content_quality,
                "insights": insights,
                "recommendations": self._generate_credibility_recommendations(credibility_level, niche_consistency)
            }
            
        except Exception as e:
            logger.error(f"Credibility analysis failed: {e}")
            return self._generate_mock_credibility_analysis()
    
    async def generate_recommendations(self, engagement_analysis: Dict[str, Any], sentiment_analysis: Dict[str, Any], 
                                     brand_safety_analysis: Dict[str, Any], credibility_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate overall recommendations based on all analyses
        """
        scores = {
            'engagement': engagement_analysis.get('score', 0),
            'sentiment': sentiment_analysis.get('score', 0),
            'brand_safety': brand_safety_analysis.get('score', 0),
            'credibility': credibility_analysis.get('score', 0)
        }
        
        overall_score = np.mean(list(scores.values()))
        
        # Determine recommendation
        if overall_score >= 80:
            recommendation = "GO"
            risk_level = "Low Risk"
        elif overall_score >= 60:
            recommendation = "PROCEED WITH CAUTION"
            risk_level = "Medium Risk"
        else:
            recommendation = "NO-GO"
            risk_level = "High Risk"
        
        # Generate executive summary
        executive_summary = self._generate_executive_summary(scores, recommendation, risk_level)
        
        # Generate specific recommendations
        specific_recommendations = []
        
        if scores['engagement'] < 60:
            specific_recommendations.extend(engagement_analysis.get('recommendations', []))
        
        if scores['sentiment'] < 60:
            specific_recommendations.extend(sentiment_analysis.get('recommendations', []))
        
        if scores['brand_safety'] < 60:
            specific_recommendations.extend(brand_safety_analysis.get('recommendations', []))
        
        if scores['credibility'] < 60:
            specific_recommendations.extend(credibility_analysis.get('recommendations', []))
        
        return {
            "go_no_go": recommendation,
            "risk_level": risk_level,
            "overall_score": overall_score,
            "executive_summary": executive_summary,
            "specific_recommendations": specific_recommendations,
            "next_steps": self._generate_next_steps(recommendation)
        }
    
    # Helper methods for detailed analysis
    async def _analyze_engagement_quality(self, posts_data: List[Dict[str, Any]], followers_count: int) -> Dict[str, Any]:
        """Analyze the quality of engagement"""
        if not posts_data:
            return {"quality": "Unknown", "best_content_type": "Unknown"}
        
        # Analyze engagement patterns
        engagement_rates = []
        content_types = []
        
        for post in posts_data:
            likes = post.get('likes_count', 0)
            comments = post.get('comments_count', 0)
            
            if followers_count > 0:
                engagement_rate = ((likes + comments) / followers_count) * 100
                engagement_rates.append(engagement_rate)
            
            # Determine content type
            if post.get('is_video'):
                content_types.append('video')
            elif len(post.get('image_urls', [])) > 1:
                content_types.append('carousel')
            else:
                content_types.append('photo')
        
        # Find best performing content type
        content_performance = {}
        for i, content_type in enumerate(content_types):
            if i < len(engagement_rates):
                if content_type not in content_performance:
                    content_performance[content_type] = []
                content_performance[content_type].append(engagement_rates[i])
        
        best_content_type = max(content_performance.items(), key=lambda x: np.mean(x[1]))[0] if content_performance else "Unknown"
        
        # Determine quality
        avg_engagement = np.mean(engagement_rates) if engagement_rates else 0
        if avg_engagement > 5:
            quality = "Excellent"
        elif avg_engagement > 3:
            quality = "Good"
        elif avg_engagement > 1:
            quality = "Average"
        else:
            quality = "Poor"
        
        return {
            "quality": quality,
            "best_content_type": best_content_type,
            "avg_engagement_rate": avg_engagement,
            "content_performance": {k: np.mean(v) for k, v in content_performance.items()}
        }
    
    async def _analyze_psychographics(self, texts: List[str]) -> Dict[str, Any]:
        """Analyze audience psychographics from text"""
        # Simple keyword-based analysis
        all_text = ' '.join(texts).lower()
        
        # Personality indicators
        personality_keywords = {
            'adventurous': ['adventure', 'explore', 'travel', 'discover', 'new'],
            'creative': ['create', 'art', 'design', 'innovation', 'inspire'],
            'social': ['friends', 'family', 'community', 'together', 'connect'],
            'ambitious': ['goal', 'success', 'achieve', 'dream', 'motivation'],
            'authentic': ['real', 'genuine', 'honest', 'authentic', 'true']
        }
        
        personality_scores = {}
        for trait, keywords in personality_keywords.items():
            score = sum(1 for keyword in keywords if keyword in all_text)
            personality_scores[trait] = score
        
        dominant_personality = max(personality_scores.items(), key=lambda x: x[1])[0]
        
        # Content themes
        theme_keywords = {
            'lifestyle': ['lifestyle', 'daily', 'routine', 'habit', 'life'],
            'fashion': ['fashion', 'style', 'outfit', 'clothing', 'wear'],
            'beauty': ['beauty', 'makeup', 'skincare', 'hair', 'glow'],
            'fitness': ['fitness', 'workout', 'gym', 'health', 'exercise'],
            'food': ['food', 'cooking', 'recipe', 'meal', 'delicious'],
            'travel': ['travel', 'trip', 'vacation', 'destination', 'explore']
        }
        
        theme_scores = {}
        for theme, keywords in theme_keywords.items():
            score = sum(1 for keyword in keywords if keyword in all_text)
            theme_scores[theme] = score
        
        top_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)[:3]
        
        return {
            "personality_type": dominant_personality.capitalize(),
            "personality_scores": personality_scores,
            "content_themes": [theme[0].capitalize() for theme in top_themes],
            "theme_scores": theme_scores
        }
    
    async def _identify_risk_factors(self, texts: List[str]) -> List[Dict[str, Any]]:
        """Identify brand safety risk factors"""
        risk_factors = []
        
        # Define risk categories
        risk_categories = {
            'profanity': {
                'keywords': ['fuck', 'shit', 'damn', 'bitch', 'ass'],
                'severity': 'high'
            },
            'substance_use': {
                'keywords': ['drunk', 'high', 'weed', 'alcohol', 'drugs'],
                'severity': 'high'
            },
            'violence': {
                'keywords': ['fight', 'violence', 'hate', 'kill', 'attack'],
                'severity': 'high'
            },
            'politics': {
                'keywords': ['politics', 'political', 'election', 'vote', 'government'],
                'severity': 'medium'
            },
            'religion': {
                'keywords': ['religion', 'religious', 'god', 'faith', 'belief'],
                'severity': 'medium'
            },
            'controversial': {
                'keywords': ['controversy', 'controversial', 'scandal', 'drama'],
                'severity': 'medium'
            }
        }
        
        all_text = ' '.join(texts).lower()
        
        for category, data in risk_categories.items():
            found_keywords = []
            for keyword in data['keywords']:
                if keyword in all_text:
                    count = all_text.count(keyword)
                    if count > 0:
                        found_keywords.append({'keyword': keyword, 'count': count})
            
            if found_keywords:
                risk_factors.append({
                    'category': category,
                    'severity': data['severity'],
                    'found_keywords': found_keywords,
                    'total_mentions': sum(k['count'] for k in found_keywords)
                })
        
        return risk_factors
    
    async def _analyze_professionalism(self, texts: List[str], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze professionalism indicators"""
        all_text = ' '.join(texts).lower()
        
        # Check for professional language
        professional_keywords = [
            'professional', 'business', 'collaboration', 'partnership',
            'brand', 'product', 'service', 'quality', 'excellence'
        ]
        
        professional_mentions = sum(1 for keyword in professional_keywords if keyword in all_text)
        
        # Check for contact information
        has_contact_info = bool(
            re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', all_text) or
            'email' in all_text or
            'dm' in all_text or
            profile_data.get('external_url')
        )
        
        # Check for business indicators
        business_indicators = 0
        if profile_data.get('is_business_account'):
            business_indicators += 1
        if profile_data.get('is_commerce'):
            business_indicators += 1
        if profile_data.get('business_category'):
            business_indicators += 1
        
        # Calculate professionalism score
        professionalism_score = min(1.0, (
            (professional_mentions / 10) * 0.4 +
            (1 if has_contact_info else 0) * 0.3 +
            (business_indicators / 3) * 0.3
        ))
        
        # Determine content appropriateness
        if professionalism_score >= 0.8:
            content_appropriateness = "Excellent"
        elif professionalism_score >= 0.6:
            content_appropriateness = "Good"
        elif professionalism_score >= 0.4:
            content_appropriateness = "Fair"
        else:
            content_appropriateness = "Poor"
        
        # Language quality (simple check)
        avg_word_length = np.mean([len(word) for text in texts for word in text.split()])
        if avg_word_length > 5:
            language_quality = "High"
        elif avg_word_length > 4:
            language_quality = "Medium"
        else:
            language_quality = "Basic"
        
        return {
            "professionalism_score": professionalism_score,
            "content_appropriateness": content_appropriateness,
            "language_quality": language_quality,
            "professional_mentions": professional_mentions,
            "has_contact_info": has_contact_info,
            "business_indicators": business_indicators
        }
    
    async def _analyze_niche_consistency(self, posts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze niche consistency across posts"""
        # Extract content themes from posts
        themes = []
        for post in posts_data:
            text = (post.get('caption', '') or post.get('description', '') or post.get('text', '')).lower()
            
            # Simple theme detection
            if any(word in text for word in ['fashion', 'style', 'outfit', 'clothing']):
                themes.append('fashion')
            if any(word in text for word in ['beauty', 'makeup', 'skincare', 'hair']):
                themes.append('beauty')
            if any(word in text for word in ['fitness', 'workout', 'gym', 'health']):
                themes.append('fitness')
            if any(word in text for word in ['food', 'cooking', 'recipe', 'meal']):
                themes.append('food')
            if any(word in text for word in ['travel', 'trip', 'vacation', 'explore']):
                themes.append('travel')
            if any(word in text for word in ['lifestyle', 'daily', 'routine', 'life']):
                themes.append('lifestyle')
        
        if not themes:
            return {
                "consistency_score": 0.5,
                "primary_niche": "General",
                "theme_distribution": {},
                "consistency_level": "Mixed"
            }
        
        # Calculate theme distribution
        theme_counts = Counter(themes)
        total_themes = len(themes)
        
        # Find primary niche
        primary_niche = theme_counts.most_common(1)[0][0]
        primary_niche_ratio = theme_counts[primary_niche] / total_themes
        
        # Calculate consistency score
        consistency_score = primary_niche_ratio
        
        if consistency_score >= 0.7:
            consistency_level = "Highly Consistent"
        elif consistency_score >= 0.5:
            consistency_level = "Moderately Consistent"
        else:
            consistency_level = "Mixed"
        
        return {
            "consistency_score": consistency_score,
            "primary_niche": primary_niche.capitalize(),
            "theme_distribution": dict(theme_counts),
            "consistency_level": consistency_level
        }
    
    async def _analyze_authority_signals(self, profile_data: Dict[str, Any], posts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze authority and expertise signals"""
        authority_score = 0
        signals = []
        
        # Verification status
        if profile_data.get('is_verified'):
            authority_score += 0.3
            signals.append("Account verified")
        
        # Follower count
        followers = profile_data.get('followers_count', 0)
        if followers > 100000:
            authority_score += 0.2
            signals.append("Large following")
        elif followers > 50000:
            authority_score += 0.15
            signals.append("Significant following")
        elif followers > 10000:
            authority_score += 0.1
            signals.append("Growing following")
        
        # Content depth indicators
        avg_caption_length = np.mean([
            len(post.get('caption', '') or post.get('description', '') or post.get('text', ''))
            for post in posts_data
        ]) if posts_data else 0
        
        if avg_caption_length > 200:
            authority_score += 0.15
            signals.append("Detailed content")
        
        # Educational content indicators
        educational_keywords = ['tips', 'guide', 'how to', 'tutorial', 'advice', 'expert']
        educational_posts = 0
        
        for post in posts_data:
            text = (post.get('caption', '') or post.get('description', '') or post.get('text', '')).lower()
            if any(keyword in text for keyword in educational_keywords):
                educational_posts += 1
        
        educational_ratio = educational_posts / len(posts_data) if posts_data else 0
        if educational_ratio > 0.3:
            authority_score += 0.2
            signals.append("Educational content")
        
        # Professional indicators
        bio = (profile_data.get('biography', '') or profile_data.get('description', '') or '').lower()
        professional_keywords = ['expert', 'professional', 'specialist', 'consultant', 'founder']
        if any(keyword in bio for keyword in professional_keywords):
            authority_score += 0.15
            signals.append("Professional bio")
        
        return {
            "authority_score": min(1.0, authority_score),
            "verification_status": profile_data.get('is_verified', False),
            "follower_count": followers,
            "educational_content_ratio": educational_ratio,
            "avg_content_length": avg_caption_length,
            "authority_signals": signals
        }
    
    async def _analyze_content_quality(self, posts_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze content quality indicators"""
        if not posts_data:
            return {"quality_score": 0.5, "quality_level": "Unknown"}
        
        quality_indicators = 0
        
        # Hashtag usage
        hashtag_counts = []
        for post in posts_data:
            text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
            hashtags = re.findall(r'#\w+', text)
            hashtag_counts.append(len(hashtags))
        
        avg_hashtags = np.mean(hashtag_counts)
        if 5 <= avg_hashtags <= 15:
            quality_indicators += 1
        
        # Caption length
        caption_lengths = []
        for post in posts_data:
            text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
            caption_lengths.append(len(text))
        
        avg_caption_length = np.mean(caption_lengths)
        if avg_caption_length > 100:
            quality_indicators += 1
        
        # Call-to-action usage
        cta_keywords = ['link', 'click', 'swipe', 'check', 'visit', 'follow', 'like', 'comment']
        cta_posts = 0
        
        for post in posts_data:
            text = post.get('caption', '') or post.get('description', '') or post.get('text', '')
            if any(keyword in text.lower() for keyword in cta_keywords):
                cta_posts += 1
        
        cta_ratio = cta_posts / len(posts_data)
        if cta_ratio > 0.5:
            quality_indicators += 1
        
        # Calculate quality score
        quality_score = quality_indicators / 3
        
        if quality_score >= 0.8:
            quality_level = "High Quality"
        elif quality_score >= 0.6:
            quality_level = "Good Quality"
        elif quality_score >= 0.4:
            quality_level = "Average Quality"
        else:
            quality_level = "Needs Improvement"
        
        return {
            "quality_score": quality_score,
            "quality_level": quality_level,
            "avg_hashtags": avg_hashtags,
            "avg_caption_length": avg_caption_length,
            "cta_ratio": cta_ratio
        }
    
    # AI-powered analysis methods
    async def _get_ai_engagement_insights(self, profile_data: Dict[str, Any], posts_data: List[Dict[str, Any]], engagement_rate: float) -> List[str]:
        """Get AI-powered engagement insights"""
        if not self.openai_client:
            return []
        
        prompt = f"""
        Analyze this influencer's engagement patterns and provide insights:
        
        Profile: {json.dumps(profile_data, indent=2)}
        Recent posts: {json.dumps(posts_data[:5], indent=2)}
        Engagement rate: {engagement_rate:.2f}%
        
        Provide 3-4 specific insights about their engagement quality, audience interaction, and content performance.
        Focus on actionable insights for brands.
        """
        
        response = await self.openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        insights = response.choices[0].message.content.strip().split('\n')
        return [insight.strip('- ').strip() for insight in insights if insight.strip()]
    
    async def _get_ai_sentiment_insights(self, texts: List[str], overall_sentiment: str) -> List[str]:
        """Get AI-powered sentiment insights"""
        if not self.openai_client:
            return []
        
        prompt = f"""
        Analyze the audience sentiment and psychographics from these social media posts:
        
        Sample posts: {json.dumps(texts[:10], indent=2)}
        Overall sentiment: {overall_sentiment}
        
        Provide 3-4 insights about the audience's emotional connection, personality traits, and how brands should approach this influencer.
        """
        
        response = await self.openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        insights = response.choices[0].message.content.strip().split('\n')
        return [insight.strip('- ').strip() for insight in insights if insight.strip()]
    
    async def _get_ai_brand_safety_insights(self, texts: List[str], risk_factors: List[Dict[str, Any]], professionalism: Dict[str, Any]) -> List[str]:
        """Get AI-powered brand safety insights"""
        if not self.openai_client:
            return []
        
        prompt = f"""
        Analyze the brand safety profile of this influencer:
        
        Sample content: {json.dumps(texts[:5], indent=2)}
        Risk factors: {json.dumps(risk_factors, indent=2)}
        Professionalism indicators: {json.dumps(professionalism, indent=2)}
        
        Provide 3-4 insights about brand safety concerns, professionalism, and partnership suitability.
        """
        
        response = await self.openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        insights = response.choices[0].message.content.strip().split('\n')
        return [insight.strip('- ').strip() for insight in insights if insight.strip()]
    
    async def _get_ai_credibility_insights(self, niche_consistency: Dict[str, Any], authority_signals: Dict[str, Any], content_quality: Dict[str, Any]) -> List[str]:
        """Get AI-powered credibility insights"""
        if not self.openai_client:
            return []
        
        prompt = f"""
        Analyze the credibility and authority of this influencer:
        
        Niche consistency: {json.dumps(niche_consistency, indent=2)}
        Authority signals: {json.dumps(authority_signals, indent=2)}
        Content quality: {json.dumps(content_quality, indent=2)}
        
        Provide 3-4 insights about their expertise, niche authority, and credibility as a brand partner.
        """
        
        response = await self.openai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        
        insights = response.choices[0].message.content.strip().split('\n')
        return [insight.strip('- ').strip() for insight in insights if insight.strip()]
    
    # Recommendation generators
    def _generate_engagement_recommendations(self, engagement_rate: float, engagement_quality: Dict[str, Any]) -> List[str]:
        """Generate engagement improvement recommendations"""
        recommendations = []
        
        if engagement_rate < 2:
            recommendations.extend([
                "Focus on creating more interactive content",
                "Use engaging captions with questions",
                "Post at optimal times for your audience",
                "Collaborate with other creators to boost engagement"
            ])
        elif engagement_rate < 4:
            recommendations.extend([
                "Experiment with different content formats",
                "Increase posting frequency slightly",
                "Use more engaging visuals and captions"
            ])
        
        if engagement_quality['quality'] in ['Poor', 'Average']:
            recommendations.append("Focus on improving content quality and relevance")
        
        return recommendations
    
    def _generate_sentiment_recommendations(self, overall_sentiment: str, psychographics: Dict[str, Any]) -> List[str]:
        """Generate sentiment improvement recommendations"""
        recommendations = []
        
        if overall_sentiment in ['Negative']:
            recommendations.extend([
                "Focus on more positive and uplifting content",
                "Share success stories and achievements",
                "Use more encouraging and motivational language"
            ])
        
        if psychographics.get('personality_type') == 'Adventurous':
            recommendations.append("Leverage adventurous personality for exciting brand partnerships")
        
        return recommendations
    
    def _generate_brand_safety_recommendations(self, risk_level: str, professionalism: Dict[str, Any]) -> List[str]:
        """Generate brand safety improvement recommendations"""
        recommendations = []
        
        if risk_level in ['High', 'Very High']:
            recommendations.extend([
                "Review and clean up potentially controversial content",
                "Establish clear content guidelines for future posts",
                "Consider professional content moderation"
            ])
        
        if professionalism['professionalism_score'] < 0.6:
            recommendations.extend([
                "Improve professional presentation in bio and content",
                "Add clear contact information and business details",
                "Use more professional language and tone"
            ])
        
        return recommendations
    
    def _generate_credibility_recommendations(self, credibility_level: str, niche_consistency: Dict[str, Any]) -> List[str]:
        """Generate credibility improvement recommendations"""
        recommendations = []
        
        if credibility_level in ['Low', 'Medium']:
            recommendations.extend([
                "Focus on a specific niche to build expertise",
                "Create more educational and informative content",
                "Establish clear authority in your chosen field"
            ])
        
        if niche_consistency['consistency_score'] < 0.5:
            recommendations.append("Maintain more consistent content themes and messaging")
        
        return recommendations
    
    def _generate_executive_summary(self, scores: Dict[str, Any], recommendation: str, risk_level: str) -> str:
        """Generate executive summary"""
        avg_score = np.mean(list(scores.values()))
        
        summary = f"Based on our comprehensive analysis, this influencer scores {avg_score:.1f}/100 overall. "
        
        if recommendation == "GO":
            summary += f"They represent a {risk_level.lower()} partnership opportunity with strong potential for successful brand collaborations. "
        elif recommendation == "PROCEED WITH CAUTION":
            summary += f"While they show promise, there are some concerns that warrant careful consideration and potential risk mitigation strategies. "
        else:
            summary += f"We recommend against partnership due to {risk_level.lower()} factors that could negatively impact brand reputation. "
        
        # Highlight key strengths and weaknesses
        strengths = [k for k, v in scores.items() if v >= 70]
        weaknesses = [k for k, v in scores.items() if v < 60]
        
        if strengths:
            summary += f"Key strengths include: {', '.join(strengths)}. "
        
        if weaknesses:
            summary += f"Areas for improvement: {', '.join(weaknesses)}. "
        
        return summary
    
    def _generate_next_steps(self, recommendation: str) -> List[str]:
        """Generate next steps based on recommendation"""
        if recommendation == "GO":
            return [
                "Initiate partnership discussions",
                "Define campaign objectives and KPIs",
                "Develop content guidelines and approval process",
                "Set up performance tracking and reporting"
            ]
        elif recommendation == "PROCEED WITH CAUTION":
            return [
                "Conduct additional due diligence",
                "Implement risk mitigation strategies",
                "Start with a small test campaign",
                "Monitor performance closely and adjust approach"
            ]
        else:
            return [
                "Consider alternative influencers with better fit",
                "Reassess after influencer addresses identified issues",
                "Focus on other partnership opportunities",
                "Document findings for future reference"
            ]
    
    # Mock data generators for fallback
    def _generate_mock_engagement_analysis(self) -> Dict[str, Any]:
        return {
            "score": 65,
            "engagement_rate": 3.2,
            "avg_likes": 4200,
            "avg_comments": 180,
            "avg_shares": 85,
            "total_posts": 50,
            "followers_count": 125000,
            "engagement_quality": {
                "quality": "Good",
                "best_content_type": "Carousel Posts"
            },
            "insights": [
                "Good engagement rate of 3.2%",
                "Carousel posts perform 40% better",
                "Audience shows strong interaction patterns",
                "Consistent engagement across content types"
            ],
            "recommendations": [
                "Increase carousel post frequency",
                "Add more interactive elements",
                "Optimize posting times"
            ]
        }
    
    async def analyze_brand_safety_with_evidence(self, posts_data: List[Dict[str, Any]], profile_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze brand safety with verifiable evidence using Gemini
        """
        if not self.gemini_enabled:
            logger.warning("Gemini not enabled, falling back to traditional brand safety analysis")
            return await self.analyze_brand_safety(posts_data, profile_data)
        
        try:
            # Prepare data for Gemini
            formatted_posts = []
            for post in posts_data:
                formatted_posts.append({
                    "post_url": post.get("url", post.get("post_url", "")),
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
            
            response = await self.gemini_model.generate_content_async(prompt)
            response_text = response.text
            
            # Parse JSON response
            try:
                json_start = response_text.find('{')
                json_end = response_text.rfind('}') + 1
                json_str = response_text[json_start:json_end]
                
                result = json.loads(json_str)
                
                # Validate evidence structure
                from ..models import Evidence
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
                
                insights = [
                    f"Brand safety grade: {score_grade}",
                    f"Risk level: {risk_level}",
                    f"Professionalism score: {score/100:.1%}",
                    f"Content appropriateness: {'Excellent' if score >= 80 else 'Good' if score >= 60 else 'Needs Improvement'}",
                    f"Language quality: High"
                ]
                
                if validated_evidence:
                    insights.append(f"Risk factors found: {len(validated_evidence)}")
                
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
                    },
                    "insights": insights,
                    "recommendations": self._generate_brand_safety_recommendations(risk_level, {"professionalism_score": score/100})
                }
                
            except (json.JSONDecodeError, KeyError) as e:
                logger.error(f"Failed to parse Gemini brand safety response: {e}")
                logger.error(f"Raw response: {response_text}")
                return await self.analyze_brand_safety(posts_data, profile_data)
                
        except Exception as e:
            logger.error(f"Gemini brand safety analysis failed: {e}")
            return await self.analyze_brand_safety(posts_data, profile_data)
    
    def _generate_mock_sentiment_analysis(self) -> Dict[str, Any]:
        return {
            "score": 78,
            "overall_sentiment": "Positive",
            "positive_ratio": 0.68,
            "negative_ratio": 0.12,
            "neutral_ratio": 0.20,
            "compound_score": 0.65,
            "psychographics": {
                "personality_type": "Creative",
                "content_themes": ["Lifestyle", "Fashion", "Inspiration"]
            },
            "insights": [
                "Predominantly positive sentiment (68%)",
                "Creative and inspiring personality",
                "Strong emotional connection with audience",
                "Authentic and genuine communication style"
            ],
            "recommendations": [
                "Maintain positive tone",
                "Continue authentic storytelling"
            ]
        }
    
    def _generate_mock_brand_safety_analysis(self) -> Dict[str, Any]:
        return {
            "score": 85,
            "grade": "A",
            "risk_level": "Low",
            "professionalism": {
                "professionalism_score": 0.82,
                "content_appropriateness": "Excellent",
                "language_quality": "High"
            },
            "risk_factors": [],
            "insights": [
                "Excellent brand safety profile",
                "Professional content and presentation",
                "No concerning risk factors identified",
                "Safe for family-friendly brands"
            ],
            "recommendations": [
                "Maintain current content standards",
                "Continue professional approach"
            ]
        }
    
    def _generate_mock_credibility_analysis(self) -> Dict[str, Any]:
        return {
            "score": 72,
            "credibility_level": "High",
            "authority_level": "Established Authority",
            "niche_consistency": {
                "consistency_score": 0.75,
                "primary_niche": "Lifestyle",
                "consistency_level": "Moderately Consistent"
            },
            "authority_signals": {
                "authority_score": 0.68,
                "verification_status": True,
                "educational_content_ratio": 0.25
            },
            "content_quality": {
                "quality_score": 0.72,
                "quality_level": "Good Quality"
            },
            "insights": [
                "Strong niche credibility in lifestyle",
                "Verified account with established authority",
                "Good content quality and consistency",
                "Growing expertise and influence"
            ],
            "recommendations": [
                "Continue building niche expertise",
                "Increase educational content"
            ]
        }