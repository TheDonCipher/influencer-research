"""
Simple test script for verifying Gemini integration with evidence extraction
"""
import asyncio
import json
import os
from typing import List, Dict, Any
from pydantic import BaseModel

# Add the backend directory to Python path
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import only what we need
from models import Evidence

# Import Google Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("❌ Gemini not available")

class SimpleGeminiTest:
    def __init__(self):
        self.gemini_enabled = GEMINI_AVAILABLE and os.getenv("GEMINI_API_KEY")
        if self.gemini_enabled:
            genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
            self.model = genai.GenerativeModel('gemini-pro')
        else:
            print("⚠️  Gemini integration disabled - API key not configured")

    async def test_sentiment_analysis(self, posts_data: List[Dict], profile_data: Dict) -> Dict[str, Any]:
        """Test sentiment analysis with Gemini evidence extraction"""
        
        if not self.gemini_enabled:
            return {
                "score": 75,
                "overall_sentiment": "positive",
                "key_insights": ["Fallback mode - Gemini not configured"],
                "evidence": []
            }
        
        # Format posts for Gemini analysis
        posts_text = ""
        for post in posts_data:
            posts_text += f"Post {post['id']}: {post['caption']}\n"
        
        prompt = f"""
        Analyze the sentiment of this influencer's recent posts and provide evidence.
        
        Profile: {profile_data['username']} - {profile_data['biography']}
        
        Posts:
        {posts_text}
        
        Return a JSON response with this exact structure:
        {{
            "score": <number 0-100>,
            "overall_sentiment": "<positive|negative|neutral>",
            "key_insights": ["insight1", "insight2"],
            "evidence": [
                {{
                    "evidence_type": "sentiment_indicator",
                    "source_post_url": "https://instagram.com/p/post_id",
                    "snippet": "relevant text snippet from post",
                    "ai_justification": "why this indicates sentiment"
                }}
            ]
        }}
        
        Focus on finding specific posts that demonstrate the overall sentiment.
        """
        
        try:
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                
                # Validate evidence structure
                validated_evidence = []
                for evidence_data in result.get('evidence', []):
                    try:
                        evidence = Evidence(**evidence_data)
                        validated_evidence.append(evidence.model_dump())
                    except Exception as e:
                        print(f"⚠️  Invalid evidence format: {e}")
                
                result['evidence'] = validated_evidence
                return result
            else:
                print("❌ Could not extract JSON from Gemini response")
                return {
                    "score": 50,
                    "overall_sentiment": "neutral",
                    "key_insights": ["Could not parse Gemini response"],
                    "evidence": []
                }
                
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            return {
                "score": 50,
                "overall_sentiment": "neutral",
                "key_insights": ["Gemini API error occurred"],
                "evidence": []
            }

async def run_simple_test():
    """Run a simple test of Gemini integration"""
    
    print("🧪 Simple Gemini Integration Test")
    print("=" * 50)
    
    # Sample test data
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
        }
    ]
    
    sample_profile = {
        "username": "test_influencer",
        "biography": "Photography enthusiast sharing tips and inspiration",
        "followers_count": 10000,
        "is_verified": False
    }
    
    try:
        # Initialize test
        tester = SimpleGeminiTest()
        
        if not tester.gemini_enabled:
            print("⚠️  Gemini integration is disabled")
            print("Set GEMINI_API_KEY environment variable to enable")
            return
        
        print("✅ Gemini integration enabled")
        
        # Test sentiment analysis
        print("\n📊 Testing Sentiment Analysis with Evidence...")
        result = await tester.test_sentiment_analysis(sample_posts, sample_profile)
        
        print(f"✅ Sentiment Score: {result['score']}/100")
        print(f"✅ Overall Sentiment: {result['overall_sentiment']}")
        print(f"✅ Key Insights: {result['key_insights']}")
        print(f"✅ Evidence Count: {len(result.get('evidence', []))}")
        
        if result.get('evidence'):
            print("\n📋 Sample Evidence:")
            for i, evidence in enumerate(result['evidence'][:2]):  # Show first 2
                print(f"  Evidence {i+1}:")
                print(f"    Type: {evidence['evidence_type']}")
                print(f"    Snippet: {evidence['snippet']}")
                print(f"    Justification: {evidence['ai_justification']}")
                print(f"    Source: {evidence['source_post_url']}")
                print()
        
        print("🎉 Simple Gemini Integration Test Completed!")
        
        # Save results
        with open("simple_gemini_test_results.json", "w") as f:
            json.dump(result, f, indent=2, default=str)
        
        print("📄 Results saved to simple_gemini_test_results.json")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_simple_test())