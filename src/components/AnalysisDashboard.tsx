import React, { useState } from 'react';
import { ArrowLeft, Download, TrendingUp, Users, Shield, BarChart3, Star, AlertCircle, CheckCircle } from 'lucide-react';
import { useInfluencerStore } from '../store/influencerStore';
import EngagementChart from './EngagementChart';
import SentimentAnalysis from './SentimentAnalysis';
import BrandSafetyScore from './BrandSafetyScore';
import NicheAuthority from './NicheAuthority';
import { generatePDFReport } from '../utils/pdfGenerator';

const AnalysisDashboard: React.FC = () => {
  const { currentAnalysis, clearAnalysis } = useInfluencerStore();
  const [isGeneratingPDF, setIsGeneratingPDF] = useState(false);

  if (!currentAnalysis) return null;

  const handleDownloadPDF = async () => {
    setIsGeneratingPDF(true);
    try {
      await generatePDFReport(currentAnalysis);
    } catch (error) {
      console.error('Failed to generate PDF:', error);
    } finally {
      setIsGeneratingPDF(false);
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-500';
    if (score >= 70) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getScoreBgColor = (score: number) => {
    if (score >= 85) return 'from-green-500 to-emerald-600';
    if (score >= 70) return 'from-yellow-500 to-orange-600';
    return 'from-red-500 to-pink-600';
  };

  const getRecommendationColor = (recommendation: string) => {
    switch (recommendation) {
      case 'GO': return 'text-green-500 bg-green-500/10 border-green-500/20';
      case 'NO-GO': return 'text-red-500 bg-red-500/10 border-red-500/20';
      case 'PROCEED WITH CAUTION': return 'text-yellow-500 bg-yellow-500/10 border-yellow-500/20';
      default: return 'text-blue-500 bg-blue-500/10 border-blue-500/20';
    }
  };

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <button
          onClick={clearAnalysis}
          className="flex items-center space-x-2 text-blue-300 hover:text-white transition-colors"
        >
          <ArrowLeft className="h-5 w-5" />
          <span>Back to Search</span>
        </button>
        <button
          onClick={handleDownloadPDF}
          disabled={isGeneratingPDF}
          className="flex items-center space-x-2 bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white px-6 py-3 rounded-xl font-semibold transition-all duration-300 disabled:opacity-50"
        >
          <Download className="h-5 w-5" />
          <span>{isGeneratingPDF ? 'Generating...' : 'Download PDF Report'}</span>
        </button>
      </div>

      {/* Profile Overview */}
      <div className="bg-white/10 backdrop-blur-md rounded-xl p-8 border border-white/20">
        <div className="flex items-center space-x-6 mb-6">
          <img
            src={currentAnalysis.profile.profilePic}
            alt={currentAnalysis.profile.fullName}
            className="w-24 h-24 rounded-full border-4 border-white/20"
          />
          <div className="flex-1">
            <div className="flex items-center space-x-3 mb-2">
              <h1 className="text-3xl font-bold text-white">{currentAnalysis.profile.fullName}</h1>
              {currentAnalysis.profile.verified && (
                <CheckCircle className="h-6 w-6 text-blue-400" />
              )}
            </div>
            <p className="text-blue-300 mb-2">@{currentAnalysis.profile.username}</p>
            <p className="text-white/80">{currentAnalysis.profile.bio}</p>
          </div>
          <div className="text-right">
            <div className={`text-5xl font-bold ${getScoreColor(currentAnalysis.analysis.overallScore)}`}>
              {currentAnalysis.analysis.overallScore}/100
            </div>
            <p className="text-blue-300 text-sm">Overall Credibility Score</p>
          </div>
        </div>

        {/* Profile Stats */}
        <div className="grid grid-cols-3 gap-6">
          <div className="bg-white/5 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-white">
              {currentAnalysis.profile.followers.toLocaleString()}
            </div>
            <p className="text-blue-300 text-sm">Followers</p>
          </div>
          <div className="bg-white/5 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-white">
              {currentAnalysis.profile.following.toLocaleString()}
            </div>
            <p className="text-blue-300 text-sm">Following</p>
          </div>
          <div className="bg-white/5 rounded-lg p-4 text-center">
            <div className="text-2xl font-bold text-white">
              {currentAnalysis.profile.posts.toLocaleString()}
            </div>
            <p className="text-blue-300 text-sm">Posts</p>
          </div>
        </div>
      </div>

      {/* Executive Summary */}
      <div className={`rounded-xl p-6 border ${getRecommendationColor(currentAnalysis.recommendations.goNoGo)}`}>
        <div className="flex items-center space-x-3 mb-4">
          {currentAnalysis.recommendations.goNoGo === 'GO' ? (
            <CheckCircle className="h-6 w-6" />
          ) : (
            <AlertCircle className="h-6 w-6" />
          )}
          <h2 className="text-xl font-bold">Recommendation: {currentAnalysis.recommendations.goNoGo}</h2>
        </div>
        <p className="text-white/90 leading-relaxed">
          {currentAnalysis.recommendations.executiveSummary}
        </p>
      </div>

      {/* Four Pillars Analysis */}
      <div className="grid lg:grid-cols-2 gap-8">
        {/* True Engagement */}
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <div className="flex items-center space-x-3 mb-6">
            <div className={`bg-gradient-to-r ${getScoreBgColor(currentAnalysis.analysis.trueEngagement.score)} p-2 rounded-lg`}>
              <TrendingUp className="h-6 w-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-semibold text-white">True Engagement Rate</h3>
              <p className={`text-2xl font-bold ${getScoreColor(currentAnalysis.analysis.trueEngagement.score)}`}>
                {currentAnalysis.analysis.trueEngagement.score}/100
              </p>
            </div>
          </div>
          <EngagementChart data={currentAnalysis.analysis.trueEngagement} />
        </div>

        {/* Audience Sentiment */}
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <div className="flex items-center space-x-3 mb-6">
            <div className={`bg-gradient-to-r ${getScoreBgColor(currentAnalysis.analysis.audienceSentiment.score)} p-2 rounded-lg`}>
              <Users className="h-6 w-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-semibold text-white">Audience Sentiment</h3>
              <p className={`text-2xl font-bold ${getScoreColor(currentAnalysis.analysis.audienceSentiment.score)}`}>
                {currentAnalysis.analysis.audienceSentiment.score}/100
              </p>
            </div>
          </div>
          <SentimentAnalysis data={currentAnalysis.analysis.audienceSentiment} />
        </div>

        {/* Brand Safety */}
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <div className="flex items-center space-x-3 mb-6">
            <div className={`bg-gradient-to-r ${getScoreBgColor(currentAnalysis.analysis.brandSafety.score)} p-2 rounded-lg`}>
              <Shield className="h-6 w-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-semibold text-white">Brand Safety</h3>
              <p className={`text-2xl font-bold ${getScoreColor(currentAnalysis.analysis.brandSafety.score)}`}>
                {currentAnalysis.analysis.brandSafety.score}/100
              </p>
            </div>
          </div>
          <BrandSafetyScore data={currentAnalysis.analysis.brandSafety} />
        </div>

        {/* Niche Credibility */}
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <div className="flex items-center space-x-3 mb-6">
            <div className={`bg-gradient-to-r ${getScoreBgColor(currentAnalysis.analysis.nicheCredibility.score)} p-2 rounded-lg`}>
              <BarChart3 className="h-6 w-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-semibold text-white">Niche Authority</h3>
              <p className={`text-2xl font-bold ${getScoreColor(currentAnalysis.analysis.nicheCredibility.score)}`}>
                {currentAnalysis.analysis.nicheCredibility.score}/100
              </p>
            </div>
          </div>
          <NicheAuthority data={currentAnalysis.analysis.nicheCredibility} />
        </div>
      </div>

      {/* Key Insights */}
      <div className="grid lg:grid-cols-2 gap-8">
        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <Star className="h-5 w-5 text-green-500" />
            <span>Key Strengths</span>
          </h3>
          <ul className="space-y-2">
            {currentAnalysis.recommendations.keyStrengths.map((strength, index) => (
              <li key={index} className="flex items-start space-x-2 text-white/90">
                <CheckCircle className="h-5 w-5 text-green-500 mt-0.5 flex-shrink-0" />
                <span>{strength}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
          <h3 className="text-xl font-semibold text-white mb-4 flex items-center space-x-2">
            <AlertCircle className="h-5 w-5 text-yellow-500" />
            <span>Areas of Concern</span>
          </h3>
          <ul className="space-y-2">
            {currentAnalysis.recommendations.concerns.map((concern, index) => (
              <li key={index} className="flex items-start space-x-2 text-white/90">
                <AlertCircle className="h-5 w-5 text-yellow-500 mt-0.5 flex-shrink-0" />
                <span>{concern}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default AnalysisDashboard;