# Cyber-Shield Project Structure

This document provides a complete overview of the project structure and file organization.

## 📁 Directory Layout

```
Real-Time-Log-Analytics-and-Security-Monitor/
│
├── 📄 README.md                          # Main project documentation
├── 📄 QUICKSTART.md                      # 5-minute setup guide
├── 📄 STRUCTURE.md                       # This file
│
├── 🏗️  infrastructure/                   # AWS Infrastructure as Code
│   └── cloudformation.json              # CloudFormation stack template
│
├── 🔧 backend/                          # Backend services
│   │
│   ├── log-generator/                   # Log simulation service
│   │   ├── log_generator.py             # Main generator script
│   │   └── __init__.py
│   │
│   ├── lambda/                          # AWS Lambda functions
│   │   │
│   │   ├── security-analyzer/           # Real-time threat detection
│   │   │   ├── handler.py               # Lambda entry point
│   │   │   ├── requirements.txt
│   │   │   └── __init__.py
│   │   │
│   │   └── pdf-generator/               # Weekly audit report generation
│   │       ├── handler.py               # PDF generation logic
│   │       ├── requirements.txt
│   │       └── __init__.py
│   │
│   ├── appsync/                         # GraphQL configuration
│   │   └── schema.graphql               # GraphQL schema for AppSync
│   │
│   ├── requirements.txt                 # Python dependencies (common)
│   └── __init__.py
│
├── 🎨 src/                              # Angular Frontend
│   │
│   ├── app/
│   │   │
│   │   ├── components/                  # Angular Components
│   │   │   │
│   │   │   ├── dashboard/               # Main security dashboard
│   │   │   │   ├── dashboard.component.ts
│   │   │   │   ├── dashboard.component.html
│   │   │   │   └── dashboard.component.scss
│   │   │   │
│   │   │   ├── alerts/                  # Real-time alerts component
│   │   │   │   ├── alerts.component.ts
│   │   │   │   ├── alerts.component.html
│   │   │   │   └── alerts.component.scss
│   │   │   │
│   │   │   └── traffic-chart/           # Traffic visualization
│   │   │       ├── traffic-chart.component.ts
│   │   │       ├── traffic-chart.component.html
│   │   │       └── traffic-chart.component.scss
│   │   │
│   │   ├── services/                    # Angular Services
│   │   │   ├── log-analytics.service.ts # Log data & REST API
│   │   │   ├── appsync.service.ts       # GraphQL/AppSync integration
│   │   │   ├── api.service.ts           # Generic HTTP client
│   │   │   └── auth.service.ts          # (Future) Authentication
│   │   │
│   │   ├── models/                      # TypeScript Interfaces
│   │   │   └── log.model.ts             # Data models
│   │   │
│   │   └── app.module.ts                # Main Angular module
│   │
│   ├── environments/                    # Environment configurations
│   │   ├── environment.ts               # Development config
│   │   └── environment.prod.ts          # Production config
│   │
│   ├── assets/                          # Static assets
│   └── styles/                          # Global styles
│
├── 🐳 Docker Files
│   ├── Dockerfile                       # Container image definition
│   └── docker-compose.yml               # Multi-container orchestration
│
├── ⚙️  Configuration Files
│   ├── angular.json                     # Angular CLI configuration
│   ├── package.json                     # Node.js dependencies
│   ├── tsconfig.json                    # TypeScript configuration
│   ├── aws-config.json                  # AWS resource configuration
│   └── .dockerignore                    # Docker build exclusions
│
├── 📝 Scripts
│   ├── deploy.sh                        # AWS deployment script
│   ├── test.py                          # Local testing suite
│   └── setup.sh                         # Environment setup
│
└── 📚 Documentation
    ├── README.md                        # Complete documentation
    ├── QUICKSTART.md                    # Quick setup guide
    └── STRUCTURE.md                     # This file

```

## 🎯 Component Descriptions

### Backend Components

#### log-generator/
- **Purpose**: Simulates realistic server logs
- **Technology**: Python 3.8+
- **Features**: 
  - Configurable log generation rate
  - Realistic IP addresses and endpoints
  - Built-in threat patterns
  - Mock mode for testing
- **Run Command**: `python log_generator.py --help`

