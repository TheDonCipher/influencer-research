import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip } from 'recharts';
import { Users, Heart, MessageCircle, Share } from 'lucide-react';

interface SentimentData {
  score: number;
  positive: number;
  neutral: number;
  negative: number;
  psychographics: string[];
  sentimentSummary: string;
}

interface SentimentAnalysisProps {
  data: SentimentData;
}

const SentimentAnalysis: React.FC<SentimentAnalysisProps> = ({ data }) => {
  const pieData = [
    { name: 'Positive', value: data.positive, color: '#10B981' },
    { name: 'Neutral', value: data.neutral, color: '#6B7280' },
    { name: 'Negative', value: data.negative, color: '#EF4444' }
  ];

  const emotionData = [
    { emotion: 'Joy', value: Math.floor(Math.random() * 30) + 40 },
    { emotion: 'Anticipation', value: Math.floor(Math.random() * 25) + 25 },
    { emotion: 'Trust', value: Math.floor(Math.random() * 30) + 35 },
    { emotion: 'Surprise', value: Math.floor(Math.random() * 20) + 15 },
    { emotion: 'Sadness', value: Math.floor(Math.random() * 15) + 5 },
    { emotion: 'Anger', value: Math.floor(Math.random() * 10) + 2 }
  ];

  return (
    <div className="space-y-6">
      {/* Sentiment Distribution */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white/5 rounded-lg p-4">
          <h4 className="text-white font-semibold mb-3">Sentiment Distribution</h4>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={80}
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => [`${value}%`, 'Percentage']} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center space-x-4 mt-2">
            {pieData.map((item) => (
              <div key={item.name} className="flex items-center space-x-1">
                <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }}></div>
                <span className="text-white/80 text-xs">{item.name}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white/5 rounded-lg p-4">
          <h4 className="text-white font-semibold mb-3">Emotion Analysis</h4>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={emotionData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                <XAxis 
                  dataKey="emotion" 
                  tick={{ fill: 'rgba(255,255,255,0.8)', fontSize: 10 }}
                  angle={-45}
                  textAnchor="end"
                  height={60}
                />
                <YAxis tick={{ fill: 'rgba(255,255,255,0.8)', fontSize: 10 }} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: 'rgba(0,0,0,0.8)', 
                    border: '1px solid rgba(255,255,255,0.2)',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="value" fill="#3B82F6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Psychographics */}
      <div className="bg-gradient-to-r from-purple-500/20 to-pink-600/20 rounded-lg p-4 border border-purple-500/30">
        <div className="flex items-center space-x-2 mb-3">
          <Users className="h-5 w-5 text-purple-400" />
          <span className="text-purple-400 font-semibold">Audience Psychographics</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {data.psychographics.map((topic, index) => (
            <span
              key={index}
              className="bg-purple-500/20 text-purple-300 px-3 py-1 rounded-full text-sm border border-purple-500/30"
            >
              {topic}
            </span>
          ))}
        </div>
      </div>

      {/* Sentiment Summary */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-2">Analysis Summary</h4>
        <p className="text-white/80 text-sm leading-relaxed">{data.sentimentSummary}</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-green-500/10 rounded-lg p-3 border border-green-500/20 text-center">
          <div className="text-2xl font-bold text-green-400">{data.positive}%</div>
          <div className="text-green-300 text-xs">Positive</div>
        </div>
        <div className="bg-gray-500/10 rounded-lg p-3 border border-gray-500/20 text-center">
          <div className="text-2xl font-bold text-gray-400">{data.neutral}%</div>
          <div className="text-gray-300 text-xs">Neutral</div>
        </div>
        <div className="bg-red-500/10 rounded-lg p-3 border border-red-500/20 text-center">
          <div className="text-2xl font-bold text-red-400">{data.negative}%</div>
          <div className="text-red-300 text-xs">Negative</div>
        </div>
      </div>
    </div>
  );
};

export default SentimentAnalysis;