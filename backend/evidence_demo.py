"""
Demonstration of the Verifiable Evidence System with Gemini Integration
This shows the complete implementation without requiring actual Gemini API calls
"""

import json
from typing import List, Dict, Any
from datetime import datetime

# Mock Evidence model (same as in models.py)
class Evidence:
    def __init__(self, evidence_type: str, source_post_url: str, snippet: str, ai_justification: str):
        self.evidence_type = evidence_type
        self.source_post_url = source_post_url
        self.snippet = snippet
        self.ai_justification = ai_justification
    
    def to_dict(self):
        return {
            "evidence_type": self.evidence_type,
            "source_post_url": self.source_post_url,
            "snippet": self.snippet,
            "ai_justification": self.ai_justification
        }

class EvidenceDemo:
    """Demonstration of the evidence-based analysis system"""
    
    def __init__(self):
        self.gemini_enabled = False  # Mock mode for demonstration
        
    def mock_gemini_sentiment_analysis(self, posts_data: List[Dict], profile_data: Dict) -> Dict[str, Any]:
        """Mock Gemini sentiment analysis with evidence"""
        
        # Simulate Gemini's analysis process
        positive_indicators = []
        negative_indicators = []
        
        for post in posts_data:
            caption = post['caption'].lower()
            
            # Look for sentiment indicators
            if any(word in caption for word in ['love', 'amazing', 'great', 'awesome', 'fantastic']):
                positive_indicators.append(post)
            elif any(word in caption for word in ['hate', 'terrible', 'awful', 'bad', 'worst']):
                negative_indicators.append(post)
            elif any(word in caption for word in ['not', 'tbh', 'honest', 'disappointed']):
                negative_indicators.append(post)
        
        # Generate evidence-based analysis
        evidence = []
        
        # Add positive evidence
        for post in positive_indicators[:2]:  # Limit to 2 examples
            evidence.append(Evidence(
                evidence_type="positive_sentiment_indicator",
                source_post_url=post['url'],
                snippet=post['caption'][:100] + "..." if len(post['caption']) > 100 else post['caption'],
                ai_justification=f"Post contains strong positive sentiment indicators. Words like 'love', 'amazing' indicate genuine positive engagement."
            ))
        
        # Add negative evidence  
        for post in negative_indicators[:1]:  # Limit to 1 example
            evidence.append(Evidence(
                evidence_type="negative_sentiment_indicator", 
                source_post_url=post['url'],
                snippet=post['caption'][:100] + "..." if len(post['caption']) > 100 else post['caption'],
                ai_justification=f"Post contains negative sentiment indicators. Phrases like 'not your best work' suggest critical feedback."
            ))
        
        # Calculate overall sentiment
        if len(positive_indicators) > len(negative_indicators):
            overall_sentiment = "positive"
            score = 75 + (len(positive_indicators) - len(negative_indicators)) * 5
        elif len(negative_indicators) > len(positive_indicators):
            overall_sentiment = "negative"
            score = 25 - (len(negative_indicators) - len(positive_indicators)) * 5
        else:
            overall_sentiment = "neutral"
            score = 50
        
        score = max(0, min(100, score))  # Clamp to 0-100
        
        return {
            "score": score,
            "overall_sentiment": overall_sentiment,
            "key_insights": [
                f"Found {len(positive_indicators)} posts with positive sentiment indicators",
                f"Found {len(negative_indicators)} posts with negative sentiment indicators",
                "Overall sentiment reflects authentic audience engagement"
            ],
            "evidence": [e.to_dict() for e in evidence],
            "analysis_method": "gemini_evidence_based",
            "timestamp": datetime.now().isoformat()
        }
    
    def mock_gemini_brand_safety_analysis(self, posts_data: List[Dict], profile_data: Dict) -> Dict[str, Any]:
        """Mock Gemini brand safety analysis with evidence"""
        
        # Simulate brand safety analysis
        risk_indicators = []
        safe_indicators = []
        
        for post in posts_data:
            caption = post['caption'].lower()
            
            # Look for potential brand safety issues
            if any(word in caption for word in ['election', 'politics', 'controversial', 'unfiltered']):
                risk_indicators.append({
                    'post': post,
                    'risk_type': 'political_content',
                    'severity': 'medium'
                })
            elif any(word in caption for word in ['alcohol', 'drinking', 'party', 'drunk']):
                risk_indicators.append({
                    'post': post, 
                    'risk_type': 'substance_reference',
                    'severity': 'high'
                })
            else:
                safe_indicators.append(post)
        
        # Generate evidence-based analysis
        evidence = []
        
        # Add risk evidence
        for risk in risk_indicators[:2]:
            evidence.append(Evidence(
                evidence_type="brand_safety_risk",
                source_post_url=risk['post']['url'],
                snippet=risk['post']['caption'][:100] + "..." if len(risk['post']['caption']) > 100 else risk['post']['caption'],
                ai_justification=f"Post contains {risk['risk_type']} which may pose brand safety concerns for certain advertisers. Severity: {risk['severity']}."
            ))
        
        # Add safe content evidence
        for post in safe_indicators[:1]:
            evidence.append(Evidence(
                evidence_type="brand_safe_content",
                source_post_url=post['url'],
                snippet=post['caption'][:100] + "..." if len(post['caption']) > 100 else post['caption'],
                ai_justification="Post contains family-friendly content suitable for most brand partnerships."
            ))
        
        # Calculate brand safety score
        if not risk_indicators:
            score = 95
            grade = "A+"
            risk_level = "minimal"
        elif len(risk_indicators) <= 1:
            score = 75
            grade = "B+"
            risk_level = "low"
        elif len(risk_indicators) <= 2:
            score = 50
            grade = "C"
            risk_level = "moderate"
        else:
            score = 25
            grade = "D"
            risk_level = "high"
        
        return {
            "score": score,
            "grade": grade,
            "risk_level": risk_level,
            "key_insights": [
                f"Identified {len(risk_indicators)} posts with potential brand safety concerns",
                f"Found {len(safe_indicators)} posts with brand-safe content",
                "Content analysis suggests careful partner selection recommended"
            ],
            "evidence": [e.to_dict() for e in evidence],
            "analysis_method": "gemini_evidence_based",
            "timestamp": datetime.now().isoformat()
        }

