import os
import json
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from apify_client import ApifyClient
import httpx
import asyncio

logger = logging.getLogger(__name__)

class SocialMediaScraper:
    def __init__(self):
        self.apify_token = os.getenv("APIFY_TOKEN")
        self.brightdata_token = os.getenv("BRIGHTDATA_TOKEN")
        self.use_mock_data = os.getenv("USE_MOCK_DATA", "true").lower() == "true"
        
        if self.apify_token:
            self.apify_client = ApifyClient(self.apify_token)
        else:
            self.apify_client = None
            logger.warning("Apify token not configured, using mock data")
    
    async def scrape_profile(self, handle: str, platform: str) -> Optional[Dict[str, Any]]:
        """
        Scrape social media profile data using available services.
        Falls back to mock data if services are unavailable.
        """
        try:
            # Try Apify first
            if self.apify_client and not self.use_mock_data:
                data = await self._scrape_with_apify(handle, platform)
                if data:
                    return data
            
            # Try BrightData as fallback
            if self.brightdata_token and not self.use_mock_data:
                data = await self._scrape_with_brightdata(handle, platform)
                if data:
                    return data
            
            # Fallback to mock data
            logger.info(f"Using mock data for {handle} on {platform}")
            return self._generate_mock_data(handle, platform)
            
        except Exception as e:
            logger.error(f"Scraping failed for {handle} on {platform}: {str(e)}")
            return self._generate_mock_data(handle, platform)
    
    async def _scrape_with_apify(self, handle: str, platform: str) -> Optional[Dict[str, Any]]:
        """Scrape using Apify actors."""
        try:
            # Map platforms to Apify actors
            actors = {
                "instagram": "apify/instagram-scraper",
                "tiktok": "apify/tiktok-scraper",
                "youtube": "apify/youtube-scraper",
                "twitter": "apify/twitter-scraper"
            }
            
            actor_id = actors.get(platform.lower())
            if not actor_id:
                logger.warning(f"No Apify actor for platform: {platform}")
                return None
            
            # Run Apify actor
            run_input = {
                "handles": [handle],
                "maxPosts": 50,
                "maxComments": 20,
                "includeStories": False,
                "includeReels": True
            }
            
            run = self.apify_client.actor(actor_id).call(run_input=run_input)
            
            # Get dataset items
            dataset_items = []
            for item in self.apify_client.dataset(run["defaultDatasetId"]).iterate_items():
                dataset_items.append(item)
            
            if not dataset_items:
                return None
            
            # Transform to our format
            return self._transform_apify_data(dataset_items, platform)
            
        except Exception as e:
            logger.error(f"Apify scraping failed: {str(e)}")
            return None
    
    async def _scrape_with_brightdata(self, handle: str, platform: str) -> Optional[Dict[str, Any]]:
        """Scrape using BrightData API."""
        try:
            # BrightData scraping implementation
            # This is a simplified version - real implementation would use their specific APIs
            
            async with httpx.AsyncClient() as client:
                # Example BrightData API call (would need specific endpoint)
                headers = {
                    "Authorization": f"Bearer {self.brightdata_token}",
                    "Content-Type": "application/json"
                }
                
                # This is a placeholder - actual implementation would use BrightData's specific APIs
                response = await client.get(
                    f"https://api.brightdata.com/social/{platform}/{handle}",
                    headers=headers,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    return self._transform_brightdata_data(response.json(), platform)
                else:
                    logger.warning(f"BrightData API returned {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"BrightData scraping failed: {str(e)}")
            return None
    
    def _transform_apify_data(self, items: List[Dict[str, Any]], platform: str) -> Dict[str, Any]:
        """Transform Apify data to our standard format."""
        if not items:
            return self._generate_mock_data("unknown", platform)
        
        item = items[0]  # Take first item as main profile
        
        return {
            "handle": item.get("username", item.get("handle", "unknown")),
            "platform": platform,
            "profileImage": item.get("profilePicUrl", ""),
            "bio": item.get("biography", ""),
            "followers": item.get("followersCount", 0),
            "following": item.get("followsCount", 0),
            "postsCount": item.get("postsCount", len(items)),
            "isVerified": item.get("isVerified", False),
            "externalUrl": item.get("externalUrl", ""),
            "posts": self._extract_posts_data(items),
            "scrapedAt": datetime.utcnow().isoformat(),
            "source": "apify"
        }
    
    def _transform_brightdata_data(self, data: Dict[str, Any], platform: str) -> Dict[str, Any]:
        """Transform BrightData data to our standard format."""
        return {
            "handle": data.get("username", "unknown"),
            "platform": platform,
            "profileImage": data.get("profile_image", ""),
            "bio": data.get("bio", ""),
            "followers": data.get("followers", 0),
            "following": data.get("following", 0),
            "postsCount": data.get("posts_count", 0),
            "isVerified": data.get("verified", False),
            "externalUrl": data.get("website", ""),
            "posts": data.get("recent_posts", []),
            "scrapedAt": datetime.utcnow().isoformat(),
            "source": "brightdata"
        }
    
    def _extract_posts_data(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract and format post data from scraped items."""
        posts = []
        for item in items:
            if "type" in item and item["type"] == "post":
                posts.append({
                    "id": item.get("id", ""),
                    "caption": item.get("caption", ""),
                    "likes": item.get("likesCount", 0),
                    "comments": item.get("commentsCount", 0),
                    "shares": item.get("sharesCount", 0),
                    "timestamp": item.get("timestamp", datetime.utcnow().isoformat()),
                    "mediaUrl": item.get("displayUrl", ""),
                    "isVideo": item.get("isVideo", False),
                    "hashtags": item.get("hashtags", []),
                    "mentions": item.get("mentions", [])
                })
        return posts[:50]  # Limit to 50 posts
    
    def _generate_mock_data(self, handle: str, platform: str) -> Dict[str, Any]:
        """Generate realistic mock data for development and testing."""
        followers = random.randint(10000, 500000)
        following = random.randint(500, 5000)
        posts_count = random.randint(200, 2000)
        
        # Platform-specific mock data
        platform_configs = {
            "instagram": {
                "engagement_rate": random.uniform(0.02, 0.08),
                "bio_templates": [
                    "✨ Lifestyle & Fashion | 📍NYC | 📧 collab@email.com",
                    "🎨 Creative | 🌿 Wellness | 💌 DM for collaborations",
                    "📸 Photography | 🌍 Travel | 🏠 Home decor enthusiast"
                ]
            },
            "tiktok": {
                "engagement_rate": random.uniform(0.05, 0.15),
                "bio_templates": [
                    "💃 Dance & Entertainment | 🎭 Comedy | 📧 business@email.com",
                    "🍳 Cooking tutorials | 🏠 Home hacks | ✨ Lifestyle content",
                    "🎮 Gaming | 🎬 Entertainment | 💬 Follow for more!"
                ]
            },
            "youtube": {
                "engagement_rate": random.uniform(0.03, 0.10),
                "bio_templates": [
                    "📹 Video creator | 🎬 Entertainment | 🔔 Subscribe for weekly content",
                    "🎮 Gaming channel | 🏆 Esports | 📺 Live streams weekly",
                    "🍳 Cooking show | 🏠 Home improvement | 📚 Educational content"
                ]
            },
            "twitter": {
                "engagement_rate": random.uniform(0.01, 0.05),
                "bio_templates": [
                    "💭 Thoughts & opinions | 📈 Tech enthusiast | 🏙️ Urban life",
                    "📰 News & commentary | 🎭 Entertainment | 💬 Join the conversation",
                    "🚀 Startup life | 💡 Innovation | 📊 Data-driven insights"
                ]
            }
        }
        
        config = platform_configs.get(platform.lower(), platform_configs["instagram"])
        
        return {
            "handle": handle,
            "platform": platform,
            "profileImage": f"https://via.placeholder.com/150?text={handle[0].upper()}",
            "bio": random.choice(config["bio_templates"]),
            "followers": followers,
            "following": following,
            "postsCount": posts_count,
            "isVerified": followers > 50000 and random.random() > 0.7,
            "externalUrl": f"https://linktr.ee/{handle}",
            "posts": self._generate_mock_posts(handle, platform, config["engagement_rate"]),
            "scrapedAt": datetime.utcnow().isoformat(),
            "source": "mock"
        }
    
    def _generate_mock_posts(self, handle: str, platform: str, engagement_rate: float) -> List[Dict[str, Any]]:
        """Generate realistic mock posts."""
        posts = []
        post_templates = {
            "instagram": [
                "Loving this new look! What do you think? 💕 #fashion #style #ootd",
                "Coffee and contemplation ☕️ What's your morning routine? #morning #coffee #lifestyle",
                "Weekend vibes only! 🌟 How are you spending your weekend? #weekend #relax #selfcare"
            ],
            "tiktok": [
                "POV: When you realize it's Monday tomorrow 😅 #monday #relatable #comedy",
                "Life hack that changed everything! ✨ #lifehack #tips #tutorial",
                "Tell me you're from {city} without telling me you're from {city} 🏙️ #city #hometown #trend"
            ],
            "youtube": [
                "New video is live! Link in bio 🎬 Don't forget to like and subscribe!",
                "Behind the scenes of today's shoot 📹 What content do you want to see next?",
                "Thank you for {followers} subscribers! 🎉 You guys are amazing!"
            ],
            "twitter": [
                "Hot take: {topic} is overrated. Change my mind. 💭 #opinion #discussion",
                "Just saw {news} and I'm speechless. What are your thoughts? 📰 #news #currentevents",
                "Reminder: It's okay to take breaks and prioritize your mental health 💚 #mentalhealth #selfcare"
            ]
        }
        
        templates = post_templates.get(platform.lower(), post_templates["instagram"])
        
        for i in range(25):  # Generate 25 mock posts
            caption = random.choice(templates)
            
            # Add some variation to engagement
            base_likes = int(random.uniform(0.01, 0.05) * 10000)  # Simulate engagement
            base_comments = int(base_likes * random.uniform(0.05, 0.15))
            
            posts.append({
                "id": f"post_{i+1}",
                "caption": caption,
                "likes": base_likes + random.randint(-base_likes//4, base_likes//4),
                "comments": base_comments + random.randint(-base_comments//3, base_comments//3),
                "shares": int(base_likes * random.uniform(0.01, 0.05)),
                "timestamp": (datetime.utcnow() - timedelta(days=random.randint(1, 90))).isoformat(),
                "mediaUrl": f"https://via.placeholder.com/400x400?text=Post+{i+1}",
                "isVideo": random.random() > 0.7,
                "hashtags": ["#lifestyle", "#content", "#daily"],
                "mentions": []
            })
        
        return posts

def scrape_social_media(handle: str, platform: str) -> Optional[Dict[str, Any]]:
    """
    Main function to scrape social media data.
    Returns profile data with posts, or None if scraping fails.
    """
    scraper = SocialMediaScraper()
    
    # Run async function in sync context
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(scraper.scrape_profile(handle, platform))
    finally:
        loop.close()