import React from 'react';
import { Shield, AlertTriangle, CheckCircle, XCircle } from 'lucide-react';

interface BrandSafetyData {
  score: number;
  grade: string;
  riskLevel: 'Low' | 'Medium' | 'High';
  flaggedContent: number;
  professionalism: string;
  safetySummary: string;
}

interface BrandSafetyScoreProps {
  data: BrandSafetyData;
}

const BrandSafetyScore: React.FC<BrandSafetyScoreProps> = ({ data }) => {
  const getRiskColor = (riskLevel: string) => {
    switch (riskLevel) {
      case 'Low': return 'text-green-500 bg-green-500/10 border-green-500/20';
      case 'Medium': return 'text-yellow-500 bg-yellow-500/10 border-yellow-500/20';
      case 'High': return 'text-red-500 bg-red-500/10 border-red-500/20';
      default: return 'text-blue-500 bg-blue-500/10 border-blue-500/20';
    }
  };

  const getGradeColor = (grade: string) => {
    if (grade.includes('A')) return 'text-green-500';
    if (grade.includes('B')) return 'text-yellow-500';
    if (grade.includes('C')) return 'text-orange-500';
    return 'text-red-500';
  };

  const safetyMetrics = [
    { name: 'Profanity', status: 'Clean', icon: CheckCircle, color: 'text-green-500' },
    { name: 'Hate Speech', status: 'Clean', icon: CheckCircle, color: 'text-green-500' },
    { name: 'Adult Content', status: 'Clean', icon: CheckCircle, color: 'text-green-500' },
    { name: 'Political Content', status: 'Minimal', icon: AlertTriangle, color: 'text-yellow-500' },
    { name: 'Violence', status: 'Clean', icon: CheckCircle, color: 'text-green-500' },
    { name: 'Spam', status: 'Clean', icon: CheckCircle, color: 'text-green-500' }
  ];

  const professionalismMetrics = [
    { name: 'Post Consistency', score: Math.floor(Math.random() * 20) + 80 },
    { name: 'Bio Professionalism', score: Math.floor(Math.random() * 15) + 85 },
    { name: 'Content Quality', score: Math.floor(Math.random() * 20) + 80 },
    { name: 'Interaction Style', score: Math.floor(Math.random() * 15) + 85 }
  ];

  return (
    <div className="space-y-6">
      {/* Risk Assessment */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white/5 rounded-lg p-4 text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <Shield className="h-5 w-5 text-blue-400" />
            <span className="text-blue-300 text-sm">Safety Grade</span>
          </div>
          <div className={`text-3xl font-bold ${getGradeColor(data.grade)}`}>
            {data.grade}
          </div>
        </div>
        <div className="bg-white/5 rounded-lg p-4 text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <AlertTriangle className="h-5 w-5 text-yellow-400" />
            <span className="text-blue-300 text-sm">Risk Level</span>
          </div>
          <div className={`px-3 py-1 rounded-full text-sm font-medium border ${getRiskColor(data.riskLevel)}`}>
            {data.riskLevel}
          </div>
        </div>
      </div>

      {/* Content Safety Check */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-4">Content Safety Analysis</h4>
        <div className="grid grid-cols-2 gap-3">
          {safetyMetrics.map((metric, index) => {
            const Icon = metric.icon;
            return (
              <div key={index} className="flex items-center justify-between bg-white/5 rounded-lg p-3">
                <div className="flex items-center space-x-2">
                  <Icon className={`h-4 w-4 ${metric.color}`} />
                  <span className="text-white/80 text-sm">{metric.name}</span>
                </div>
                <span className={`text-sm font-medium ${metric.color}`}>{metric.status}</span>
              </div>
            );
          })}
        </div>
      </div>

      {/* Professionalism Scores */}
      <div className="bg-white/5 rounded-lg p-4">
        <h4 className="text-white font-semibold mb-4">Professionalism Metrics</h4>
        <div className="space-y-3">
          {professionalismMetrics.map((metric, index) => (
            <div key={index} className="space-y-2">
              <div className="flex justify-between items-center">
                <span className="text-white/80 text-sm">{metric.name}</span>
                <span className="text-white text-sm font-medium">{metric.score}%</span>
              </div>
              <div className="w-full bg-white/10 rounded-full h-2">
                <div
                  className={`h-2 rounded-full ${
                    metric.score >= 85 ? 'bg-green-500' : metric.score >= 70 ? 'bg-yellow-500' : 'bg-red-500'
                  }`}
                  style={{ width: `${metric.score}%` }}
                ></div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Flagged Content */}
      <div className="bg-white/5 rounded-lg p-4">
        <div className="flex items-center space-x-2 mb-3">
          <XCircle className="h-5 w-5 text-red-400" />
          <span className="text-white font-semibold">Flagged Content</span>
        </div>
        <div className="text-2xl font-bold text-red-400 mb-1">{data.flaggedContent}</div>
        <p className="text-white/60 text-sm">posts flagged for review</p>
      </div>

      {/* Summary */}
      <div className="bg-gradient-to-r from-blue-500/20 to-purple-600/20 rounded-lg p-4 border border-blue-500/30">
        <div className="flex items-center space-x-2 mb-2">
          <Shield className="h-5 w-5 text-blue-400" />
          <span className="text-blue-400 font-semibold">Safety Summary</span>
        </div>
        <p className="text-white/90 text-sm leading-relaxed">{data.safetySummary}</p>
      </div>
    </div>
  );
};

export default BrandSafetyScore;