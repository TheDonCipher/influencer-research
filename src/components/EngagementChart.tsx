import React from 'react';
import { TrendingUp, Heart, MessageCircle, Share, Eye } from 'lucide-react';

interface EngagementData {
  score: number;
  rate: number;
  weightedScore: number;
  benchmark: string;
  insights: string[];
}

interface EngagementChartProps {
  data: EngagementData;
}

const EngagementChart: React.FC<EngagementChartProps> = ({ data }) => {
  return (
    <div className="space-y-6">
      {/* Engagement Metrics */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white/5 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <Heart className="h-4 w-4 text-red-400" />
            <span className="text-blue-300 text-sm">Engagement Rate</span>
          </div>
          <div className="text-2xl font-bold text-white">{data.rate}%</div>
        </div>
        <div className="bg-white/5 rounded-lg p-4">
          <div className="flex items-center space-x-2 mb-2">
            <TrendingUp className="h-4 w-4 text-green-400" />
            <span className="text-blue-300 text-sm">Weighted Score</span>
          </div>
          <div className="text-2xl font-bold text-white">{data.weightedScore}</div>
        </div>
      </div>

      {/* Benchmark Comparison */}
      <div className="bg-gradient-to-r from-green-500/20 to-emerald-600/20 rounded-lg p-4 border border-green-500/30">
        <div className="flex items-center space-x-2 mb-2">
          <TrendingUp className="h-5 w-5 text-green-400" />
          <span className="text-green-400 font-semibold">Benchmark Analysis</span>
        </div>
        <p className="text-white/90 text-sm">{data.benchmark}</p>
      </div>

      {/* Insights */}
      <div>
        <h4 className="text-white font-semibold mb-3">Key Insights</h4>
        <div className="space-y-2">
          {data.insights.map((insight, index) => (
            <div key={index} className="flex items-start space-x-2">
              <div className="w-2 h-2 bg-blue-400 rounded-full mt-2 flex-shrink-0"></div>
              <p className="text-white/80 text-sm">{insight}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Engagement Breakdown */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-3">Engagement Breakdown</h4>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Heart className="h-4 w-4 text-red-400" />
              <span className="text-blue-300 text-sm">Likes</span>
            </div>
            <span className="text-white text-sm font-medium">3x weight</span>
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <MessageCircle className="h-4 w-4 text-green-400" />
              <span className="text-blue-300 text-sm">Comments</span>
            </div>
            <span className="text-white text-sm font-medium">5x weight</span>
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Share className="h-4 w-4 text-purple-400" />
              <span className="text-blue-300 text-sm">Shares</span>
            </div>
            <span className="text-white text-sm font-medium">7x weight</span>
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <Eye className="h-4 w-4 text-cyan-400" />
              <span className="text-blue-300 text-sm">Views</span>
            </div>
            <span className="text-white text-sm font-medium">1x weight</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EngagementChart;