#!/usr/bin/env python3
"""
Log Generator for Real-Time Log Analytics & Security Monitor
Simulates a busy server generating logs and sending them to AWS Kinesis
"""

import json
import random
import time
import argparse
from datetime import datetime, timedelta
import boto3
from typing import Dict, List

# Sample data for realistic log generation
ENDPOINTS = [
    "/api/login", "/api/users", "/api/products", "/api/orders", "/api/payments",
    "/api/dashboard", "/api/profile", "/api/settings", "/health", "/metrics"
]

HTTP_METHODS = ["GET", "POST", "PUT", "DELETE", "PATCH"]

STATUS_CODES = [200, 201, 204, 400, 401, 403, 404, 500, 502, 503]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    "PostmanRuntime/7.26.5",
    "curl/7.64.1"
]

COUNTRIES = ["US", "UK", "DE", "FR", "JP", "IN", "BR", "RU", "CN", "KR"]

# Threat patterns
SUSPICIOUS_IPS = ["192.168.1.100", "10.0.0.5", "172.16.0.20"]


def generate_random_ip() -> str:
    """Generate a random IP address"""
    return f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}"


def generate_log() -> Dict:
    """Generate a single log entry"""
    # 5% chance of suspicious IP
    if random.random() < 0.05:
        ip_address = random.choice(SUSPICIOUS_IPS)
    else:
        ip_address = generate_random_ip()

    return {
        "timestamp": datetime.utcnow().isoformat(),
        "ipAddress": ip_address,
        "requestType": random.choice(HTTP_METHODS),
        "endpoint": random.choice(ENDPOINTS),
        "statusCode": random.choice(STATUS_CODES),
        "responseTime": random.randint(10, 5000),
        "userAgent": random.choice(USER_AGENTS),
        "country": random.choice(COUNTRIES)
    }


def send_to_kinesis(kinesis_client, stream_name: str, log_entry: Dict) -> None:
    """Send a single log entry to Kinesis"""
    try:
        kinesis_client.put_record(
            StreamName=stream_name,
            Data=json.dumps(log_entry),
            PartitionKey=log_entry["ipAddress"]
        )
        print(f"✓ Sent log from {log_entry['ipAddress']} - {log_entry['endpoint']} - {log_entry['statusCode']}")
    except Exception as e:
        print(f"✗ Error sending to Kinesis: {e}")


def main():
    parser = argparse.ArgumentParser(description="Generate logs and send to AWS Kinesis")
    parser.add_argument("--stream-name", default="cyber-shield-logs", help="Kinesis stream name")
    parser.add_argument("--region", default="us-east-1", help="AWS region")
    parser.add_argument("--count", type=int, default=0, help="Number of logs to generate (0 = infinite)")
    parser.add_argument("--interval", type=float, default=1.0, help="Interval between logs in seconds")
    parser.add_argument("--mock", action="store_true", help="Run in mock mode without AWS connection")
    
    args = parser.parse_args()

    if not args.mock:
        kinesis_client = boto3.client("kinesis", region_name=args.region)
        print(f"Connected to AWS Kinesis in region {args.region}")
    else:
        kinesis_client = None
        print("Running in MOCK mode (logs will be printed, not sent to Kinesis)")

    print(f"Starting log generator...")
    print(f"Stream: {args.stream_name}")
    print(f"Interval: {args.interval}s")
    print(f"Total logs: {args.count if args.count > 0 else 'infinite'}")
    print("-" * 60)

    count = 0
    try:
        while True:
            log_entry = generate_log()
            
            if kinesis_client:
                send_to_kinesis(kinesis_client, args.stream_name, log_entry)
            else:
                print(f"[MOCK] {json.dumps(log_entry)}")

            count += 1
            if args.count > 0 and count >= args.count:
                break

            time.sleep(args.interval)

    except KeyboardInterrupt:
        print(f"\n\nGenerator stopped. Generated {count} logs.")


if __name__ == "__main__":
    main()