#### lambda/security-analyzer/
- **Purpose**: Real-time threat detection
- **Triggered By**: Kinesis stream events
- **Timeout**: 60 seconds
- **Memory**: 512 MB
- **Processing**:
  - Analyzes logs for security patterns
  - Stores threats in DynamoDB
  - Updates blacklist for critical threats

#### lambda/pdf-generator/
- **Purpose**: Weekly security audit reports
- **Triggered By**: EventBridge schedule (weekly)
- **Timeout**: 300 seconds
- **Memory**: 1024 MB
- **Output**: PDF files to S3

### Frontend Components

#### Dashboard Component
- **Page**: Main security monitoring interface
- **Features**:
  - Real-time metrics cards
  - Traffic trend charts (D3.js)
  - Geographic distribution map
  - Security alerts panel
  - Threats log table
- **Polling**: 5-second refresh interval
- **WebSocket**: AppSync subscriptions for real-time updates

#### Alerts Component
- **Page**: High-priority security alerts
- **Features**:
  - Real-time alert streaming
  - Severity color coding
  - IP blocking actions
  - Alert dismissal
- **Data Source**: AppSync GraphQL subscription

#### Traffic Chart Component
- **Page**: Traffic visualization
- **Chart Type**: Line chart (ng2-charts)
- **Metrics**: Requests and threats over 24 hours
- **Update**: Poll every 5 seconds

### Services

#### LogAnalyticsService
- HTTP endpoints for data retrieval
- WebSocket connection management
- Threat subscription handling
- File download for reports

#### AppSyncService
- GraphQL query/mutation execution
- Real-time subscription management
- Error handling and retries
- Apollo Client integration

#### ApiService
- Generic HTTP client wrapper
- Request/response interceptors
- Error handling
- Retry logic

## 🔄 Data Flow

```
┌─────────────────┐
│  Log Generator  │
│   (Python)      │
└────────┬────────┘
         │
         │ JSON logs
         ▼
┌──────────────────┐
│ AWS Kinesis      │
│ Stream           │
└────────┬─────────┘
         │
         │ Batch records
         ▼
┌──────────────────────┐
│ Lambda Function      │
│ security-analyzer    │
└──────┬───────────────┘
       │
       ├──▶ DynamoDB (Threats)
       │
       ├──▶ DynamoDB (Blacklist)
       │
       └──▶ EventBridge (Alert)
              │
              │
              ▼
       ┌──────────────────┐
       │ AWS AppSync      │
       │ (GraphQL/WS)     │
       └─────────┬────────┘
                 │
                 │ Real-time updates
                 ▼
       ┌──────────────────┐
       │ Angular Dashboard│
       │ (Browser)        │
       └──────────────────┘
```

## 🚀 Deployment Stages

### Stage 1: Development
- Local environment with mock data
- Angular dev server on port 4200
- Mock log generator for testing

### Stage 2: Testing
- LocalStack or AWS Kinesis sandbox
- Deploy Lambda functions
- Full data pipeline testing

### Stage 3: Staging
- Real AWS resources
- Same config as production
- Load testing and UAT

### Stage 4: Production
- CloudFront for CDN
- API Gateway with authentication
- Reserved capacity for Lambda/DynamoDB

## 📊 Configuration Files

### aws-config.json
Contains all AWS resource endpoints and credentials configuration.

### environment.ts / environment.prod.ts
Angular environment-specific settings.

### angular.json
Angular CLI build and serve configurations.

### package.json
Node.js dependencies and npm scripts.

## 🔐 Security Considerations

- [ ] Encrypt DynamoDB at rest
- [ ] Enable VPC endpoints for Lambda
- [ ] Use IAM roles with least privilege
- [ ] Enable CloudTrail for audit
- [ ] Configure API Gateway authentication
- [ ] Implement rate limiting
- [ ] Enable CORS properly
- [ ] Use secrets manager for API keys

## 📈 Performance Optimization

- DynamoDB on-demand for variable workloads
- S3 lifecycle policies for log archival
- CloudFront for static assets
- Lambda provisioned concurrency for baseline
- Connection pooling in Lambda

## 🧪 Testing Strategy

- Unit tests for Lambda functions
- Integration tests with LocalStack
- Load testing with k6 or Apache JMeter
- E2E tests for Angular components
- Manual testing with mock data

---

For more details, see README.md
