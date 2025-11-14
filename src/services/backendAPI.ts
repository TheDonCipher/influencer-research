import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001/api';

export interface AnalysisJobRequest {
  handle: string;
  platform: string;
  callback_url?: string;
}

export interface AnalysisJobResponse {
  job_id: string;
  status: string;
  message: string;
  data?: any;
}

export interface JobStatusResponse {
  job_id: string;
  status: string;
  progress: number;
  result?: any;
  error?: string;
  created_at: string;
  updated_at: string;
}

export interface JobResultResponse {
  job_id: string;
  status: string;
  handle: string;
  platform: string;
  analysis: {
    profile: {
      handle: string;
      platform: string;
      followers: number;
      following: number;
      posts: number;
      bio: string;
      profile_image: string;
      verification_status: boolean;
      category: string;
    };
    analysis: {
      overallScore: number;
      trueEngagement: {
        score: number;
        rate: number;
        insights: string[];
      };
      audienceSentiment: {
        score: number;
        positive: number;
        neutral: number;
        negative: number;
        psychographics: string[];
      };
      brandSafety: {
        score: number;
        grade: string;
        riskLevel: 'Low' | 'Medium' | 'High';
        contentAnalysis: {
          professionalism: string;
          controversyScore: number;
          brandAlignment: string;
          contentConsistency: string;
        };
      };
      nicheCredibility: {
        score: number;
        purityScore: number;
        authorityLevel: string;
        nicheExpertise: Record<string, number>;
        contentQuality: string;
      };
    };
    recommendations: {
      goNoGo: 'GO' | 'NO-GO' | 'PROCEED WITH CAUTION';
      executiveSummary: string;
      keyStrengths: string[];
      areasForImprovement: string[];
      partnershipRecommendations: string[];
    };
  };
  created_at: string;
  completed_at: string;
}

export interface SupportedPlatformsResponse {
  platforms: Array<{
    id: string;
    name: string;
    supported: boolean;
  }>;
}

export interface HealthResponse {
  status: string;
  timestamp: string;
  version: string;
  active_jobs?: number;
}

class BackendAPI {
  private baseURL = API_BASE_URL;

  async submitAnalysis(request: AnalysisJobRequest): Promise<AnalysisJobResponse> {
    try {
      const response = await axios.post(`${this.baseURL}/analyze`, request);
      return response.data;
    } catch (error) {
      console.error('Error submitting analysis job:', error);
      throw new Error('Failed to submit analysis job');
    }
  }

  async getJobStatus(jobId: string): Promise<JobStatusResponse> {
    try {
      const response = await axios.get(`${this.baseURL}/job/${jobId}/status`);
      return response.data;
    } catch (error) {
      console.error('Error getting job status:', error);
      throw new Error('Failed to get job status');
    }
  }

  async getJobResult(jobId: string): Promise<JobResultResponse> {
    try {
      const response = await axios.get(`${this.baseURL}/job/${jobId}/result`);
      return response.data;
    } catch (error) {
      console.error('Error getting job result:', error);
      throw new Error('Failed to get job result');
    }
  }

  async getSupportedPlatforms(): Promise<SupportedPlatformsResponse> {
    try {
      const response = await axios.get(`${this.baseURL}/platforms`);
      return response.data;
    } catch (error) {
      console.error('Error getting supported platforms:', error);
      throw new Error('Failed to get supported platforms');
    }
  }

  async getHealth(): Promise<HealthResponse> {
    try {
      const response = await axios.get(`${this.baseURL}/health`);
      return response.data;
    } catch (error) {
      console.error('Error getting health status:', error);
      throw new Error('Failed to get health status');
    }
  }

  async pollJobStatus(jobId: string, maxAttempts: number = 30, intervalMs: number = 1000): Promise<JobResultResponse> {
    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      try {
        const status = await this.getJobStatus(jobId);
        
        if (status.status === 'completed') {
          return await this.getJobResult(jobId);
        } else if (status.status === 'failed') {
          throw new Error(status.error || 'Analysis job failed');
        }
        
        // Wait before next poll
        await new Promise(resolve => setTimeout(resolve, intervalMs));
      } catch (error) {
        if (attempt === maxAttempts - 1) {
          throw error;
        }
        // Continue polling on non-final attempt
      }
    }
    
    throw new Error('Analysis job did not complete within the expected time');
  }
}

export const backendAPI = new BackendAPI();