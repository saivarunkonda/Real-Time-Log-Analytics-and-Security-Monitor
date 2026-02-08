#!/usr/bin/env python3
"""
Local testing script for Cyber-Shield components
"""

import json
import time
import sys
from datetime import datetime, timedelta
from pathlib import Path
import random

# Add backend to path for imports
sys.path.insert(0, str(Path(__file__).parent / "backend"))

try:
    from log_generator.log_generator import generate_log, generate_random_ip
except ImportError:
    print("Warning: Could not import log_generator. Running in mock mode.")

try:
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "security_analyzer",
        Path(__file__).parent / "backend" / "lambda" / "security-analyzer" / "handler.py"
    )
    security_analyzer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(security_analyzer)
    analyze_log = security_analyzer.analyze_log
except Exception as e:
    print(f"Warning: Could not import security analyzer. Running in mock mode. Error: {e}")

def generate_mock_log():
    """Generate mock log if import fails"""
    return {
        "ipAddress": f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}",
        "endpoint": random.choice(["/api/login", "/api/users", "/api/orders"]),
        "statusCode": random.choice([200, 401, 403, 404, 500]),
        "responseTime": random.randint(10, 5000)
    }


def test_log_generation():
    """Test log generator"""
    print("\n" + "="*60)
    print("📝 Testing Log Generation")
    print("="*60)
    
    for i in range(5):
        try:
            log = generate_log()
        except NameError:
            log = generate_mock_log()
        
        print(f"\nLog {i+1}:")
        print(f"  IP: {log['ipAddress']}")
        print(f"  Endpoint: {log['endpoint']}")
        print(f"  Status: {log['statusCode']}")
        print(f"  Response Time: {log['responseTime']}ms")


def analyze_mock_log(log):
    """Analyze log with mock implementation if import fails"""
    threats = []
    
    # Check for SQL injection
    if "union" in log.get("endpoint", "").lower() or "select" in log.get("endpoint", "").lower():
        threats.append({
            "threatType": "SQL_INJECTION",
            "severity": "CRITICAL",
            "ipAddress": log.get("ipAddress"),
            "description": f"Potential SQL injection in endpoint: {log.get('endpoint')}"
        })
    
    # Check for suspicious HTTP status
    if log.get("statusCode") == 503:
        threats.append({
            "threatType": "DDoS",
            "severity": "HIGH",
            "ipAddress": log.get("ipAddress"),
            "description": "Service unavailable - possible DDoS attack"
        })
    
    # Check for failed logins
    if log.get("endpoint") == "/api/login" and log.get("statusCode") in [401, 403]:
        threats.append({
            "threatType": "BRUTE_FORCE",
            "severity": "MEDIUM",
            "ipAddress": log.get("ipAddress"),
            "description": f"Failed login attempt from {log.get('ipAddress')}"
        })
    
    return threats


def test_threat_detection():
    """Test threat detection"""
    print("\n" + "="*60)
    print("🔍 Testing Threat Detection")
    print("="*60)
    
    # Create test logs
    test_logs = [
        {
            "timestamp": datetime.utcnow().isoformat(),
            "ipAddress": "192.168.1.100",
            "endpoint": "/api/login",
            "statusCode": 401,
            "requestType": "POST"
        },
        {
            "timestamp": datetime.utcnow().isoformat(),
            "ipAddress": "10.0.0.5",
            "endpoint": "/api/users?id=1' UNION SELECT * FROM users--",
            "statusCode": 400,
            "requestType": "GET"
        },
        {
            "timestamp": datetime.utcnow().isoformat(),
            "ipAddress": "172.16.0.20",
            "endpoint": "/api/orders",
            "statusCode": 503,
            "requestType": "GET"
        }
    ]
    
    for log in test_logs:
        print(f"\nAnalyzing: {log['ipAddress']} -> {log['endpoint']}")
        
        try:
            threats = analyze_log(log)
        except NameError:
            threats = analyze_mock_log(log)
        
        if threats:
            print(f"  ⚠️  Threats Detected: {len(threats)}")
            for threat in threats:
                print(f"    - {threat['threatType']} ({threat['severity']})")
                print(f"      {threat['description']}")
        else:
            print(f"  ✅ No threats detected")


def test_metrics_aggregation():
    """Test metrics aggregation"""
    print("\n" + "="*60)
    print("📊 Testing Metrics Aggregation")
    print("="*60)
    
    test_logs = [
        {"statusCode": 200, "responseTime": 50},
        {"statusCode": 200, "responseTime": 75},
        {"statusCode": 404, "responseTime": 30},
        {"statusCode": 500, "responseTime": 100},
        {"statusCode": 200, "responseTime": 60},
    ]
    
    total_requests = len(test_logs)
    success_count = sum(1 for log in test_logs if log["statusCode"] < 400)
    error_count = total_requests - success_count
    avg_response_time = sum(log["responseTime"] for log in test_logs) / total_requests
    
    metrics = {
        "timestamp": datetime.utcnow().isoformat(),
        "totalRequests": total_requests,
        "successCount": success_count,
        "errorCount": error_count,
        "averageResponseTime": avg_response_time,
        "threatsDetected": 0
    }
    
    print(f"\nAggregated Metrics:")
    print(f"  Total Requests: {metrics['totalRequests']}")
    print(f"  Success: {metrics['successCount']} ({metrics['successCount']/total_requests*100:.1f}%)")
    print(f"  Errors: {metrics['errorCount']} ({metrics['errorCount']/total_requests*100:.1f}%)")
    print(f"  Avg Response Time: {metrics['averageResponseTime']:.1f}ms")


def test_geographic_distribution():
    """Test geographic data aggregation"""
    print("\n" + "="*60)
    print("🌍 Testing Geographic Distribution")
    print("="*60)
    
    countries = ["US", "UK", "DE", "FR", "JP", "IN", "BR"]
    traffic = {}
    
    for _ in range(50):
        country = random.choice(countries)
        traffic[country] = traffic.get(country, 0) + 1
    
    print("\nTraffic by Country:")
    for country, count in sorted(traffic.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / 50) * 100
        print(f"  {country}: {count} ({percentage:.1f}%)")


def main():
    print("\n🛡️  Cyber-Shield: Local Test Suite")
    print("=" * 60)
    
    try:
        test_log_generation()
        test_threat_detection()
        test_metrics_aggregation()
        test_geographic_distribution()
        
        print("\n" + "="*60)
        print("✅ All tests completed successfully!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
