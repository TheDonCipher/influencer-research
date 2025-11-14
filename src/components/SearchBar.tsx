import React, { useState } from 'react';
import { Search, Instagram, Youtube, Twitter, Music } from 'lucide-react';
import { toast } from 'sonner';
import { useInfluencerStore } from '../store/influencerStore';

const SearchBar: React.FC = () => {
  const [handle, setHandle] = useState('');
  const [platform, setPlatform] = useState('instagram');
  const { analyzeInfluencer, isAnalyzing } = useInfluencerStore();

  const platforms = [
    { id: 'instagram', name: 'Instagram', icon: Instagram, color: 'from-pink-500 to-purple-600' },
    { id: 'tiktok', name: 'TikTok', icon: Music, color: 'from-red-500 to-pink-600' },
    { id: 'youtube', name: 'YouTube', icon: Youtube, color: 'from-blue-600 to-blue-800' },
    { id: 'twitter', name: 'Twitter', icon: Twitter, color: 'from-sky-400 to-blue-600' }
  ];

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!handle.trim()) {
      toast.error('Please enter an influencer handle');
      return;
    }

    // Clean the handle (remove @ if present)
    const cleanHandle = handle.replace('@', '');
    
    await analyzeInfluencer(cleanHandle, platform);
  };

  return (
    <div className="max-w-2xl mx-auto">
      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Platform Selection */}
        <div className="flex justify-center space-x-4 mb-6">
          {platforms.map((platformOption) => {
            const Icon = platformOption.icon;
            return (
              <button
                key={platformOption.id}
                type="button"
                onClick={() => setPlatform(platformOption.id)}
                className={`flex flex-col items-center p-4 rounded-xl transition-all duration-300 ${
                  platform === platformOption.id
                    ? `bg-gradient-to-r ${platformOption.color} text-white shadow-lg transform scale-105`
                    : 'bg-white/10 text-blue-200 hover:bg-white/20'
                }`}
              >
                <Icon className="h-6 w-6 mb-2" />
                <span className="text-sm font-medium">{platformOption.name}</span>
              </button>
            );
          })}
        </div>

        {/* Search Input */}
        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
            <Search className="h-5 w-5 text-blue-300" />
          </div>
          <input
            type="text"
            value={handle}
            onChange={(e) => setHandle(e.target.value)}
            placeholder="Enter influencer handle (e.g., @username or username)"
            className="block w-full pl-12 pr-4 py-4 bg-white/10 backdrop-blur-md border border-white/20 rounded-xl text-white placeholder-blue-300 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-lg"
            disabled={isAnalyzing}
          />
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isAnalyzing || !handle.trim()}
          className={`w-full py-4 px-6 rounded-xl font-semibold text-lg transition-all duration-300 ${
            isAnalyzing || !handle.trim()
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
              : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl transform hover:scale-105'
          }`}
        >
          {isAnalyzing ? (
            <div className="flex items-center justify-center space-x-2">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
              <span>Analyzing influencer...</span>
            </div>
          ) : (
            'Generate Credibility Report'
          )}
        </button>
      </form>

      {/* Disclaimer */}
      <p className="text-blue-300 text-sm text-center mt-6">
        This tool analyzes publicly available data for personal research purposes only.
      </p>
    </div>
  );
};

export default SearchBar;