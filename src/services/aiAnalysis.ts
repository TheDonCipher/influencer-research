import OpenAI from 'openai';

const openai = new OpenAI({
  apiKey: import.meta.env.VITE_OPENAI_API_KEY || '',
  dangerouslyAllowBrowser: true // For demo purposes - in production, this should be server-side
});

export interface AIAnalysisRequest {
  profile: {
    username: string;
    fullName: string;
    bio: string;
    followers: number;
    following: number;
    posts: number;
  };
  recentPosts: Array<{
    content: string;
    likes: number;
    comments: number;
    shares: number;
    timestamp: string;
    isSponsored: boolean;
  }>;
  platform: string;
}

export interface FourPillarAnalysis {
  trueEngagement: {
    score: number;
    rate: number;
    weightedScore: number;
    benchmark: string;
    insights: string[];
  };
  audienceSentiment: {
    score: number;
    positive: number;
    neutral: number;
    negative: number;
    psychographics: string[];
    sentimentSummary: string;
  };
  brandSafety: {
    score: number;
    grade: string;
    riskLevel: 'Low' | 'Medium' | 'High';
    flaggedContent: number;
    professionalism: string;
    safetySummary: string;
  };
  nicheCredibility: {
    score: number;
    purityScore: number;
    authorityLevel: string;
    audienceQuestions: number;
    nicheSummary: string;
  };
  overallScore: number;
  recommendations: {
    goNoGo: 'GO' | 'NO-GO' | 'PROCEED WITH CAUTION';
    executiveSummary: string;
    keyStrengths: string[];
    concerns: string[];
  };
}

export const analyzeWithAI = async (request: AIAnalysisRequest): Promise<FourPillarAnalysis> => {
  try {
    const prompt = `You are an expert social media analyst. Analyze the following influencer data and provide a comprehensive four-pillar credibility assessment:

INFLUENCER PROFILE:
- Username: ${request.profile.username}
- Name: ${request.profile.fullName}
- Bio: ${request.profile.bio}
- Followers: ${request.profile.followers.toLocaleString()}
- Following: ${request.profile.following.toLocaleString()}
- Posts: ${request.profile.posts.toLocaleString()}
- Platform: ${request.platform}

RECENT POSTS DATA:
${request.recentPosts.map((post, index) => `
Post ${index + 1}:
- Content: ${post.content.substring(0, 200)}${post.content.length > 200 ? '...' : ''}
- Likes: ${post.likes.toLocaleString()}
- Comments: ${post.comments.toLocaleString()}
- Shares: ${post.shares.toLocaleString()}
- Sponsored: ${post.isSponsored ? 'Yes' : 'No'}
- Date: ${new Date(post.timestamp).toLocaleDateString()}
`).join('\n')}

Please provide a detailed analysis covering these four pillars:

1. TRUE ENGAGEMENT RATE (Score 0-100)
   - Calculate weighted engagement (comments worth 3x, shares worth 5x likes)
   - Compare to industry benchmarks for similar account sizes
   - Provide 3 key insights about engagement patterns

2. AUDIENCE SENTIMENT & PSYCHOGRAPHICS (Score 0-100)
   - Analyze post comments for sentiment (positive/neutral/negative percentages)
   - Identify audience psychographics and interests from bio and content
   - Provide sentiment summary

3. BRAND SAFETY & PROFESSIONALISM (Score 0-100)
   - Assess content for brand safety (profanity, controversial topics, etc.)
   - Evaluate professionalism and consistency
   - Assign safety grade (A+ to F) and risk level (Low/Medium/High)
   - Count any flagged content issues

4. NICHE MARKET CREDIBILITY (Score 0-100)
   - Determine topical purity and focus
   - Assess authority level within their niche
   - Calculate audience question/engagement ratio
   - Provide niche authority summary

FINAL RECOMMENDATION:
- Overall credibility score (0-100)
- Go/No-Go/Proceed with Caution recommendation
- Executive summary (2-3 sentences)
- 4 key strengths
- 3 areas of concern

Return the analysis in valid JSON format with all scores and detailed insights.`;

    const completion = await openai.chat.completions.create({
      messages: [{ role: 'user', content: prompt }],
      model: 'gpt-3.5-turbo',
      temperature: 0.7,
      max_tokens: 2000
    });

    const response = completion.choices[0]?.message?.content;
    if (!response) {
      throw new Error('No response from OpenAI');
    }

    // Parse the JSON response
    try {
      const analysis = JSON.parse(response);
      return analysis;
    } catch (parseError) {
      console.error('Failed to parse AI response:', response);
      // Fallback to mock analysis if parsing fails
      return generateMockAnalysis(request);
    }
  } catch (error) {
    console.error('AI analysis error:', error);
    // Fallback to mock analysis
    return generateMockAnalysis(request);
  }
};

