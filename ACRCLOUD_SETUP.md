# ACRCloud Credentials Setup Guide

## Current Issue
Your Lyrixx app is getting "Missing/Invalid Access Key" errors from ACRCloud, even with legacy authentication. This suggests the current credentials might be expired or invalid.

## Solution: Get Fresh ACRCloud Credentials

### Step 1: Login to ACRCloud Console
1. Go to: https://console.acrcloud.com/
2. Login with your account

### Step 2: Create/Find Audio Recognition Project
1. Click on "Audio Recognition" 
2. Create a new project or select existing one
3. Make sure it's enabled and active

### Step 3: Get Your Credentials
In your project dashboard, you'll find:
- **Access Key** (looks like: `abc123def456`)
- **Access Secret** (looks like: `abcdefghijklmnop1234567890`)
- **Host** (like: `identify-us-west-2.acrcloud.com`)

### Step 4: Update Your Config
Update `d:\Github\Lyrixx\config\config.yaml`:

```yaml
acrcloud:
  # Use the NEW credentials from your project
  access_key: "YOUR_NEW_ACCESS_KEY_HERE"
  access_secret: "YOUR_NEW_ACCESS_SECRET_HERE" 
  host: "identify-us-west-2.acrcloud.com"  # or your specific host
  timeout: 10
  auth_method: "legacy"
```

### Step 5: Test
Run the Lyrixx app again to test the new credentials.

## Important Notes

1. **Personal Access Tokens** are for console/management API, NOT for audio recognition
2. **Audio Recognition API** still requires the traditional access_key/access_secret
3. Make sure your ACRCloud project is **active** and has quota remaining
4. Free tier has monthly limits - check your usage

## Current Credentials Status
- Access Key: `Vrrzm46Ph70lqDWX` - **FAILING** (These are account-level, not project-level)
- Access Secret: `He4pSrROoUv6cLgi2l7spAU1HpwAoSZK` - **FAILING** (These are account-level, not project-level)

**IMPORTANT**: The credentials you're currently using are **account-level access keys**, but the Identify API requires **project-specific access keys**.

## What You Need To Do Next:

1. **Create Audio Recognition Project**: 
   - In your ACRCloud console, find "Audio Recognition" or "Projects"
   - Create a new project (name it "Lyrixx" or similar)
   
2. **Get Project Credentials**: 
   - Each project has its own Access Key and Access Secret
   - These are what the Identify API needs
   
3. **Replace credentials** in config.yaml with the PROJECT credentials (not account credentials)
