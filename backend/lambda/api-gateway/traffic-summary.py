"""
API Gateway Lambda - Traffic Summary Endpoint
Exposes GET /traffic-summary endpoint for 24-hour traffic trends
"""
import json
import boto3
from datetime import datetime, timedelta
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table('TrafficSummary')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    """
    GET /traffic-summary
    Returns 24-hour traffic trend data
    """
    try:
        # Query last 24 hours of traffic data
        now = datetime.now()
        day_ago = now - timedelta(days=1)
        
        response = table.scan(
            FilterExpression='#ts BETWEEN :start AND :end',
            ExpressionAttributeNames={'#ts': 'timestamp'},
            ExpressionAttributeValues={
                ':start': int(day_ago.timestamp()),
                ':end': int(now.timestamp())
            }
        )
        
        traffic_data = response.get('Items', [])
        
        # Sort by timestamp
        traffic_data.sort(key=lambda x: x.get('timestamp', 0))
        
        # Calculate summary statistics
        total_requests = sum(t.get('requests', 0) for t in traffic_data)
        total_threats = sum(t.get('threats', 0) for t in traffic_data)
        avg_latency = sum(t.get('latency', 0) for t in traffic_data) / max(len(traffic_data), 1)
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'traffic': traffic_data,
                'summary': {
                    'totalRequests': total_requests,
                    'totalThreats': total_threats,
                    'averageLatency': avg_latency,
                    'period': '24_hours',
                    'dataPoints': len(traffic_data)
                },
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
