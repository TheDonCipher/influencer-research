import httpx
import json
import time
import asyncio

async def test_api():
    base_url = "http://localhost:8001"
    
    print("Testing SponsorScope AI API...")
    
    async with httpx.AsyncClient() as client:
        # Test health endpoint
        print("\n1. Testing health endpoint...")
        try:
            response = await client.get(f"{base_url}/api/health")
            print(f"Health check: {response.status_code} - {response.json()}")
        except Exception as e:
            print(f"Health check failed: {e}")
            return
        
        # Test platforms endpoint
        print("\n2. Testing platforms endpoint...")
        try:
            response = await client.get(f"{base_url}/api/platforms")
            platforms = response.json()
            print(f"Platforms: {json.dumps(platforms, indent=2)}")
        except Exception as e:
            print(f"Platforms check failed: {e}")
            return
        
        # Test analysis endpoint
        print("\n3. Testing analysis endpoint...")
        try:
            data = {
                "handle": "fashion_influencer_test",
                "platform": "instagram"
            }
            response = await client.post(f"{base_url}/api/analyze", json=data)
            result = response.json()
            print(f"Analysis request: {response.status_code}")
            print(f"Job created: {json.dumps(result, indent=2)}")
            
            job_id = result.get("job_id")
            if job_id:
                print(f"\n4. Checking job status for {job_id}...")
                
                # Poll for status
                for i in range(10):  # Try 10 times with delays
                    await asyncio.sleep(1)
                    status_response = await client.get(f"{base_url}/api/job/{job_id}/status")
                    status_data = status_response.json()
                    
                    print(f"Status check {i+1}: {status_data.get('status')} - Progress: {status_data.get('progress')}%")
                    
                    if status_data.get('status') == 'completed':
                        print("\n5. Getting final results...")
                        result_response = await client.get(f"{base_url}/api/job/{job_id}/result")
                        final_result = result_response.json()
                        print(f"Final analysis: {json.dumps(final_result, indent=2)}")
                        break
                    elif status_data.get('status') == 'failed':
                        print(f"Job failed: {status_data.get('error')}")
                        break
                else:
                    print("Job didn't complete in expected time")
            
        except Exception as e:
            print(f"Analysis test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_api())