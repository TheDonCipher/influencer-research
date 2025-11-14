import React, { useState } from 'react';
import { Search, TrendingUp, Shield, BarChart3, Users, Brain, Star } from 'lucide-react';
import { Toaster } from 'sonner';
import { useInfluencerStore } from './store/influencerStore';
import SearchBar from './components/SearchBar';
import AnalysisDashboard from './components/AnalysisDashboard';
import './App.css';

function App() {
  const { currentAnalysis, isAnalyzing } = useInfluencerStore();

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-blue-900 to-indigo-900">
      <Toaster position="top-right" />
      
      {/* Header */}
      <header className="bg-white/10 backdrop-blur-md border-b border-white/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="bg-gradient-to-r from-blue-500 to-purple-600 p-2 rounded-lg">
                <Brain className="h-8 w-8 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">SponsorScope.ai</h1>
                <p className="text-blue-200 text-sm">AI Due Diligence Officer</p>
              </div>
            </div>
            <div className="flex items-center space-x-2">
              <Star className="h-5 w-5 text-yellow-400" />
              <span className="text-white text-sm">Personal Research Tool</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {!currentAnalysis ? (
          /* Landing Page */
          <div className="text-center">
            <div className="mb-12">
              <h2 className="text-5xl font-bold text-white mb-6">
                AI-Powered Influencer
                <span className="bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
                  {' '}Credibility Analysis
                </span>
              </h2>
              <p className="text-xl text-blue-200 mb-8 max-w-3xl mx-auto">
                Enter any social media handle and get a comprehensive credibility report 
                based on our four-pillar analysis system. Make data-driven decisions for 
                your influencer partnerships.
              </p>
            </div>

            {/* Search Bar */}
            <div className="mb-16">
              <SearchBar />
            </div>

            {/* Features Grid */}
            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 mb-16">
              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="bg-gradient-to-r from-green-500 to-emerald-600 w-12 h-12 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <TrendingUp className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">True Engagement</h3>
                <p className="text-blue-200 text-sm">
                  Weighted engagement analysis beyond simple likes and comments
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="bg-gradient-to-r from-purple-500 to-pink-600 w-12 h-12 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <Users className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">Audience Sentiment</h3>
                <p className="text-blue-200 text-sm">
                  AI-powered sentiment and psychographic analysis of followers
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="bg-gradient-to-r from-orange-500 to-red-600 w-12 h-12 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <Shield className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">Brand Safety</h3>
                <p className="text-blue-200 text-sm">
                  Content analysis for brand safety and professionalism scoring
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-md rounded-xl p-6 border border-white/20">
                <div className="bg-gradient-to-r from-blue-500 to-cyan-600 w-12 h-12 rounded-lg flex items-center justify-center mb-4 mx-auto">
                  <BarChart3 className="h-6 w-6 text-white" />
                </div>
                <h3 className="text-lg font-semibold text-white mb-2">Niche Authority</h3>
                <p className="text-blue-200 text-sm">
                  Credibility assessment within specific market segments
                </p>
              </div>
            </div>

            {/* Supported Platforms */}
            <div className="bg-white/10 backdrop-blur-md rounded-xl p-8 border border-white/20">
              <h3 className="text-2xl font-semibold text-white mb-6">Supported Platforms</h3>
              <div className="flex justify-center space-x-8">
                <div className="text-center">
                  <div className="w-16 h-16 bg-gradient-to-r from-pink-500 to-purple-600 rounded-full flex items-center justify-center mb-2">
                    <span className="text-white font-bold text-lg">IG</span>
                  </div>
                  <p className="text-blue-200 text-sm">Instagram</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-gradient-to-r from-red-500 to-pink-600 rounded-full flex items-center justify-center mb-2">
                    <span className="text-white font-bold text-lg">TT</span>
                  </div>
                  <p className="text-blue-200 text-sm">TikTok</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-gradient-to-r from-blue-600 to-blue-800 rounded-full flex items-center justify-center mb-2">
                    <span className="text-white font-bold text-lg">YT</span>
                  </div>
                  <p className="text-blue-200 text-sm">YouTube</p>
                </div>
                <div className="text-center">
                  <div className="w-16 h-16 bg-gradient-to-r from-sky-400 to-blue-600 rounded-full flex items-center justify-center mb-2">
                    <span className="text-white font-bold text-lg">TW</span>
                  </div>
                  <p className="text-blue-200 text-sm">Twitter</p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Analysis Dashboard */
          <AnalysisDashboard />
        )}
      </main>
    </div>
  );
}

export default App;