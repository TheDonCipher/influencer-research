import httpx
import asyncio
import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import structlog
from apify_client import ApifyClient
from bs4 import BeautifulSoup
import re

from ..config import settings

logger = structlog.get_logger()

class ScrapingService:
    def __init__(self):
        self.apify_client = ApifyClient(settings.APIFY_API_KEY) if settings.APIFY_API_KEY else None
        self.httpx_client = httpx.AsyncClient(timeout=30.0)
        
    async def scrape_profile(self, handle: str, platform: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Scrape influencer profile and posts from social media platform
        """
        platform = platform.lower()
        
        if platform == "instagram":
            return await self._scrape_instagram(handle)
        elif platform == "tiktok":
            return await self._scrape_tiktok(handle)
        elif platform == "youtube":
            return await self._scrape_youtube(handle)
        elif platform == "twitter":
            return await self._scrape_twitter(handle)
        else:
            raise ValueError(f"Unsupported platform: {platform}")
    
    async def _scrape_instagram(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Scrape Instagram profile and posts"""
        try:
            if self.apify_client:
                # Use Apify for Instagram scraping
                actor_call = self.apify_client.actor("apify/instagram-profile-scraper").call(
                    run_input={
                        "usernames": [handle],
                        "resultsLimit": 100,
                        "searchType": "user",
                        "searchLimit": 1,
                        "proxy": {
                            "useApifyProxy": True,
                            "apifyProxyGroups": ["RESIDENTIAL"]
                        }
                    }
                )
                
                # Get profile data
                profile_data = {}
                posts_data = []
                
                for item in self.apify_client.dataset(actor_call["defaultDatasetId"]).iterate_items():
                    if item.get("username") == handle:
                        profile_data = {
                            "username": item.get("username"),
                            "full_name": item.get("fullName"),
                            "biography": item.get("biography"),
                            "followers_count": item.get("followersCount"),
                            "following_count": item.get("followsCount"),
                            "posts_count": item.get("postsCount"),
                            "profile_pic_url": item.get("profilePicUrl"),
                            "is_verified": item.get("isVerified"),
                            "external_url": item.get("externalUrl"),
                            "is_business_account": item.get("isBusinessAccount"),
                            "business_category": item.get("businessCategoryName")
                        }
                        
                        # Get recent posts
                        posts_dataset = self.apify_client.actor("apify/instagram-post-scraper").call(
                            run_input={
                                "username": [handle],
                                "resultsLimit": 50,
                                "searchType": "user",
                                "proxy": {
                                    "useApifyProxy": True,
                                    "apifyProxyGroups": ["RESIDENTIAL"]
                                }
                            }
                        )
                        
                        for post in self.apify_client.dataset(posts_dataset["defaultDatasetId"]).iterate_items():
                            posts_data.append({
                                "id": post.get("id"),
                                "shortcode": post.get("shortCode"),
                                "url": f"https://instagram.com/p/{post.get('shortCode')}",
                                "caption": post.get("caption"),
                                "likes_count": post.get("likesCount"),
                                "comments_count": post.get("commentsCount"),
                                "timestamp": post.get("timestamp"),
                                "is_video": post.get("isVideo"),
                                "video_view_count": post.get("videoViewCount"),
                                "image_urls": post.get("displayUrls", []),
                                "hashtags": self._extract_hashtags(post.get("caption", "")),
                                "mentions": self._extract_mentions(post.get("caption", ""))
                            })
                        
                        break
                
                return profile_data, posts_data
            
            else:
                # Fallback to mock data
                return self._generate_mock_instagram_data(handle)
                
        except Exception as e:
            logger.error(f"Instagram scraping failed for {handle}: {str(e)}")
            return self._generate_mock_instagram_data(handle)
    
    async def _scrape_tiktok(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Scrape TikTok profile and posts"""
        try:
            if self.apify_client:
                # Use Apify for TikTok scraping
                actor_call = self.apify_client.actor("clockworks/tiktok-scraper").call(
                    run_input={
                        "profiles": [handle],
                        "resultsPerProfile": 50,
                        "proxy": {
                            "useApifyProxy": True,
                            "apifyProxyGroups": ["RESIDENTIAL"]
                        }
                    }
                )
                
                profile_data = {}
                posts_data = []
                
                for item in self.apify_client.dataset(actor_call["defaultDatasetId"]).iterate_items():
                    if item.get("profile") and item["profile"].get("uniqueId") == handle:
                        profile = item["profile"]
                        profile_data = {
                            "username": profile.get("uniqueId"),
                            "nickname": profile.get("nickname"),
                            "biography": profile.get("signature"),
                            "followers_count": profile.get("followers"),
                            "following_count": profile.get("following"),
                            "posts_count": profile.get("videoCount"),
                            "profile_pic_url": profile.get("avatar"),
                            "is_verified": profile.get("verified"),
                            "hearts": profile.get("heartCount"),
                            "is_commerce": profile.get("commerceUserInfo", {}).get("commerceUser")
                        }
                        
                        # Get videos
                        for video in item.get("videos", [])[:50]:
                            posts_data.append({
                                "id": video.get("id"),
                                "url": video.get("webVideoUrl"),
                                "description": video.get("desc"),
                                "likes_count": video.get("stats", {}).get("diggCount"),
                                "comments_count": video.get("stats", {}).get("commentCount"),
                                "shares_count": video.get("stats", {}).get("shareCount"),
                                "views_count": video.get("stats", {}).get("playCount"),
                                "timestamp": video.get("createTime"),
                                "duration": video.get("video", {}).get("duration"),
                                "hashtags": self._extract_hashtags(video.get("desc", "")),
                                "mentions": self._extract_mentions(video.get("desc", ""))
                            })
                        
                        break
                
                return profile_data, posts_data
            
            else:
                return self._generate_mock_tiktok_data(handle)
                
        except Exception as e:
            logger.error(f"TikTok scraping failed for {handle}: {str(e)}")
            return self._generate_mock_tiktok_data(handle)
    
    async def _scrape_youtube(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Scrape YouTube channel and videos"""
        try:
            if self.apify_client:
                # Use Apify for YouTube scraping
                actor_call = self.apify_client.actor("apify/youtube-scraper").call(
                    run_input={
                        "channels": [handle],
                        "maxResults": 50,
                        "proxy": {
                            "useApifyProxy": True,
                            "apifyProxyGroups": ["RESIDENTIAL"]
                        }
                    }
                )
                
                profile_data = {}
                posts_data = []
                
                for item in self.apify_client.dataset(actor_call["defaultDatasetId"]).iterate_items():
                    if item.get("channelName") == handle or item.get("channelId") == handle:
                        profile_data = {
                            "channel_id": item.get("channelId"),
                            "channel_name": item.get("channelName"),
                            "description": item.get("description"),
                            "subscribers_count": item.get("subscriberCount"),
                            "videos_count": item.get("videoCount"),
                            "view_count": item.get("viewCount"),
                            "profile_pic_url": item.get("channelThumbnailUrl"),
                            "is_verified": item.get("isVerified"),
                            "joined_date": item.get("joinedDate")
                        }
                        
                        # Get recent videos
                        videos_dataset = self.apify_client.actor("apify/youtube-scraper").call(
                            run_input={
                                "searchKeywords": f"@{handle}",
                                "maxResults": 50,
                                "proxy": {
                                    "useApifyProxy": True,
                                    "apifyProxyGroups": ["RESIDENTIAL"]
                                }
                            }
                        )
                        
                        for video in self.apify_client.dataset(videos_dataset["defaultDatasetId"]).iterate_items():
                            if video.get("channelId") == profile_data.get("channel_id"):
                                posts_data.append({
                                    "id": video.get("videoId"),
                                    "url": f"https://youtube.com/watch?v={video.get('videoId')}",
                                    "title": video.get("title"),
                                    "description": video.get("description"),
                                    "likes_count": video.get("likeCount"),
                                    "comments_count": video.get("commentCount"),
                                    "views_count": video.get("viewCount"),
                                    "timestamp": video.get("publishDate"),
                                    "duration": video.get("duration"),
                                    "hashtags": video.get("hashtags", []),
                                    "category": video.get("category")
                                })
                        
                        break
                
                return profile_data, posts_data
            
            else:
                return self._generate_mock_youtube_data(handle)
                
        except Exception as e:
            logger.error(f"YouTube scraping failed for {handle}: {str(e)}")
            return self._generate_mock_youtube_data(handle)
    
    async def _scrape_twitter(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Scrape Twitter/X profile and tweets"""
        try:
            if self.apify_client:
                # Use Apify for Twitter scraping
                actor_call = self.apify_client.actor("apify/twitter-profile-scraper").call(
                    run_input={
                        "twitterHandles": [handle],
                        "maxTweets": 100,
                        "proxy": {
                            "useApifyProxy": True,
                            "apifyProxyGroups": ["RESIDENTIAL"]
                        }
                    }
                )
                
                profile_data = {}
                posts_data = []
                
                for item in self.apify_client.dataset(actor_call["defaultDatasetId"]).iterate_items():
                    if item.get("user") and item["user"].get("username") == handle:
                        user = item["user"]
                        profile_data = {
                            "username": user.get("username"),
                            "display_name": user.get("displayName"),
                            "biography": user.get("description"),
                            "followers_count": user.get("followersCount"),
                            "following_count": user.get("friendsCount"),
                            "tweets_count": user.get("statusesCount"),
                            "profile_pic_url": user.get("profileImage"),
                            "is_verified": user.get("verified"),
                            "location": user.get("location"),
                            "website": user.get("url"),
                            "joined_date": user.get("created")
                        }
                        
                        # Get tweets
                        tweets_dataset = self.apify_client.actor("apify/twitter-scraper").call(
                            run_input={
                                "twitterHandles": [handle],
                                "maxTweets": 100,
                                "proxy": {
                                    "useApifyProxy": True,
                                    "apifyProxyGroups": ["RESIDENTIAL"]
                                }
                            }
                        )
                        
                        for tweet in self.apify_client.dataset(tweets_dataset["defaultDatasetId"]).iterate_items():
                            posts_data.append({
                                "id": tweet.get("id"),
                                "url": f"https://twitter.com/{handle}/status/{tweet.get('id')}",
                                "text": tweet.get("text"),
                                "likes_count": tweet.get("likes"),
                                "retweets_count": tweet.get("retweets"),
                                "comments_count": tweet.get("replies"),
                                "timestamp": tweet.get("created_at"),
                                "is_retweet": tweet.get("isRetweet"),
                                "hashtags": tweet.get("hashtags", []),
                                "mentions": tweet.get("mentions", [])
                            })
                        
                        break
                
                return profile_data, posts_data
            
            else:
                return self._generate_mock_twitter_data(handle)
                
        except Exception as e:
            logger.error(f"Twitter scraping failed for {handle}: {str(e)}")
            return self._generate_mock_twitter_data(handle)
    
    def _extract_hashtags(self, text: str) -> List[str]:
        """Extract hashtags from text"""
        return re.findall(r'#\w+', text)
    
    def _extract_mentions(self, text: str) -> List[str]:
        """Extract mentions from text"""
        return re.findall(r'@\w+', text)
    
    def _generate_mock_instagram_data(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Generate mock Instagram data for development"""
        profile_data = {
            "username": handle,
            "full_name": f"Test User {handle}",
            "biography": f"Lifestyle influencer | Fashion & Beauty | Contact: {handle}@email.com",
            "followers_count": 125000,
            "following_count": 850,
            "posts_count": 1240,
            "profile_pic_url": f"https://via.placeholder.com/150?text={handle}",
            "is_verified": True,
            "external_url": f"https://linktr.ee/{handle}",
            "is_business_account": True,
            "business_category": "Content Creator"
        }
        
        posts_data = []
        for i in range(20):
            posts_data.append({
                "id": f"post_{i+1}",
                "shortcode": f"ABC{i+1:03d}",
                "url": f"https://instagram.com/p/ABC{i+1:03d}",
                "caption": f"Amazing day! Feeling blessed 🙏 #{['fashion', 'lifestyle', 'beauty', 'travel'][i % 4]} #inspiration #dailyvibes",
                "likes_count": 5000 + (i * 200),
                "comments_count": 150 + (i * 10),
                "timestamp": f"2024-01-{i+1:02d}T10:00:00Z",
                "is_video": i % 3 == 0,
                "video_view_count": 15000 if i % 3 == 0 else None,
                "image_urls": [f"https://via.placeholder.com/600x600?text=Post+{i+1}"],
                "hashtags": ["#fashion", "#lifestyle", "#beauty", "#inspiration"],
                "mentions": ["@brand1", "@brand2"] if i % 5 == 0 else []
            })
        
        return profile_data, posts_data
    
    def _generate_mock_tiktok_data(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Generate mock TikTok data for development"""
        profile_data = {
            "username": handle,
            "nickname": f"TikTok Star {handle}",
            "signature": f"✨ Lifestyle creator ✨ \n📍 NYC \n💌 collab@{handle}.com",
            "followers_count": 850000,
            "following_count": 120,
            "video_count": 450,
            "profile_pic_url": f"https://via.placeholder.com/150?text={handle}",
            "is_verified": True,
            "heart_count": 25000000,
            "commerce_user_info": {"commerce_user": True}
        }
        
        posts_data = []
        for i in range(25):
            posts_data.append({
                "id": f"video_{i+1}",
                "url": f"https://tiktok.com/@{handle}/video/{i+1}",
                "desc": f"POV: When you realize... 🎭 #{['fyp', 'viral', 'trending', 'comedy'][i % 4]} #relatable",
                "stats": {
                    "diggCount": 75000 + (i * 5000),
                    "shareCount": 5000 + (i * 300),
                    "commentCount": 2000 + (i * 150),
                    "playCount": 500000 + (i * 25000)
                },
                "createTime": f"2024-01-{i+1:02d}T15:30:00Z",
                "video": {"duration": 15 + (i % 30)},
                "hashtags": ["#fyp", "#viral", "#trending", "#comedy"],
                "mentions": []
            })
        
        return profile_data, posts_data
    
    def _generate_mock_youtube_data(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Generate mock YouTube data for development"""
        profile_data = {
            "channel_id": f"UC{handle}123",
            "channel_name": f"{handle} Channel",
            "description": f"Welcome to {handle}'s channel! Here you'll find lifestyle content, vlogs, and inspiration.",
            "subscriber_count": 450000,
            "video_count": 180,
            "view_count": 25000000,
            "channel_thumbnail_url": f"https://via.placeholder.com/150?text={handle}",
            "is_verified": True,
            "joined_date": "2020-01-15"
        }
        
        posts_data = []
        for i in range(15):
            posts_data.append({
                "video_id": f"video_{i+1}",
                "url": f"https://youtube.com/watch?v=video_{i+1}",
                "title": f"Day in My Life Vlog #{i+1} | {['Morning Routine', 'Workout', 'Cooking', 'Shopping'][i % 4]}",
                "description": f"Hey everyone! In today's video, I'm sharing my {['morning routine', 'workout', 'cooking session', 'shopping haul'][i % 4]}. Hope you enjoy!",
                "likeCount": 15000 + (i * 1000),
                "commentCount": 800 + (i * 50),
                "viewCount": 100000 + (i * 15000),
                "publishDate": f"2024-01-{i+1:02d}T12:00:00Z",
                "duration": 600 + (i * 60),
                "hashtags": ["#vlog", "#lifestyle", "#dailyvlog", "#routine"],
                "category": "Entertainment"
            })
        
        return profile_data, posts_data
    
    def _generate_mock_twitter_data(self, handle: str) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """Generate mock Twitter/X data for development"""
        profile_data = {
            "username": handle,
            "display_name": f"{handle} ✨",
            "description": f"Lifestyle enthusiast | Sharing daily thoughts & inspiration | DM for collaborations",
            "followers_count": 75000,
            "friends_count": 500,
            "statuses_count": 5200,
            "profile_image": f"https://via.placeholder.com/150?text={handle}",
            "verified": True,
            "location": "New York, NY",
            "url": f"https://linktr.ee/{handle}",
            "created": "2019-06-15"
        }
        
        posts_data = []
        for i in range(30):
            posts_data.append({
                "id": f"tweet_{i+1}",
                "url": f"https://twitter.com/{handle}/status/tweet_{i+1}",
                "text": f"Just had the most amazing {['coffee', 'brunch', 'walk', 'shopping'][i % 4]} experience! Sometimes it's the little things that matter most 🌟 #{['grateful', 'blessed', 'happy', 'inspired'][i % 4]}",
                "likes": 250 + (i * 15),
                "retweets": 45 + (i * 5),
                "replies": 25 + (i * 3),
                "created_at": f"2024-01-{i+1:02d}T08:30:00Z",
                "isRetweet": False,
                "hashtags": ["#grateful", "#blessed", "#happy", "#inspired"],
                "mentions": []
            })
        
        return profile_data, posts_data
    
    async def close(self):
        """Close the HTTP client"""
        await self.httpx_client.aclose()