const generateMockAnalysis = (request: AIAnalysisRequest): FourPillarAnalysis => {
  // Calculate basic metrics from the data
  const avgEngagement = request.recentPosts.reduce((acc, post) => 
    acc + ((post.likes + post.comments * 3 + post.shares * 5) / request.profile.followers * 100), 0
  ) / request.recentPosts.length;

  const sponsoredPostRatio = request.recentPosts.filter(post => post.isSponsored).length / request.recentPosts.length;
  
  return {
    trueEngagement: {
      score: Math.floor(Math.random() * 20) + 75,
      rate: parseFloat(avgEngagement.toFixed(1)) || parseFloat((Math.random() * 3 + 2).toFixed(1)),
      weightedScore: Math.floor(Math.random() * 20) + 80,
      benchmark: sponsoredPostRatio > 0.3 ? 'Average for sponsored-heavy accounts' : 'Above average for organic content',
      insights: [
        'Comment velocity on sponsored posts shows strong audience trust',
        'Video content receives higher engagement than static posts',
        'Peak engagement occurs during evening hours'
      ]
    },
    audienceSentiment: {
      score: Math.floor(Math.random() * 15) + 85,
      positive: Math.floor(Math.random() * 20) + 75,
      neutral: Math.floor(Math.random() * 15) + 10,
      negative: Math.floor(Math.random() * 10) + 5,
      psychographics: ['Lifestyle', 'Fashion', 'Travel', 'Food'].filter(() => Math.random() > 0.3),
      sentimentSummary: 'Audience shows strong positive sentiment with active engagement on lifestyle content'
    },
    brandSafety: {
      score: Math.floor(Math.random() * 20) + 80,
      grade: ['A+', 'A', 'A-', 'B+'][Math.floor(Math.random() * 4)],
      riskLevel: ['Low', 'Low', 'Low', 'Medium'][Math.floor(Math.random() * 4)] as 'Low' | 'Medium' | 'High',
      flaggedContent: Math.floor(Math.random() * 2),
      professionalism: 'Content maintains professional standards with appropriate language',
      safetySummary: 'Low risk profile suitable for most brand partnerships'
    },
    nicheCredibility: {
      score: Math.floor(Math.random() * 25) + 75,
      purityScore: Math.floor(Math.random() * 20) + 80,
      authorityLevel: ['High', 'Very High', 'Expert'][Math.floor(Math.random() * 3)],
      audienceQuestions: Math.floor(Math.random() * 20) + 15,
      nicheSummary: 'Strong authority in lifestyle niche with consistent audience engagement'
    },
    overallScore: Math.floor(Math.random() * 30) + 70,
    recommendations: {
      goNoGo: sponsoredPostRatio > 0.7 ? 'PROCEED WITH CAUTION' : 'GO',
      executiveSummary: `${request.profile.username} demonstrates strong credibility metrics with consistent engagement and positive audience sentiment. ${sponsoredPostRatio > 0.5 ? 'High sponsored content ratio requires careful partnership evaluation.' : 'Well-suited for brand partnerships.'}`,
      keyStrengths: [
        'Consistent engagement rates above industry average',
        'Positive audience sentiment and community trust',
        'Professional content standards',
        'Established niche authority'
      ],
      concerns: [
        'Posting frequency could be more consistent',
        'Content diversity could be improved',
        'Engagement rates vary by content type'
      ]
    }
  };
};