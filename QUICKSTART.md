# Cyber-Shield: Quick Start Guide

## 🚀 5-Minute Setup (Development)

### Option 1: With Docker (Recommended)
```bash
# Clone/navigate to project
cd Real-Time-Log-Analytics-and-Security-Monitor

# Start all services
docker-compose up

# Dashboard will be available at http://localhost:4200
```

### Option 2: Manual Setup

#### Prerequisites
- Node.js 16+ ([Download](https://nodejs.org/))
- Python 3.8+ ([Download](https://www.python.org/downloads/))
- AWS Account (free tier eligible)

#### Step 1: Install Dependencies
```bash
# Frontend
npm install
npm install --save @angular/material @angular/cdk d3

# Backend
cd backend
pip install -r requirements.txt
cd ..
```

#### Step 2: Configure AWS
```bash
# If you don't have AWS CLI
pip install awscli

# Configure credentials
aws configure

# When prompted:
# AWS Access Key ID: [your key]
# AWS Secret Access Key: [your secret]
# Default region: us-east-1
# Default output format: json
```

#### Step 3: Deploy AWS Resources
```bash
# Create CloudFormation stack
aws cloudformation create-stack \
  --stack-name cyber-shield-stack \
  --template-body file://infrastructure/cloudformation.json \
  --region us-east-1 \
  --capabilities CAPABILITY_IAM
```

#### Step 4: Run Components

**Terminal 1 - Angular Dashboard:**
```bash
ng serve --open
# Opens http://localhost:4200
```

**Terminal 2 - Log Generator (Mock Mode):**
```bash
cd backend/log-generator
python log_generator.py --mock --interval 0.5
```

**Terminal 3 (Optional) - Local Testing:**
```bash
python test.py
```

## 🔧 Configuration

### Environment Variables
Update `src/environments/environment.ts`:
```typescript
export const environment = {
  apiUrl: 'https://your-api-gateway-endpoint',
  appSync: {
    endpoint: 'https://your-appsync-endpoint',
    apiKey: 'your-api-key'
  }
};
```

Update `aws-config.json` with your AWS resources.

## 📊 Testing the System

### 1. Generate Sample Logs
```bash
python backend/log-generator/log_generator.py --mock --count 100
```

### 2. Test Threat Detection
```bash
python test.py
```

### 3. Check Dashboard
Open http://localhost:4200 in browser

## 🔌 API Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/metrics` | GET | Dashboard metrics |
| `/api/threats` | GET | List security threats |
| `/api/logs` | GET | View logs |
| `/api/blacklist` | POST | Block IP |
| `/api/report` | GET | Download PDF report |

## 📈 Monitoring

### CloudWatch Logs
```bash
# View Lambda logs
aws logs tail /aws/lambda/security-analyzer --follow

# View Kinesis metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/Kinesis \
  --metric-name IncomingRecords \
  --dimensions Name=StreamName,Value=cyber-shield-logs \
  --start-time 2024-01-01T00:00:00Z \
  --end-time 2024-01-02T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

### DynamoDB Tables
```bash
# List tables
aws dynamodb list-tables

# Describe threats table
aws dynamodb describe-table --table-name SecurityThreats

# Scan recent threats
aws dynamodb scan --table-name SecurityThreats --limit 10
```

## 🛠️ Troubleshooting

### Port Already in Use (4200)
```bash
# Kill process on port 4200
# Windows
netstat -ano | findstr :4200
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :4200
kill -9 <PID>
```

### AWS Credentials Not Found
```bash
# Check credentials
aws sts get-caller-identity

# Or set environment variables
$env:AWS_ACCESS_KEY_ID = "your-key"
$env:AWS_SECRET_ACCESS_KEY = "your-secret"
```

### Lambda Function Not Triggering
```bash
# Check event source mapping
aws lambda list-event-source-mappings \
  --function-name security-analyzer

# Create mapping if missing
aws lambda create-event-source-mapping \
  --event-source-arn arn:aws:kinesis:us-east-1:ACCOUNT:stream/cyber-shield-logs \
  --function-name security-analyzer \
  --enabled \
  --batch-size 100 \
  --starting-position LATEST
```

## 📚 Next Steps

1. **Customize Threat Rules**: Edit `backend/lambda/security-analyzer/handler.py`
2. **Add Geographic Data**: Integrate MaxMind GeoIP database
3. **Enable Authentication**: Set up Amazon Cognito
4. **Deploy to Production**: Use AWS SAM or CDK
5. **Add Email Alerts**: Integrate AWS SNS
6. **Enable Logging**: CloudWatch and X-Ray tracing

## 📞 Support

- **AWS Documentation**: https://docs.aws.amazon.com/
- **Angular Docs**: https://angular.io/docs
- **AWS Kinesis Data Streams**: https://docs.aws.amazon.com/kinesis/
- **AppSync GraphQL**: https://docs.aws.amazon.com/appsync/

## 🎓 Learning Resources

- [Building Real-Time Applications with AWS AppSync](https://aws.amazon.com/appsync/resources/)
- [Kinesis Data Streams Concepts](https://docs.aws.amazon.com/kinesis/latest/dev/key-concepts.html)
- [DynamoDB Best Practices](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)
- [Angular Security Guide](https://angular.io/guide/security)

---

**Stuck?** Check the main README.md for detailed architecture documentation.
