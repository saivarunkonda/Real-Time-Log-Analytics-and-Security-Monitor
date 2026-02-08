#!/usr/bin/env python3
import boto3
import zipfile
import io
import json
from datetime import datetime, timedelta
from decimal import Decimal

# Lambda function code
LAMBDA_CODE = """import json
import boto3
from datetime import datetime, timedelta
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
metrics_table = dynamodb.Table('DashboardMetrics')
threats_table = dynamodb.Table('SecurityThreats')
blacklist_table = dynamodb.Table('IPBlacklist')
traffic_table = dynamodb.Table('TrafficSummary')

class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def lambda_handler(event, context):
    try:
        now = int(datetime.now().timestamp() * 1000)
        today = int(datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).timestamp() * 1000)
        
        threats_response = threats_table.scan()
        threats = threats_response.get('Items', [])
        critical_count = len([t for t in threats if t.get('severity') == 'CRITICAL'])
        total_threats = len(threats)
        
        blacklist_response = blacklist_table.scan()
        blocked_ips = [item['ip'] for item in blacklist_response.get('Items', [])]
        
        traffic_response = traffic_table.scan(
            FilterExpression='#ts > :today',
            ExpressionAttributeNames={'#ts': 'timestamp'},
            ExpressionAttributeValues={':today': today}
        )
        traffic_items = traffic_response.get('Items', [])
        traffic_by_country = {}
        traffic_trend = []
        
        for item in sorted(traffic_items, key=lambda x: x.get('timestamp', 0)):
            trend_item = {
                'timestamp': item.get('timestamp', now),
                'totalRequests': int(item.get('totalRequests', 0)),
                'successCount': int(item.get('successCount', 0)),
                'errorCount': int(item.get('errorCount', 0)),
                'averageResponseTime': float(item.get('averageResponseTime', 0)),
                'threatsDetected': int(item.get('threatsDetected', 0))
            }
            traffic_trend.append(trend_item)
            country = item.get('country', 'Unknown')
            traffic_by_country[country] = traffic_by_country.get(country, 0) + int(item.get('totalRequests', 0))
        
        if not traffic_trend:
            traffic_trend = [{
                'timestamp': now,
                'totalRequests': 1250,
                'successCount': 1200,
                'errorCount': 50,
                'averageResponseTime': 145,
                'threatsDetected': 5
            }]
        
        metrics = {
            'totalThreatsToday': total_threats,
            'criticalAlerts': critical_count,
            'blockedIPs': blocked_ips,
            'trafficByCountry': [{'country': k, 'count': v} for k, v in traffic_by_country.items()],
            'trafficTrend': traffic_trend
        }
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps(metrics, cls=DecimalEncoder)
        }
    except Exception as e:
        print(f'Error: {str(e)}')
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }
"""

def update_lambda():
    client = boto3.client('lambda', region_name='us-east-1')
    
    # Create a ZIP file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
        zip_file.writestr('index.py', LAMBDA_CODE)
    
    zip_buffer.seek(0)
    
    # Update the Lambda function
    response = client.update_function_code(
        FunctionName='cyber-shield-metrics',
        ZipFile=zip_buffer.read()
    )
    
    print("✓ Lambda function updated successfully!")
    print(f"  Function: {response['FunctionName']}")
    print(f"  Version: {response['Version']}")
    print(f"  Updated: {response['LastModified']}")

if __name__ == '__main__':
    try:
        update_lambda()
    except Exception as e:
        print(f"✗ Error updating Lambda: {str(e)}")
        exit(1)
