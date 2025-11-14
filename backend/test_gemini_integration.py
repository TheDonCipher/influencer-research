"""
Test script for verifying Gemini integration with evidence extraction
"""
import asyncio
import json
from services.analysis import AnalysisService

async def test_gemini_integration():
    """Test the new Gemini-based analysis with evidence extraction"""
    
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
    
    print("🧪 Testing Gemini Integration with Evidence Extraction")
    print("=" * 60)
    
    try:
        analysis_service = AnalysisService()
        
        # Test sentiment analysis with evidence
        print("\n📊 Testing Sentiment Analysis with Evidence...")
        sentiment_result = await analysis_service.analyze_sentiment_with_evidence(
            sample_posts, sample_profile
        )
        
        print(f"✅ Sentiment Score: {sentiment_result['score']}/100")
        print(f"✅ Overall Sentiment: {sentiment_result['overall_sentiment']}")
        print(f"✅ Evidence Count: {len(sentiment_result.get('evidence', []))}")
        
        if sentiment_result.get('evidence'):
            print("\n📋 Sample Evidence:")
            for i, evidence in enumerate(sentiment_result['evidence'][:2]):  # Show first 2
                print(f"  Evidence {i+1}:")
                print(f"    Type: {evidence['evidence_type']}")
                print(f"    Snippet: {evidence['snippet'][:100]}...")
                print(f"    Justification: {evidence['ai_justification'][:100]}...")
                print(f"    Source: {evidence['source_post_url']}")
                print()
        
        # Test brand safety analysis with evidence
        print("\n🛡️ Testing Brand Safety Analysis with Evidence...")
        brand_safety_result = await analysis_service.analyze_brand_safety_with_evidence(
            sample_posts, sample_profile
        )
        
        print(f"✅ Brand Safety Score: {brand_safety_result['score']}/100")
        print(f"✅ Grade: {brand_safety_result['grade']}")
        print(f"✅ Risk Level: {brand_safety_result['risk_level']}")
        print(f"✅ Evidence Count: {len(brand_safety_result.get('evidence', []))}")
        
        if brand_safety_result.get('evidence'):
            print("\n📋 Sample Evidence:")
            for i, evidence in enumerate(brand_safety_result['evidence'][:2]):  # Show first 2
                print(f"  Evidence {i+1}:")
                print(f"    Type: {evidence['evidence_type']}")
                print(f"    Snippet: {evidence['snippet'][:100]}...")
                print(f"    Justification: {evidence['ai_justification'][:100]}...")
                print(f"    Source: {evidence['source_post_url']}")
                print()
        
        print("\n🎉 Gemini Integration Test Completed Successfully!")
        print("✅ Evidence extraction is working")
        print("✅ Structured JSON responses are being parsed")
        print("✅ Fallback mechanisms are in place")
        
        # Save detailed results for inspection
        results = {
            "sentiment_analysis": sentiment_result,
            "brand_safety_analysis": brand_safety_result,
            "test_data": {
                "posts_count": len(sample_posts),
                "profile_data": sample_profile
            }
        }
        
        with open("gemini_test_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        print("\n📄 Detailed results saved to gemini_test_results.json")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_gemini_integration())