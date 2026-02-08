#!/bin/bash

# Cyber-Shield Deployment Script
# Deploys all components to AWS

set -e

echo "🛡️  Cyber-Shield Deployment Script"
echo "===================================="

# Configuration
STACK_NAME="cyber-shield"
REGION="us-east-1"
LAMBDA_ROLE_ARN=""
BUCKET_NAME="cyber-shield-reports"

# 1. Create S3 bucket for reports
echo "1️⃣  Creating S3 bucket for reports..."
aws s3 mb s3://$BUCKET_NAME --region $REGION 2>/dev/null || echo "Bucket already exists"

# 2. Deploy CloudFormation stack
echo "2️⃣  Deploying CloudFormation stack..."
aws cloudformation create-stack \
  --stack-name $STACK_NAME \
  --template-body file://infrastructure/cloudformation.json \
  --region $REGION \
  --capabilities CAPABILITY_IAM \
  --on-failure DELETE || echo "Stack already exists, updating..."

aws cloudformation wait stack-create-complete \
  --stack-name $STACK_NAME \
  --region $REGION

echo "✅ Stack deployed successfully"

# 3. Package Lambda functions
echo "3️⃣  Packaging Lambda functions..."

# Security Analyzer
cd backend/lambda/security-analyzer
zip -r function.zip handler.py
aws lambda create-function \
  --function-name security-analyzer \
  --runtime python3.9 \
  --role $LAMBDA_ROLE_ARN \
  --handler handler.lambda_handler \
  --zip-file fileb://function.zip \
  --timeout 60 \
  --memory-size 512 \
  --region $REGION || aws lambda update-function-code \
    --function-name security-analyzer \
    --zip-file fileb://function.zip \
    --region $REGION

# PDF Generator
cd ../../pdf-generator
zip -r function.zip handler.py
aws lambda create-function \
  --function-name pdf-generator \
  --runtime python3.9 \
  --role $LAMBDA_ROLE_ARN \
  --handler handler.lambda_handler \
  --zip-file fileb://function.zip \
  --timeout 300 \
  --memory-size 1024 \
  --region $REGION || aws lambda update-function-code \
    --function-name pdf-generator \
    --zip-file fileb://function.zip \
    --region $REGION

echo "✅ Lambda functions deployed"

# 4. Build Angular app
echo "4️⃣  Building Angular application..."
cd ../../../
ng build --prod --optimization

echo "✅ Angular app built successfully"

# 5. Deploy to S3 + CloudFront
echo "5️⃣  Deploying frontend to S3..."
aws s3 sync dist/ s3://cyber-shield-frontend/ --region $REGION --delete

echo "✅ Frontend deployed successfully"

echo ""
echo "🎉 Deployment Complete!"
echo ""
echo "Dashboard URL: https://your-cloudfront-domain.cloudfront.net"
echo "API Gateway: https://your-api-gateway.execute-api.us-east-1.amazonaws.com"
echo ""
