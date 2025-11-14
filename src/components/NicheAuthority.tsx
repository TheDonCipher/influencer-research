import React from 'react';
import { BarChart3, Target, Award, Users } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

interface NicheCredibilityData {
  score: number;
  purityScore: number;
  authorityLevel: string;
  audienceQuestions: number;
  nicheSummary: string;
}

interface NicheAuthorityProps {
  data: NicheCredibilityData;
}

const NicheAuthority: React.FC<NicheAuthorityProps> = ({ data }) => {
  const getAuthorityColor = (authorityLevel: string) => {
    switch (authorityLevel) {
      case 'Expert': return 'text-purple-500';
      case 'Very High': return 'text-blue-500';
      case 'High': return 'text-green-500';
      default: return 'text-yellow-500';
    }
  };

  const getAuthorityBgColor = (authorityLevel: string) => {
    switch (authorityLevel) {
      case 'Expert': return 'from-purple-500 to-pink-600';
      case 'Very High': return 'from-blue-500 to-cyan-600';
      case 'High': return 'from-green-500 to-emerald-600';
      default: return 'from-yellow-500 to-orange-600';
    }
  };

  // Mock data for content analysis
  const contentAnalysis = [
    { category: 'Fashion', percentage: 45 },
    { category: 'Lifestyle', percentage: 30 },
    { category: 'Beauty', percentage: 15 },
    { category: 'Travel', percentage: 10 }
  ];

  const topicAuthority = [
    { topic: 'Fashion Trends', score: 92 },
    { topic: 'Product Reviews', score: 88 },
    { topic: 'Style Tips', score: 85 },
    { topic: 'Brand Collabs', score: 79 }
  ];

  return (
    <div className="space-y-6">
      {/* Authority Metrics */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white/5 rounded-lg p-4 text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <Target className="h-5 w-5 text-purple-400" />
            <span className="text-blue-300 text-sm">Niche Purity</span>
          </div>
          <div className="text-2xl font-bold text-white">{data.purityScore}%</div>
          <div className="text-xs text-blue-300 mt-1">content relevance</div>
        </div>
        <div className="bg-white/5 rounded-lg p-4 text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <Users className="h-5 w-5 text-blue-400" />
            <span className="text-blue-300 text-sm">Audience Questions</span>
          </div>
          <div className="text-2xl font-bold text-white">{data.audienceQuestions}%</div>
          <div className="text-xs text-blue-300 mt-1">seeking advice</div>
        </div>
      </div>

      {/* Authority Level */}
      <div className={`bg-gradient-to-r ${getAuthorityBgColor(data.authorityLevel)} rounded-lg p-4 border border-white/20`}>
        <div className="flex items-center space-x-2 mb-2">
          <Award className="h-5 w-5 text-white" />
          <span className="text-white font-semibold">Authority Level</span>
        </div>
        <div className={`text-2xl font-bold ${getAuthorityColor(data.authorityLevel)}`}>
          {data.authorityLevel}
        </div>
      </div>

      {/* Content Analysis */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-4">Content Category Analysis</h4>
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={contentAnalysis} layout="horizontal">
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
              <XAxis type="number" tick={{ fill: 'rgba(255,255,255,0.8)', fontSize: 10 }} />
              <YAxis 
                type="category" 
                dataKey="category" 
                tick={{ fill: 'rgba(255,255,255,0.8)', fontSize: 10 }}
                width={80}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: 'rgba(0,0,0,0.8)', 
                  border: '1px solid rgba(255,255,255,0.2)',
                  borderRadius: '8px'
                }}
                formatter={(value) => [`${value}%`, 'Content %']}
              />
              <Bar dataKey="percentage" fill="#8B5CF6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Topic Authority */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-4">Topic Authority Scores</h4>
        <div className="space-y-3">
          {topicAuthority.map((topic, index) => (
            <div key={index} className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-white/80 text-sm">{topic.topic}</span>
                <span className="text-white text-sm font-medium">{topic.score}%</span>
              </div>
              <div className="w-full bg-white/10 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    topic.score >= 90 ? 'bg-purple-500' : 
                    topic.score >= 80 ? 'bg-blue-500' : 
                    topic.score >= 70 ? 'bg-green-500' : 'bg-yellow-500'
                  }`}
                  style={{ width: `${topic.score}%` }}
                ></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Audience Trust Indicators */}
      <div className="bg-gradient-to-r from-blue-500/20 to-purple-600/20 rounded-lg p-4 border border-blue-500/30">
        <div className="flex items-center space-x-2 mb-3">
          <BarChart3 className="h-5 w-5 text-blue-400" />
          <span className="text-blue-400 font-semibold">Trust Indicators</span>
        </div>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="bg-white/5 rounded-lg p-3">
            <div className="text-white font-medium">Content Consistency</div>
            <div className="text-green-400 text-xs">High topical focus</div>
          </div>
          <div className="bg-white/5 rounded-lg p-3">
            <div className="text-white font-medium">Expert Recognition</div>
            <div className="text-green-400 text-xs">Frequent advice requests</div>
          </div>
          <div className="bg-white/5 rounded-lg p-3">
            <div className="text-white font-medium">Community Trust</div>
            <div className="text-green-400 text-xs">Strong follower loyalty</div>
          </div>
          <div className="bg-white/5 rounded-lg p-3">
            <div className="text-white font-medium">Niche Authority</div>
            <div className="text-green-400 text-xs">Established expertise</div>
          </div>
        </div>
      </div>

      {/* Summary */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-2">Authority Summary</h4>
        <p className="text-white/80 text-sm leading-relaxed">{data.nicheSummary}</p>
      </div>
    </div>
  );
};

export default NicheAuthority;