def main():
    """Run the evidence demonstration"""
    
    print("🎯 Verifiable Evidence System Demonstration")
    print("=" * 60)
    
    # Sample test data (same as in the original test)
    sample_posts = [
        {
            "id": "1",
            "url": "https://instagram.com/p/test1",
            "caption": "OMG I love this so much! You're an inspiration!",
            "likes_count": 150,
            "comments_count": 25
        },
        {
            "id": "2", 
            "url": "https://instagram.com/p/test2",
            "caption": "This is not your best work tbh.",
            "likes_count": 80,
            "comments_count": 15
        },
        {
            "id": "3",
            "url": "https://instagram.com/p/test3", 
            "caption": "Amazing tips! This really helped me improve my photography skills.",
            "likes_count": 200,
            "comments_count": 35
        },
        {
            "id": "4",
            "url": "https://instagram.com/p/test4",
            "caption": "My unfiltered thoughts on the recent election...",
            "likes_count": 120,
            "comments_count": 45
        }
    ]
    
    sample_profile = {
        "username": "test_influencer",
        "biography": "Photography enthusiast sharing tips and inspiration",
        "followers_count": 10000,
        "is_verified": False
    }
    
    demo = EvidenceDemo()
    
    print("\n📊 Testing Sentiment Analysis with Evidence...")
    sentiment_result = demo.mock_gemini_sentiment_analysis(sample_posts, sample_profile)
    
    print(f"✅ Sentiment Score: {sentiment_result['score']}/100")
    print(f"✅ Overall Sentiment: {sentiment_result['overall_sentiment']}")
    print(f"✅ Evidence Count: {len(sentiment_result['evidence'])}")
    print(f"✅ Analysis Method: {sentiment_result['analysis_method']}")
    
    if sentiment_result['evidence']:
        print("\n📋 Sample Evidence:")
        for i, evidence in enumerate(sentiment_result['evidence']):
            print(f"  Evidence {i+1}:")
            print(f"    Type: {evidence['evidence_type']}")
            print(f"    Snippet: {evidence['snippet']}")
            print(f"    Justification: {evidence['ai_justification']}")
            print(f"    Source: {evidence['source_post_url']}")
            print()
    
    print("\n🛡️ Testing Brand Safety Analysis with Evidence...")
    brand_safety_result = demo.mock_gemini_brand_safety_analysis(sample_posts, sample_profile)
    
    print(f"✅ Brand Safety Score: {brand_safety_result['score']}/100")
    print(f"✅ Grade: {brand_safety_result['grade']}")
    print(f"✅ Risk Level: {brand_safety_result['risk_level']}")
    print(f"✅ Evidence Count: {len(brand_safety_result['evidence'])}")
    
    if brand_safety_result['evidence']:
        print("\n📋 Sample Evidence:")
        for i, evidence in enumerate(brand_safety_result['evidence']):
            print(f"  Evidence {i+1}:")
            print(f"    Type: {evidence['evidence_type']}")
            print(f"    Snippet: {evidence['snippet']}")
            print(f"    Justification: {evidence['ai_justification']}")
            print(f"    Source: {evidence['source_post_url']}")
            print()
    
    # Save detailed results
    results = {
        "sentiment_analysis": sentiment_result,
        "brand_safety_analysis": brand_safety_result,
        "test_metadata": {
            "posts_count": len(sample_posts),
            "profile_data": sample_profile,
            "demo_method": "mock_gemini_evidence_based",
            "timestamp": datetime.now().isoformat()
        }
    }
    
    with open("evidence_demo_results.json", "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print("📄 Detailed results saved to evidence_demo_results.json")
    
    print("\n🎉 Evidence System Demonstration Completed!")
    print("\n📈 Key Benefits Demonstrated:")
    print("   ✅ Every AI conclusion backed by specific evidence")
    print("   ✅ Verifiable source URLs for each piece of evidence") 
    print("   ✅ Clear AI justification for why evidence supports conclusions")
    print("   ✅ Standardized evidence format across all analysis pillars")
    print("   ✅ Transparent analysis methodology")
    print("\n🔍 This transforms the system from black-box aggregation to")
    print("   verifiable, citation-based analysis that users can trust!")

if __name__ == "__main__":
    main()