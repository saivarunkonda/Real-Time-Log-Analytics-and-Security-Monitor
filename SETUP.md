# Cyber-Shield Setup Instructions

## 🎯 Complete Setup Guide

This guide will walk you through setting up the Cyber-Shield project step-by-step.

---

## Prerequisites Check

Before starting, verify you have:

```powershell
# Check Node.js
node --version          # Should be 16+
npm --version          # Should be 8+

# Check Python
python --version       # Should be 3.8+

# Check Git
git --version         # Any recent version

# Optional: Check Docker
docker --version      # For containerized deployment
```

---

## Installation Method 1: Docker (Fastest - 2 minutes)

### Step 1: Install Docker
Download from https://www.docker.com/products/docker-desktop

### Step 2: Navigate to Project
```powershell
cd "c:\Users\hjbhg\Desktop\angular\Real-Time-Log-Analytics-and-Security-Monitor"
```

### Step 3: Start Services
```powershell
docker-compose up
```

### Step 4: Access Dashboard
Open browser: `http://localhost:4200`

**That's it!** Dashboard with mock data will load immediately.

---

## Installation Method 2: Manual Setup (Windows 10/11)

### Step 1: Install Node Dependencies

```powershell
# Navigate to project
cd "c:\Users\hjbhg\Desktop\angular\Real-Time-Log-Analytics-and-Security-Monitor"

# Install npm packages
npm install

# Install Angular Material and D3
npm install --save @angular/material @angular/cdk
npm install --save d3

# Install Apollo GraphQL client
npm install --save apollo-client @apollo/client graphql
```

### Step 2: Install Python Dependencies

```powershell
# Navigate to backend
cd backend

# Create virtual environment (optional)
python -m venv venv
venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt
```

### Step 3: Configure AWS (Optional - for real AWS)

```powershell
# Install AWS CLI if not already installed
pip install awscli

# Configure credentials
aws configure

# When prompted, enter:
# AWS Access Key ID: [your key from AWS IAM]
# AWS Secret Access Key: [your secret from AWS IAM]
# Default region: us-east-1
# Default output format: json

# Verify connection
aws sts get-caller-identity
```

### Step 4: Deploy AWS Infrastructure (Optional)

```powershell
# Navigate to project root
cd ..

# Create CloudFormation stack
aws cloudformation create-stack `
  --stack-name cyber-shield-stack `
  --template-body file://infrastructure/cloudformation.json `
  --region us-east-1 `
  --capabilities CAPABILITY_IAM

# Wait for creation (5-10 minutes)
aws cloudformation describe-stacks `
  --stack-name cyber-shield-stack `
  --region us-east-1
```

### Step 5: Run Development Servers

**Terminal 1 - Frontend:**
```powershell
ng serve --open
# Dashboard opens at http://localhost:4200
```

**Terminal 2 - Mock Log Generator:**
```powershell
cd backend/log-generator
python log_generator.py --mock --interval 0.5 --count 0
# Leave running for continuous log generation
```

**Terminal 3 (Optional) - Run Tests:**
```powershell
cd ..
python test.py
```

---

## Installation Method 3: Manual Setup (macOS/Linux)

### Step 1: Install Node Dependencies
```bash
cd ~/Downloads/angular/Real-Time-Log-Analytics-and-Security-Monitor
npm install
npm install --save @angular/material @angular/cdk d3 apollo-client @apollo/client graphql
```

### Step 2: Install Python Dependencies
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Step 3: Configure AWS
```bash
pip install awscli
aws configure
aws sts get-caller-identity
```

### Step 4: Deploy Infrastructure
```bash
cd ..
aws cloudformation create-stack \
  --stack-name cyber-shield-stack \
  --template-body file://infrastructure/cloudformation.json \
  --region us-east-1 \
  --capabilities CAPABILITY_IAM
```

### Step 5: Run Services
```bash
# Terminal 1
ng serve --open

# Terminal 2
cd backend/log-generator && python log_generator.py --mock

# Terminal 3 (optional)
python test.py
```

---

## Configuration

### Update AppSync Endpoint (for real AWS)

Edit `src/environments/environment.ts`:

```typescript
export const environment = {
  production: false,
  apiUrl: 'https://your-api-gateway-endpoint.execute-api.us-east-1.amazonaws.com/api',
  appSync: {
    endpoint: 'https://your-appsync-id.appsync-api.us-east-1.amazonaws.com/graphql',
    region: 'us-east-1',
    authenticationType: 'API_KEY',
    apiKey: 'your-appsync-api-key'
  }
};
```

