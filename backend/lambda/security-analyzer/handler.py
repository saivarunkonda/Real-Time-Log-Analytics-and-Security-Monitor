#!/usr/bin/env python3
"""
AWS Lambda handler for security analysis
Analyzes logs from Kinesis stream and detects threats
"""

import json
import base64
from datetime import datetime, timedelta
from collections import defaultdict
import boto3

dynamodb = boto3.resource("dynamodb")
threats_table = dynamodb.Table("SecurityThreats")
blacklist_table = dynamodb.Table("Blacklist")

# Configuration thresholds
BRUTE_FORCE_THRESHOLD = 5  # Failed attempts
FAILED_LOGIN_TIME_WINDOW = 60  # seconds
SQL_INJECTION_KEYWORDS = ["union", "select", "insert", "drop", "exec", "--"]


def is_failed_login(log: dict) -> bool:
    """Check if log represents a failed login attempt"""
    return (log.get("endpoint") == "/api/login" and 
            log.get("statusCode") in [401, 403])


def is_sql_injection_attempt(log: dict) -> bool:
    """Check if log contains SQL injection patterns"""
    endpoint = log.get("endpoint", "").lower()
    return any(keyword in endpoint for keyword in SQL_INJECTION_KEYWORDS)


def check_brute_force(logs: list, ip_address: str) -> dict:
    """Check if IP has multiple failed login attempts"""
    failed_attempts = sum(1 for log in logs if is_failed_login(log))
    
    if failed_attempts >= BRUTE_FORCE_THRESHOLD:
        return {
            "detected": True,
            "threatType": "BRUTE_FORCE",
            "severity": "HIGH" if failed_attempts >= BRUTE_FORCE_THRESHOLD * 2 else "MEDIUM",
            "failedAttempts": failed_attempts,
            "description": f"Detected {failed_attempts} failed login attempts in {FAILED_LOGIN_TIME_WINDOW} seconds"
        }
    
    return {"detected": False}


def analyze_log(log: dict) -> list:
    """Analyze single log and return detected threats"""
    threats = []

    # Check for SQL injection
    if is_sql_injection_attempt(log):
        threats.append({
            "threatType": "SQL_INJECTION",
            "severity": "CRITICAL",
            "ipAddress": log.get("ipAddress"),
            "description": f"Potential SQL injection in endpoint: {log.get('endpoint')}"
        })

    # Check for suspicious HTTP status codes
    if log.get("statusCode") == 503:
        threats.append({
            "threatType": "DDoS",
            "severity": "HIGH",
            "ipAddress": log.get("ipAddress"),
            "description": "Service unavailable - possible DDoS attack"
        })

    return threats


def store_threat(threat: dict) -> None:
    """Store threat in DynamoDB"""
    try:
        threat_record = {
            "id": f"{threat['ipAddress']}#{datetime.utcnow().isoformat()}",
            "ipAddress": threat["ipAddress"],
            "threatType": threat["threatType"],
            "severity": threat["severity"],
            "description": threat["description"],
            "detectedAt": datetime.utcnow().isoformat(),
            "ttl": int((datetime.utcnow() + timedelta(days=7)).timestamp())
        }
        threats_table.put_item(Item=threat_record)
        print(f"Stored threat: {threat['threatType']} from {threat['ipAddress']}")
    except Exception as e:
        print(f"Error storing threat: {e}")


def update_blacklist(ip_address: str) -> None:
    """Add IP to blacklist"""
    try:
        blacklist_table.put_item(
            Item={
                "ipAddress": ip_address,
                "addedAt": datetime.utcnow().isoformat(),
                "ttl": int((datetime.utcnow() + timedelta(days=30)).timestamp())
            }
        )
        print(f"Added {ip_address} to blacklist")
    except Exception as e:
        print(f"Error updating blacklist: {e}")


def lambda_handler(event, context):
    """
    Lambda handler for Kinesis stream events
    """
    print(f"Processing {len(event['Records'])} records")
    
    try:
        for record in event["Records"]:
            # Decode Kinesis record
            payload = base64.b64decode(record["kinesis"]["data"])
            log = json.loads(payload)
            
            print(f"Analyzing log: {log.get('ipAddress')} - {log.get('endpoint')}")
            
            # Analyze log for threats
            threats = analyze_log(log)
            
            for threat in threats:
                store_threat(threat)
                
                # Update blacklist for critical threats
                if threat["severity"] == "CRITICAL":
                    update_blacklist(threat["ipAddress"])

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Processing completed successfully",
                "recordsProcessed": len(event["Records"])
            })
        }

    except Exception as e:
        print(f"Error in lambda_handler: {e}")
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }
