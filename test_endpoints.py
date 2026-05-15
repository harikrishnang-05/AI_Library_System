#!/usr/bin/env python
"""Test ML recommendation endpoints."""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("Testing ML Recommendation Endpoints\n" + "="*50)

# Test 1: Search endpoint
print("\n1. Testing /api/recommendations/search endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/recommendations/search?q=harry&limit=3")
    if response.status_code == 200:
        data = response.json()
        print(f" Search works!")
        print(f"   Type: {data.get('type')}")
        print(f"   Query: {data.get('query')}")
        print(f"   Results: {len(data.get('recommendations', []))} books found")
        if data.get('recommendations'):
            print(f"   Sample: {data['recommendations'][0]['title']}")
    else:
        print(f" Error: {response.status_code}")
except Exception as e:
    print(f" Error: {e}")

#Test 2: Content-based recommendations
print("\n2. Testing /api/recommendations/content/<book_id> endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/recommendations/content/1?limit=3")
    if response.status_code == 200:
        data = response.json()
        print(f" Content-based recommendations work!")
        print(f"   Type: {data.get('type')}")
        print(f"   Recommendations: {len(data.get('recommendations', []))} books")
        if data.get('recommendations'):
            print(f"   Sample: {data['recommendations'][0].get('title', 'Unknown')}")
    else:
        print(f" Error: {response.status_code}")
except Exception as e:
    print(f" Error: {e}")

# Test 3: Genre recommendations
print("\n3. Testing /api/recommendations/genre/<genre> endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/recommendations/genre/Fiction?limit=3")
    if response.status_code == 200:
        data = response.json()
        print(f" Genre recommendations work!")
        print(f"   Type: {data.get('type')}")
        print(f"   Genre: {data.get('genre')}")
        print(f"   Books: {len(data.get('recommendations', []))} books")
    else:
        print(f" Error: {response.status_code}")
except Exception as e:
    print(f" Error: {e}")

# Test 4: ML title endpoint
print("\n4. Testing /api/recommendations/ml/title/<title> endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/recommendations/ml/title/Normal%20People?limit=3")
    if response.status_code == 200:
        data = response.json()
        print(f" ML title recommendations work!")
        print(f"   Type: {data.get('type')}")
        print(f"   Title: {data.get('title')}")
        print(f"   Recommendations: {len(data.get('recommendations', []))} books")
        if data.get('recommendations'):
            rec = data['recommendations'][0]
            print(f"   Sample: {rec.get('title')} (similarity: {rec.get('similarity', 'N/A')})")
    else:
        print(f" Error: {response.status_code}")
except Exception as e:
    print(f" Error: {e}")

#Test 5: Trending books
print("\n5. Testing /api/recommendations/trending endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/recommendations/trending?limit=3")
    if response.status_code == 200:
        data = response.json()
        print(f" Trending recommendations work!")
        print(f"   Type: {data.get('type')}")
        print(f"   Books: {len(data.get('recommendations', []))} books")
    else:
        print(f" Error: {response.status_code}")
except Exception as e:
    print(f" Error: {e}")

print("\n" + "="*50)
print("Testing complete!")
