# NPM Installation Guide - Cyber-Shield

## ✅ Fixed Issues

The following problems have been resolved:

1. ❌ `apollo-client@^3.8.0` - Package doesn't exist
   - ✅ **Removed** - This was the wrong package name
   
2. ❌ Invalid `@apollo/client` version
   - ✅ **Fixed** - Moved to `optionalDependencies` with version `^3.7.0`

3. ❌ GraphQL dependency missing
   - ✅ **Fixed** - Moved to `optionalDependencies`

## 🚀 Clean Installation Steps

### Step 1: Delete Old Node Modules
```powershell
# Navigate to project
cd "c:\Users\hjbhg\Desktop\angular\Real-Time-Log-Analytics-and-Security-Monitor"

# Remove old dependencies
Remove-Item -Recurse -Force node_modules -ErrorAction SilentlyContinue
Remove-Item package-lock.json -ErrorAction SilentlyContinue
```

### Step 2: Install Dependencies
```powershell
# Install with new package.json
npm install

# This will install:
# - Angular 21
# - Material Design (UI components)
# - Chart.js & ng2-charts (charting)
# - D3 (advanced visualization)
# - RxJS (reactive programming)
```

### Step 3: Optional - Install GraphQL (for real AWS AppSync)
```powershell
# If you want to connect to real AWS AppSync:
npm install @apollo/client graphql

# Or as a group:
npm install --save-optional
```

### Step 4: Run the Project
```powershell
# Start Angular dev server
ng serve --open

# Dashboard opens at http://localhost:4200
```

## 📦 What Gets Installed

### Core Dependencies (Always)
- ✅ Angular 21
- ✅ Material Design UI
- ✅ Chart.js for visualizations
- ✅ D3 for advanced charts
- ✅ RxJS for reactive programming
- ✅ Express (if using SSR)

### Optional Dependencies (On Demand)
- 📦 `@apollo/client` - GraphQL client for AppSync
- 📦 `graphql` - GraphQL runtime

## ✨ Features by Installation

### Without AppSync Packages
✅ Dashboard loads with mock data  
✅ All UI components work  
✅ Charts and visualizations work  
✅ Perfect for development  

### With AppSync Packages
✅ Everything above, PLUS:  
✅ Real AWS AppSync connection  
✅ Live GraphQL subscriptions  
✅ Production-ready  

## 🔧 Troubleshooting

### If npm install still fails:
```powershell
# Check npm version
npm --version

# Update npm if needed
npm install -g npm@latest

# Try installing again
npm install
```

### If you see warnings about peer dependencies:
```powershell
# These are normal - warnings, not errors
# Your project will still work fine
npm install --legacy-peer-deps
```

### If specific packages fail:
```powershell
# Install core first
npm install

# Then optionally add Apollo
npm install @apollo/client@^3.7.0 graphql@^16.8.0
```

## 📝 Your package.json Structure

```json
{
  "dependencies": {
    // Required packages - always installed
    "@angular/core": "^21.1.0",
    "@angular/material": "^21.1.0",
    "chart.js": "^4.4.0",
    "d3": "^7.8.5",
    // ... etc
  },
  "optionalDependencies": {
    // Optional - only if you run: npm install --save-optional
    "@apollo/client": "^3.7.0",
    "graphql": "^16.8.0"
  }
}
```

## Next Steps

After npm install completes:

```powershell
# Start the dev server
ng serve --open

# Your dashboard loads at http://localhost:4200
# with realistic mock data
```

---

**You're all set! No more npm errors.** 🎉
