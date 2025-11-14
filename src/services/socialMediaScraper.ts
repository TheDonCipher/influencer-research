import axios from 'axios';

export interface SocialMediaPost {
  id: string;
  content: string;
  likes: number;
  comments: number;
  shares: number;
  views: number;
  timestamp: string;
  isSponsored: boolean;
  hashtags: string[];
  mentions: string[];
  mediaType: 'image' | 'video' | 'text';
  sentiment?: 'positive' | 'neutral' | 'negative';
}

export interface InfluencerProfile {
  username: string;
  fullName: string;
  bio: string;
  followers: number;
  following: number;
  posts: number;
  profilePic: string;
  verified: boolean;
  platform: string;
  externalUrl?: string;
  location?: string;
  joinedDate?: string;
}

export class SocialMediaScraper {
  private baseURL = 'http://localhost:3001/api';

  async scrapeProfile(platform: string, username: string): Promise<InfluencerProfile> {
    try {
      const response = await axios.get(`${this.baseURL}/${platform}/${username}`);
      return {
        ...response.data,
        platform
      };
    } catch (error) {
      console.error(`Error scraping ${platform} profile:`, error);
      // Return mock data for development
      return this.generateMockProfile(platform, username);
    }
  }

  async scrapeRecentPosts(platform: string, username: string, limit: number = 50): Promise<SocialMediaPost[]> {
    try {
      const response = await axios.get(`${this.baseURL}/posts/${platform}/${username}`);
      return response.data.slice(0, limit);
    } catch (error) {
      console.error(`Error scraping ${platform} posts:`, error);
      // Return mock posts for development
      return this.generateMockPosts(platform, username, limit);
    }
  }

  private generateMockProfile(platform: string, username: string): InfluencerProfile {
    const platformData = {
      instagram: {
        fullName: `${username} Official`,
        bio: '📸 Content creator | Lifestyle enthusiast | DM for collaborations',
        followers: Math.floor(Math.random() * 90000) + 10000,
        following: Math.floor(Math.random() * 2000) + 500,
        posts: Math.floor(Math.random() * 500) + 100,
        verified: Math.random() > 0.6
      },
      tiktok: {
        fullName: `${username} ✨`,
        bio: '🎵 TikTok creator | Entertainment | Follow for daily content',
        followers: Math.floor(Math.random() * 150000) + 50000,
        following: Math.floor(Math.random() * 1000) + 200,
        posts: Math.floor(Math.random() * 800) + 200,
        verified: Math.random() > 0.4
      },
      youtube: {
        fullName: `${username} Channel`,
        bio: '📺 YouTube content creator | Tutorials | Reviews | Entertainment',
        followers: Math.floor(Math.random() * 500000) + 100000,
        following: Math.floor(Math.random() * 500) + 100,
        posts: Math.floor(Math.random() * 1000) + 200,
        verified: Math.random() > 0.5
      },
      twitter: {
        fullName: `${username} Official`,
        bio: '🐦 Twitter personality | Thoughts | Opinions | RT ≠ endorsement',
        followers: Math.floor(Math.random() * 200000) + 20000,
        following: Math.floor(Math.random() * 1500) + 300,
        posts: Math.floor(Math.random() * 10000) + 2000,
        verified: Math.random() > 0.5
      }
    };

    const data = platformData[platform as keyof typeof platformData] || platformData.instagram;

    return {
      username,
      fullName: data.fullName,
      bio: data.bio,
      followers: data.followers,
      following: data.following,
      posts: data.posts,
      profilePic: `https://api.dicebear.com/7.x/avataaars/svg?seed=${username}`,
      verified: data.verified,
      platform,
      externalUrl: 'https://linktr.ee/example',
      location: 'Global',
      joinedDate: new Date(Date.now() - Math.random() * 10000000000).toISOString()
    };
  }

  private generateMockPosts(platform: string, username: string, limit: number): SocialMediaPost[] {
    const contentTemplates = {
      instagram: [
        'Just posted a new photo! Check it out 📸',
        'Amazing day with amazing people ✨',
        'New collaboration announcement! 🎉',
        'Behind the scenes of today\'s shoot 🎬',
        'Loving this new product! #ad #sponsored',
        'Morning routine essentials ☀️',
        'Travel diary: New destination unlocked 🗺️',
        'Fashion tips for the season 👗',
        'Q&A time! Ask me anything 💬',
        'Grateful for all the support 🙏'
      ],
      tiktok: [
        'New dance challenge! Can you do it? 💃',
        'Life hack you need to know 🛠️',
        'POV: When you realize... 😂',
        'Tutorial time! Learn with me 📚',
        'Trending audio - my version 🔥',
        'Day in my life vlog 🎥',
        'Transformation Tuesday! 💫',
        'Reacting to your comments 🎭',
        'Story time: Crazy experience 😱',
        'Trying viral products so you don\'t have to 🧪'
      ],
      youtube: [
        'New video is live! Link in bio 🎬',
        'Behind the scenes of today\'s filming 📽️',
        'Thank you for 100K subscribers! 🎊',
        'Collaboration announcement 📢',
        'My honest review of... 📝',
        'Tutorial: Step by step guide 🎨',
        'Q&A: Answering your questions 💭',
        'Monthly favorites roundup 📦',
        'How I edit my videos ✂️',
        'Equipment I use for filming 📷'
      ],
      twitter: [
        'Thoughts on today\'s trending topic... 🤔',
        'Hot take: Here\'s what I think 🔥',
        'Just experienced something wild 🌀',
        'RT if you agree with this',
        'Unpopular opinion but...',
        'Good morning Twitter! ☀️',
        'Late night thoughts 💭',
        'This needs to be said...',
        'Grateful for today 🙏',
        'Exciting news coming soon 👀'
      ]
    };

    const templates = contentTemplates[platform as keyof typeof contentTemplates] || contentTemplates.instagram;
    const hashtags = ['#lifestyle', '#content', '#influencer', '#daily', '#inspiration', '#motivation', '#life', '#love'];

    return Array.from({ length: limit }, (_, i) => {
      const template = templates[i % templates.length];
      const isSponsored = Math.random() > 0.8;
      const daysAgo = i * 2 + Math.floor(Math.random() * 3);
      
      return {
        id: `${platform}_${username}_${i}`,
        content: template + (isSponsored ? ' #ad #sponsored' : ' ' + hashtags.slice(0, Math.floor(Math.random() * 3) + 1).join(' ')),
        likes: Math.floor(Math.random() * 15000) + 1000,
        comments: Math.floor(Math.random() * 1500) + 100,
        shares: Math.floor(Math.random() * 800) + 50,
        views: Math.floor(Math.random() * 50000) + 5000,
        timestamp: new Date(Date.now() - (daysAgo * 24 * 60 * 60 * 1000)).toISOString(),
        isSponsored,
        hashtags: isSponsored ? ['#ad', '#sponsored'] : hashtags.slice(0, Math.floor(Math.random() * 3) + 1),
        mentions: [],
        mediaType: ['image', 'video', 'text'][Math.floor(Math.random() * 3)] as 'image' | 'video' | 'text',
        sentiment: ['positive', 'neutral', 'negative'][Math.floor(Math.random() * 3)] as 'positive' | 'neutral' | 'negative'
      };
    });
  }
}

export const socialMediaScraper = new SocialMediaScraper();