### Update AWS Configuration

Edit `aws-config.json` with your AWS resource endpoints:

```json
{
  "appSync": {
    "endpoint": "https://YOUR-ID.appsync-api.us-east-1.amazonaws.com/graphql"
  },
  "kinesis": {
    "streamName": "cyber-shield-logs"
  }
}
```

---

## Testing the Setup

### Test 1: Log Generation
```powershell
python backend/log-generator/log_generator.py --mock --count 10
# Should print 10 log entries
```

### Test 2: Threat Detection
```powershell
python test.py
# Should test all components
```

### Test 3: Dashboard
```
1. Open http://localhost:4200
2. You should see:
   ✓ Dashboard header
   ✓ Metrics cards with numbers
   ✓ Charts containers
   ✓ Alerts panel
   ✓ Threats table
```

### Test 4: Run Full Stack
```powershell
# Terminal 1
docker-compose up

# Browser
http://localhost:4200
```

---

## Troubleshooting

### Port 4200 Already in Use
```powershell
# Find process using port 4200
netstat -ano | findstr :4200

# Kill process (replace XXXX with PID)
taskkill /PID XXXX /F

# Or use different port
ng serve --port 4201 --open
```

### npm install Fails
```powershell
# Clear npm cache
npm cache clean --force

# Delete node_modules
rm -r node_modules
rm package-lock.json

# Reinstall
npm install
```

### Python Package Issues
```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Reinstall packages
pip install --upgrade -r backend/requirements.txt
```

### AWS Credentials Not Found
```powershell
# Set environment variables
$env:AWS_ACCESS_KEY_ID = "your-key"
$env:AWS_SECRET_ACCESS_KEY = "your-secret"
$env:AWS_DEFAULT_REGION = "us-east-1"

# Or use AWS credentials file
# C:\Users\your-user\.aws\credentials
```

### Docker Compose Fails
```powershell
# Check Docker is running
docker --version

# Pull latest images
docker-compose pull

# Rebuild containers
docker-compose build --no-cache

# Start again
docker-compose up
```

---

## Verify Installation

After setup, you should have:

```
✅ Node modules installed
✅ Python dependencies installed
✅ AWS configured (if using real AWS)
✅ Angular dev server running (http://localhost:4200)
✅ Log generator running
✅ Dashboard displaying metrics
✅ No console errors
```

---

## Next Steps

1. **Explore the Dashboard**
   - Click different tabs
   - Review metrics and alerts
   - Test the download report button

2. **Customize Threat Rules**
   - Edit `backend/lambda/security-analyzer/handler.py`
   - Add your own detection logic

3. **Generate Custom Logs**
   ```powershell
   python backend/log-generator/log_generator.py --help
   ```

4. **Deploy to AWS**
   ```bash
   bash deploy.sh
   ```

5. **Read Full Documentation**
   - README.md - Architecture overview
   - QUICKSTART.md - Quick reference
   - STRUCTURE.md - Project organization

---

## Support Commands

```powershell
# Check everything is running
ng serve --version
python --version
aws --version
docker --version

# View running processes
Get-Process node
Get-Process python

# Check ports
netstat -ano | findstr :4200
netstat -ano | findstr :3000

# View error logs
# Angular: Browser DevTools F12
# Python: Look at terminal output
# AWS: CloudWatch Logs console
```

---

## Common Issues Checklist

- [ ] Node.js version 16+?
- [ ] Python 3.8+?
- [ ] Port 4200 available?
- [ ] npm packages installed?
- [ ] Python dependencies installed?
- [ ] AWS credentials configured (if needed)?
- [ ] Docker running (if using docker-compose)?
- [ ] No firewall blocking localhost?

---

## Getting Help

1. **Check QUICKSTART.md** - Quick answers to common questions
2. **Review README.md** - Detailed architecture and guide
3. **Look at STRUCTURE.md** - File organization reference
4. **Read code comments** - Detailed in component files
5. **AWS Documentation** - https://docs.aws.amazon.com/

---

## Success Indicators

✅ You'll know it's working when:
- [ ] Terminal opens without errors
- [ ] `ng serve` completes successfully
- [ ] Dashboard loads at localhost:4200
- [ ] You can see metrics on the page
- [ ] Log generator is printing logs
- [ ] Browser console has no major errors
- [ ] You can interact with buttons and see alerts

---

**🎉 You're all set! Start exploring the dashboard!**
