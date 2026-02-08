#!/usr/bin/env python3
import requests
import json

API_URL = "https://1t75jemg1i.execute-api.us-east-1.amazonaws.com/dev/metrics"

try:
    print("Testing API endpoint...")
    response = requests.get(API_URL, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    print(f"\nResponse Body:")
    data = response.json()
    print(json.dumps(data, indent=2))
except Exception as e:
    print(f"Error: {str(e)}")
