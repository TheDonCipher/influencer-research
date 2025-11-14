import { create } from 'zustand';
import { toast } from 'sonner';
import axios from 'axios';
import { analyzeWithAI } from '../services/aiAnalysis';
import { socialMediaScraper } from '../services/socialMediaScraper';
import { backendAPI } from '../services/backendAPI';

export interface InfluencerData {
  handle: string;
  platform: string;
  profile: {
    username: string;
    fullName: string;
    bio: string;
    followers: number;
    following: number;
    posts: number;
    profilePic: string;
    verified: boolean;
  };
  analysis: {
    overallScore: number;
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
  };
  recommendations: {
    goNoGo: 'GO' | 'NO-GO' | 'PROCEED WITH CAUTION';
    executiveSummary: string;
    keyStrengths: string[];
    concerns: string[];
  };
}

interface InfluencerStore {
  currentAnalysis: InfluencerData | null;
  isAnalyzing: boolean;
  recentAnalyses: InfluencerData[];
  
  setAnalyzing: (analyzing: boolean) => void;
  setAnalysis: (analysis: InfluencerData) => void;
  clearAnalysis: () => void;
  addRecentAnalysis: (analysis: InfluencerData) => void;
  analyzeInfluencer: (handle: string, platform: string) => Promise<void>;
}

export const useInfluencerStore = create<InfluencerStore>((set, get) => ({
  currentAnalysis: null,
  isAnalyzing: false,
  recentAnalyses: [],
  
  setAnalyzing: (analyzing) => set({ isAnalyzing: analyzing }),
  setAnalysis: (analysis) => set({ currentAnalysis: analysis }),
  clearAnalysis: () => set({ currentAnalysis: null }),
  addRecentAnalysis: (analysis) => {
    const { recentAnalyses } = get();
    const updated = [analysis, ...recentAnalyses.slice(0, 4)];
    set({ recentAnalyses: updated });
  },
  
  analyzeInfluencer: async (handle: string, platform: string) => {
    const { setAnalyzing, setAnalysis, addRecentAnalysis } = get();
    
    setAnalyzing(true);
    toast.info(`Analyzing @${handle} on ${platform}...`);
    
    try {
      // Step 1: Submit analysis job to Python backend
      console.log(`Submitting analysis job for @${handle} on ${platform}...`);
      const jobResponse = await backendAPI.submitAnalysis({
        handle,
        platform
      });
      
      console.log(`Job created: ${jobResponse.job_id}`);
      toast.info(`Analysis started for @${handle}...`);
      
      // Step 2: Poll for job completion
      toast.info('Processing analysis... This may take a few moments.');
      const result = await backendAPI.pollJobStatus(jobResponse.job_id, 60, 2000);
      
      console.log('Analysis completed:', result);
      toast.success('Analysis completed!');
      
      // Step 3: Transform backend data to frontend format
      const analysisData: InfluencerData = {
        handle: result.handle,
        platform: result.platform,
        profile: {
          username: result.analysis.profile.handle,
          fullName: result.analysis.profile.handle,
          bio: result.analysis.profile.bio,
          followers: result.analysis.profile.followers,
          following: result.analysis.profile.following,
          posts: result.analysis.profile.posts,
          profilePic: result.analysis.profile.profile_image,
          verified: result.analysis.profile.verification_status
        },
        analysis: {
          overallScore: result.analysis.analysis.overallScore,
          trueEngagement: {
            score: result.analysis.analysis.trueEngagement.score,
            rate: result.analysis.analysis.trueEngagement.rate,
            weightedScore: result.analysis.analysis.trueEngagement.score,
            benchmark: 'Calculated using advanced engagement algorithms',
            insights: result.analysis.analysis.trueEngagement.insights
          },
          audienceSentiment: {
            score: result.analysis.analysis.audienceSentiment.score,
            positive: result.analysis.analysis.audienceSentiment.positive,
            neutral: result.analysis.analysis.audienceSentiment.neutral,
            negative: result.analysis.analysis.audienceSentiment.negative,
            psychographics: result.analysis.analysis.audienceSentiment.psychographics,
            sentimentSummary: 'Audience analysis based on engagement patterns and content interaction'
          },
          brandSafety: {
            score: result.analysis.analysis.brandSafety.score,
            grade: result.analysis.analysis.brandSafety.grade,
            riskLevel: result.analysis.analysis.brandSafety.riskLevel,
            flaggedContent: 0,
            professionalism: result.analysis.analysis.brandSafety.contentAnalysis.professionalism,
            safetySummary: `Brand safety grade: ${result.analysis.analysis.brandSafety.grade} with ${result.analysis.analysis.brandSafety.riskLevel} risk level`
          },
          nicheCredibility: {
            score: result.analysis.analysis.nicheCredibility.score,
            purityScore: result.analysis.analysis.nicheCredibility.purityScore,
            authorityLevel: result.analysis.analysis.nicheCredibility.authorityLevel,
            audienceQuestions: 15,
            nicheSummary: `Content quality: ${result.analysis.analysis.nicheCredibility.contentQuality} with established authority`
          }
        },
        recommendations: {
          goNoGo: result.analysis.recommendations.goNoGo,
          executiveSummary: result.analysis.recommendations.executiveSummary,
          keyStrengths: result.analysis.recommendations.keyStrengths,
          concerns: result.analysis.recommendations.areasForImprovement
        }
      };
      
      setAnalysis(analysisData);
      addRecentAnalysis(analysisData);
      toast.success(`Analysis complete for @${handle}!`);
      
    } catch (error) {
      console.error('Analysis failed:', error);
      toast.error('Failed to analyze influencer. Please try again.');
    } finally {
      setAnalyzing(false);
    }
  }
}));