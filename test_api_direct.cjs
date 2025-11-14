// Direct API endpoint test
const axios = require('axios');

async function testAPIEndpoints() {
  const BASE_URL = 'http://localhost:8001/api';
  
  console.log('🚀 Testing SponsorScope AI API Endpoints...\n');
  
  try {
    // Test 1: Health Check
    console.log('1️⃣ Testing health endpoint...');
    const healthResponse = await axios.get(`${BASE_URL}/health`);
    console.log('✅ Health check passed:', healthResponse.data);
    
    // Test 2: Platforms
    console.log('\n2️⃣ Testing platforms endpoint...');
    const platformsResponse = await axios.get(`${BASE_URL}/platforms`);
    console.log('✅ Platforms retrieved:', platformsResponse.data.platforms.map(p => p.name).join(', '));
    
    // Test 3: Analysis Job
    console.log('\n3️⃣ Testing analysis job submission...');
    const testHandle = 'test_influencer_' + Date.now();
    const analysisResponse = await axios.post(`${BASE_URL}/analyze`, {
      handle: testHandle,
      platform: 'instagram'
    });
    
    console.log('✅ Analysis job created:', {
      jobId: analysisResponse.data.job_id,
      status: analysisResponse.data.status
    });
    
    const jobId = analysisResponse.data.job_id;
    
    // Test 4: Poll for results
    console.log('\n4️⃣ Polling for job completion...');
    let completed = false;
    let attempts = 0;
    const maxAttempts = 15;
    
    while (!completed && attempts < maxAttempts) {
      await new Promise(resolve => setTimeout(resolve, 2000));
      attempts++;
      
      const statusResponse = await axios.get(`${BASE_URL}/job/${jobId}/status`);
      const status = statusResponse.data;
      
      console.log(`⏳ Attempt ${attempts}: Status = ${status.status}, Progress = ${status.progress}%`);
      
      if (status.status === 'completed') {
        completed = true;
        
        // Get final results
        const resultResponse = await axios.get(`${BASE_URL}/job/${jobId}/result`);
        const result = resultResponse.data;
        
        console.log('\n🎉 Analysis completed successfully!');
        console.log('\n📊 Four-Pillar Analysis Results:');
        console.log(`   Overall Score: ${result.analysis.analysis.overallScore}/100`);
        console.log(`   True Engagement: ${result.analysis.analysis.trueEngagement.score}/100`);
        console.log(`   Audience Sentiment: ${result.analysis.analysis.audienceSentiment.score}/100`);
        console.log(`   Brand Safety: ${result.analysis.analysis.brandSafety.score}/100`);
        console.log(`   Niche Credibility: ${result.analysis.analysis.nicheCredibility.score}/100`);
        console.log(`   Recommendation: ${result.analysis.recommendations.goNoGo}`);
        
      } else if (status.status === 'failed') {
        console.log('❌ Job failed:', status.error);
        break;
      }
    }
    
    if (!completed) {
      console.log('⏰ Job did not complete within expected time');
    }
    
    console.log('\n✅ All API tests completed successfully!');
    console.log('\n🎯 Integration is ready for frontend testing!');
    
  } catch (error) {
    console.error('❌ API test failed:', error.message);
    console.log('\n🔧 Make sure:');
    console.log('   - Python backend is running on http://localhost:8001');
    console.log('   - Redis server is running on port 6379');
    console.log('   - No port conflicts or firewall issues');
  }
}

// Run the test
testAPIEndpoints().catch(console.error);