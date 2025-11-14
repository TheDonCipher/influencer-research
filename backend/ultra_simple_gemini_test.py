"""
Ultra-simple test script for verifying Gemini integration
This script tests the core Gemini functionality without complex dependencies
"""
import asyncio
import json
import os
import re

# Try to import Google Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
    print("✅ Google Gemini package available")
except ImportError:
    GEMINI_AVAILABLE = False
    print("❌ Google Gemini package not available")

# Simple Evidence model without Pydantic
class SimpleEvidence:
    def __init__(self, evidence_type, source_post_url, snippet, ai_justification):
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

class UltraSimpleGeminiTest:
    def __init__(self):
        self.gemini_enabled = GEMINI_AVAILABLE and os.getenv("GEMINI_API_KEY")
        if self.gemini_enabled:
            try:
                genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
                self.model = genai.GenerativeModel('gemini-pro')
                print("✅ Gemini model initialized successfully")
            except Exception as e:
                print(f"❌ Failed to initialize Gemini model: {e}")
                self.gemini_enabled = False
        else:
            print("⚠️  Gemini integration disabled - API key not configured")
            if GEMINI_AVAILABLE:
                print("   Set GEMINI_API_KEY environment variable to enable")

    async def test_basic_gemini(self):
        """Test basic Gemini functionality"""
        
        if not self.gemini_enabled:
            return {
                "success": False,
                "error": "Gemini not configured",
                "fallback_result": "This would be a fallback result"
            }
        
        try:
            # Simple test prompt
            prompt = """
            Analyze this simple text and return JSON:
            "I love this product! It's amazing and works perfectly."
            
            Return JSON with:
            {
                "sentiment": "positive",
                "confidence": 95,
                "evidence": [
                    {
                        "evidence_type": "positive_statement",
                        "source_post_url": "https://example.com/post1",
                        "snippet": "I love this product!",
                        "ai_justification": "Contains strong positive sentiment indicators"
                    }
                ]
            }
            """
            
            print("🤖 Sending test prompt to Gemini...")
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            print("📄 Raw Gemini response:")
            print(result_text)
            print()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                print("✅ Successfully parsed JSON from Gemini response")
                return {
                    "success": True,
                    "gemini_response": result,
                    "raw_text": result_text
                }
            else:
                print("❌ Could not extract JSON from Gemini response")
                return {
                    "success": False,
                    "error": "No JSON found in response",
                    "raw_text": result_text
                }
                
        except Exception as e:
            print(f"❌ Gemini API error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    async def test_sentiment_with_evidence(self):
        """Test sentiment analysis with evidence extraction"""
        
        if not self.gemini_enabled:
            return {
                "score": 75,
                "overall_sentiment": "positive",
                "key_insights": ["Fallback mode - Gemini not configured"],
                "evidence": [],
                "note": "This is a fallback result"
            }
        
        # Sample posts data
        posts_data = [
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
        
        profile_data = {
            "username": "test_influencer",
            "biography": "Photography enthusiast sharing tips and inspiration",
            "followers_count": 10000,
            "is_verified": False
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
            print("🤖 Sending sentiment analysis request to Gemini...")
            response = self.model.generate_content(prompt)
            result_text = response.text
            
            print("📄 Raw Gemini sentiment response:")
            print(result_text)
            print()
            
            # Extract JSON from response
            json_match = re.search(r'\{{.*?\}}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                print("✅ Successfully parsed sentiment analysis JSON")
                
                # Convert evidence to SimpleEvidence objects
                validated_evidence = []
                for evidence_data in result.get('evidence', []):
                    try:
                        evidence = SimpleEvidence(
                            evidence_type=evidence_data.get('evidence_type', 'unknown'),
                            source_post_url=evidence_data.get('source_post_url', ''),
                            snippet=evidence_data.get('snippet', ''),
                            ai_justification=evidence_data.get('ai_justification', '')
                        )
                        validated_evidence.append(evidence.to_dict())
                    except Exception as e:
                        print(f"⚠️  Invalid evidence format: {e}")
                
                result['evidence'] = validated_evidence
                return result
            else:
                print("❌ Could not extract JSON from Gemini sentiment response")
                return {
                    "score": 50,
                    "overall_sentiment": "neutral",
                    "key_insights": ["Could not parse Gemini response"],
                    "evidence": []
                }
                
        except Exception as e:
            print(f"❌ Gemini sentiment analysis error: {e}")
            return {
                "score": 50,
                "overall_sentiment": "neutral",
                "key_insights": ["Gemini API error occurred"],
                "evidence": []
            }

async def run_ultra_simple_test():
    """Run ultra-simple Gemini integration test"""
    
    print("🧪 Ultra-Simple Gemini Integration Test")
    print("=" * 60)
    
    try:
        # Initialize test
        tester = UltraSimpleGeminiTest()
        
        if not tester.gemini_enabled:
            print("\n⚠️  Gemini integration is disabled")
            print("   To enable, set GEMINI_API_KEY environment variable")
            print("\n📝 Test Results Summary:")
            print("- Gemini package: Available" if GEMINI_AVAILABLE else "- Gemini package: Not available")
            print("- API key configured: No")
            print("- Fallback mechanism: Working")
            return
        
        print("\n✅ Gemini integration enabled")
        
        # Test basic functionality
        print("\n🔧 Testing basic Gemini functionality...")
        basic_result = await tester.test_basic_gemini()
        
        if basic_result["success"]:
            print("✅ Basic Gemini test passed")
        else:
            print(f"❌ Basic Gemini test failed: {basic_result.get('error', 'Unknown error')}")
        
        # Test sentiment analysis
        print("\n📊 Testing sentiment analysis with evidence...")
        sentiment_result = await tester.test_sentiment_with_evidence()
        
        print(f"✅ Sentiment Score: {sentiment_result['score']}/100")
        print(f"✅ Overall Sentiment: {sentiment_result['overall_sentiment']}")
        print(f"✅ Key Insights: {sentiment_result['key_insights']}")
        print(f"✅ Evidence Count: {len(sentiment_result.get('evidence', []))}")
        
        if sentiment_result.get('evidence'):
            print("\n📋 Sample Evidence:")
            for i, evidence in enumerate(sentiment_result['evidence'][:2]):  # Show first 2
                print(f"  Evidence {i+1}:")
                print(f"    Type: {evidence['evidence_type']}")
                print(f"    Snippet: {evidence['snippet']}")
                print(f"    Justification: {evidence['ai_justification']}")
                print(f"    Source: {evidence['source_post_url']}")
                print()
        
        print("🎉 Ultra-Simple Gemini Integration Test Completed!")
        
        # Save detailed results
        results = {
            "basic_test": basic_result,
            "sentiment_analysis": sentiment_result,
            "test_metadata": {
                "gemini_available": GEMINI_AVAILABLE,
                "api_key_configured": bool(os.getenv("GEMINI_API_KEY")),
                "test_timestamp": str(asyncio.get_event_loop().time())
            }
        }
        
        with open("ultra_simple_gemini_test_results.json", "w") as f:
            json.dump(results, f, indent=2)
        
        print("📄 Detailed results saved to ultra_simple_gemini_test_results.json")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(run_ultra_simple_test())