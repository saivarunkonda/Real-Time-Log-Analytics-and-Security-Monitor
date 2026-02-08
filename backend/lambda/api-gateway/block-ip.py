"""
API Gateway Lambda - Block IP Endpoint
Exposes POST /block-ip endpoint for updating IP blacklist
"""
import json
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb')
blacklist_table = dynamodb.Table('IPBlacklist')

def lambda_handler(event, context):
    """
    POST /block-ip
    Adds an IP address to the blacklist
    Body: { "ip": "192.168.1.100", "reason": "Brute force attack", "expiry": 3600 }
    """
    try:
        # Parse request body
        body = json.loads(event.get('body', '{}'))
        ip_address = body.get('ip')
        reason = body.get('reason', 'Manual block')
        expiry_seconds = int(body.get('expiry', 86400))  # Default 24 hours
        
        if not ip_address:
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({'error': 'IP address is required'})
            }
        
        # Calculate expiry timestamp
        from datetime import datetime, timedelta
        expiry_time = int((datetime.now() + timedelta(seconds=expiry_seconds)).timestamp())
        
        # Add to blacklist with TTL
        blacklist_table.put_item(
            Item={
                'ip': ip_address,
                'timestamp': int(datetime.now().timestamp()),
                'reason': reason,
                'ttl': expiry_time,  # DynamoDB TTL attribute
                'status': 'ACTIVE'
            }
        )
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'message': f'IP {ip_address} added to blacklist',
                'ip': ip_address,
                'reason': reason,
                'expiry_seconds': expiry_seconds,
                'timestamp': datetime.now().isoformat()
            })
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }
