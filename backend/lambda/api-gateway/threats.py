"""
API Gateway Lambda - Threats Endpoint
Exposes GET /threats endpoint for retrieving security threats
"""
import json
import boto3
from datetime import datetime, timedelta
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('SecurityThreats')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """
    GET /threats
    Returns list of detected security threats, optionally filtered
    Query params: severity (CRITICAL, HIGH, MEDIUM), limit
    """
    try:
        # Parse query parameters
        query_params = event.get('queryStringParameters', {}) or {}
        severity = query_params.get('severity')
        limit = int(query_params.get('limit', 50))
        
        # Build query
        response = table.scan(Limit=limit)
        threats = response.get('Items', [])
        
        # Filter by severity if specified
        if severity:
            threats = [t for t in threats if t.get('severity') == severity]
        
        # Sort by timestamp, most recent first
        threats.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'threats': threats,
                'count': len(threats),
                'timestamp': datetime.now().isoformat()
            }, cls=DecimalEncoder)
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({'error': str(e)})
        }
