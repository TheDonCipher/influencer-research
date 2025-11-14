import express from 'express';
import cors from 'cors';
import axios from 'axios';
import * as cheerio from 'cheerio';

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

// Instagram scraping endpoint
app.get('/api/instagram/:username', async (req, res) => {
  try {
    const { username } = req.params;
    
    // Note: Instagram has strict anti-scraping measures
    // This is a simplified approach for educational purposes
    const response = await axios.get(`https://www.instagram.com/${username}/`, {
      headers: {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
      }
    });
    
    const $ = cheerio.load(response.data);
    
    // Extract data from Instagram's embedded JSON
    const scriptTag = $('script[type="application/ld+json"]').html();
    let profileData = null;
    
    if (scriptTag) {
      try {
        const jsonData = JSON.parse(scriptTag);
        profileData = {
          username,
          fullName: jsonData.name || username,
          bio: jsonData.description || '',
          followers: 0,
          following: 0,
          posts: 0,
          profilePic: jsonData.image || '',
          verified: false
        };
      } catch (e) {
        console.log('Failed to parse Instagram JSON-LD');
      }
    }
    
    // Fallback to mock data for demonstration
    if (!profileData) {
      profileData = {
        username,
        fullName: `${username} Official`,
        bio: 'Content creator | Lifestyle enthusiast | DM for collaborations',
        followers: Math.floor(Math.random() * 90000) + 10000,
        following: Math.floor(Math.random() * 2000) + 500,
        posts: Math.floor(Math.random() * 500) + 100,
        profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${username}`,
        verified: Math.random() > 0.5
      };
    }
    
    res.json(profileData);
  } catch (error) {
    console.error('Instagram scraping error:', error);
    
    // Return mock data for development
    const mockData = {
      username,
      fullName: `${username} Official`,
      bio: 'Content creator | Lifestyle enthusiast | DM for collaborations',
      followers: Math.floor(Math.random() * 90000) + 10000,
      following: Math.floor(Math.random() * 2000) + 500,
      posts: Math.floor(Math.random() * 500) + 100,
      profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${username}`,
      verified: Math.random() > 0.5
    };
    
    res.json(mockData);
  }
});

// TikTok scraping endpoint
app.get('/api/tiktok/:username', async (req, res) => {
  try {
    const { username } = req.params;
    
    // TikTok also has anti-scraping measures
    // This is a simplified approach
    const mockData = {
      username,
      fullName: `${username} Official`,
      bio: 'TikTok creator | Entertainment | Follow for daily content',
      followers: Math.floor(Math.random() * 150000) + 50000,
      following: Math.floor(Math.random() * 1000) + 200,
      posts: Math.floor(Math.random() * 800) + 200,
      profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${username}`,
      verified: Math.random() > 0.3,
      likes: Math.floor(Math.random() * 2000000) + 500000
    };
    
    res.json(mockData);
  } catch (error) {
    console.error('TikTok scraping error:', error);
    res.status(500).json({ error: 'Failed to fetch TikTok data' });
  }
});

// YouTube scraping endpoint
app.get('/api/youtube/:channelId', async (req, res) => {
  try {
    const { channelId } = req.params;
    
    // Mock YouTube data
    const mockData = {
      channelId,
      channelName: `${channelId} Channel`,
      description: 'YouTube content creator | Tutorials | Reviews | Entertainment',
      subscribers: Math.floor(Math.random() * 500000) + 100000,
      videos: Math.floor(Math.random() * 1000) + 200,
      views: Math.floor(Math.random() * 10000000) + 1000000,
      profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${channelId}`,
      verified: Math.random() > 0.4,
      joinedDate: new Date(Date.now() - Math.random() * 10000000000).toISOString()
    };
    
    res.json(mockData);
  } catch (error) {
    console.error('YouTube scraping error:', error);
    res.status(500).json({ error: 'Failed to fetch YouTube data' });
  }
});

// Twitter/X scraping endpoint
app.get('/api/twitter/:username', async (req, res) => {
  try {
    const { username } = req.params;
    
    // Mock Twitter data
    const mockData = {
      username,
      displayName: `${username} Official`,
      bio: 'Twitter personality | Thoughts | Opinions | RT ≠ endorsement',
      followers: Math.floor(Math.random() * 200000) + 20000,
      following: Math.floor(Math.random() * 1500) + 300,
      tweets: Math.floor(Math.random() * 10000) + 2000,
      profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${username}`,
      verified: Math.random() > 0.5,
      location: 'Global',
      website: 'linktr.ee/example'
    };
    
    res.json(mockData);
  } catch (error) {
    console.error('Twitter scraping error:', error);
    res.status(500).json({ error: 'Failed to fetch Twitter data' });
  }
});

// Get recent posts for engagement analysis
app.get('/api/posts/:platform/:username', async (req, res) => {
  try {
    const { platform, username } = req.params;
    
    // Mock recent posts data
    const mockPosts = Array.from({ length: 20 }, (_, i) => ({
      id: `${platform}_${username}_${i}`,
      platform,
      author: username,
      content: `Sample post content ${i + 1} from @${username}`,
      likes: Math.floor(Math.random() * 10000) + 1000,
      comments: Math.floor(Math.random() * 1000) + 100,
      shares: Math.floor(Math.random() * 500) + 50,
      views: Math.floor(Math.random() * 50000) + 5000,
      timestamp: new Date(Date.now() - (i * 24 * 60 * 60 * 1000)).toISOString(),
      isSponsored: Math.random() > 0.8,
      hashtags: ['#lifestyle', '#content', '#influencer'],
      sentiment: ['positive', 'neutral', 'negative'][Math.floor(Math.random() * 3)]
    }));
    
    res.json(mockPosts);
  } catch (error) {
    console.error('Posts fetching error:', error);
    res.status(500).json({ error: 'Failed to fetch posts' });
  }
});

// Health check endpoint
app.get('/api/health', (req, res) => {
  res.json({ status: 'OK', timestamp: new Date().toISOString() });
});

// Error handling middleware
app.use((error: any, req: express.Request, res: express.Response, next: express.NextFunction) => {
  console.error('Server error:', error);
  res.status(500).json({ 
    error: 'Internal server error',
    message: error.message 
  });
});

app.listen(PORT, () => {
  console.log(`SponsorScope.ai API server running on port ${PORT}`);
  console.log(`Health check: http://localhost:${PORT}/api/health`);
});