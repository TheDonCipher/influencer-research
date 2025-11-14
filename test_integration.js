// Simple integration test for frontend-backend connection
import { backendAPI } from '../src/services/backendAPI';

async function testIntegration() {
  console.log('🚀 Testing SponsorScope AI Frontend-Backend Integration...\n');
  
  try {
    // Test 1: Health Check
    console.log('1️⃣ Testing backend health...');
    const health = await backendAPI.getHealth();
    console.log('✅ Backend is healthy:', health);
    
    // Test 2: Supported Platforms
    console.log('\n2️⃣ Testing supported platforms...');
    const platforms = await backendAPI.getSupportedPlatforms();
    console.log('✅ Supported platforms:', platforms.platforms.map(p => p.name).join(', '));
    
    // Test 3: Analysis Job Submission
    console.log('\n3️⃣ Testing analysis job submission...');
    const testHandle = 'test_influencer_' + Date.now();
    const testPlatform = 'instagram';
    
    console.log(`📝 Submitting analysis for @${testHandle} on ${testPlatform}...`);
    const jobResponse = await backendAPI.submitAnalysis({
      handle: testHandle,
      platform: testPlatform
    });
    
    console.log('✅ Job submitted successfully:', {
      jobId: jobResponse.job_id,
      status: jobResponse.status,
      message: jobResponse.message
    });
    
    // Test 4: Job Polling and Results
    console.log('\n4️⃣ Testing job completion and results...');
    console.log('⏳ Waiting for analysis to complete (this may take ~5-10 seconds)...');
    
    const result = await backendAPI.pollJobStatus(jobResponse.job_id, 30, 2000);
    
    console.log('✅ Analysis completed successfully!');
    console.log('\n📊 Analysis Results Summary:');
    console.log(`   Overall Score: ${result.analysis.analysis.overallScore}/100`);
    console.log(`   Engagement Score: ${result.analysis.analysis.trueEngagement.score}/100`);
    console.log(`   Sentiment Score: ${result.analysis.analysis.audienceSentiment.score}/100`);
    console.log(`   Brand Safety Score: ${result.analysis.analysis.brandSafety.score}/100`);
    console.log(`   Niche Credibility: ${result.analysis.analysis.nicheCredibility.score}/100`);
    console.log(`   Recommendation: ${result.analysis.recommendations.goNoGo}`);
    
    console.log('\n🎉 Integration test completed successfully!');
    console.log('\n💡 Next steps:');
    console.log('   - Start the frontend development server');
    console.log('   - Navigate to http://localhost:5173');
    console.log('   - Enter an influencer handle and platform');
    console.log('   - Click "Analyze Influencer" to see the full integration in action!');
    
  } catch (error) {
    console.error('❌ Integration test failed:', error);
    console.log('\n🔧 Troubleshooting:');
    console.log('   - Make sure the Python backend is running on http://localhost:8001');
    console.log('   - Check that Redis is running on port 6379');
    console.log('   - Verify all Python dependencies are installed');
    console.log('   - Check browser console for CORS or network issues');
  }
}

// Run the test
testIntegration().catch(console.error);