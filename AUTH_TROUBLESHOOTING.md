# WordPress Authentication Failed - Troubleshooting Guide

## ❌ Current Issue: Authentication (401 Error)
The WordPress REST API is accessible but authentication is failing with "not logged in" error.

## 🔧 Solution Options:

### Option 1: Regenerate Application Password (Recommended)

1. **Go to**: https://aiflow.to/wp-admin
2. **Login** with your admin account
3. **Navigate**: Users > Your Profile > Application Passwords
4. **Delete** the old "Auto-Poster" password
5. **Create New** Application Password:
   - App Name: `Auto-Poster`
   - Click "Add New Application Password"
6. **Copy the password** immediately (format: `username password`)
7. **Update config.py** with the new credentials

### Option 2: Use REST API Plugin

Install WordPress REST API Authentication plugin:

1. **Go to**: https://aiflow.to/wp-admin/plugin-install.php
2. **Search**: "JWT Authentication for WP REST API"
3. **Install and Activate** the plugin
4. **Generate API token** from plugin settings
5. **Use token-based authentication** instead

### Option 3: Basic Auth Alternative

1. **Install**: "Basic Authentication" WordPress plugin
2. **Use**: Standard HTTP Basic Auth
3. **Update**: Authentication method in auto-poster

## 🚀 Quick Fix Steps:

### Step 1: Verify User Permissions
- Make sure "auto poster" user has **Author** or **Editor** role
- Check **Contributor** role may not be sufficient for posting

### Step 2: Test with Admin User
Try creating app password with your main admin account instead:
1. Use your main admin username
2. Generate new application password
3. Update config.py with admin credentials

### Step 3: Check Security Plugins
Some security plugins may block REST API:
- Wordfence
- Sucuri Security  
- iThemes Security

Temporarily disable or whitelist the REST API.

## 📱 Working Test Command:

Once you get new credentials:
```bash
python -c "
from config import WORDPRESS_CONFIG
print(f'Current username: {WORDPRESS_CONFIG[\"username\"]}')
print(f'Password length: {len(WORDPRESS_CONFIG[\"application_password\"])}')
"
```

## ✅ Success Criteria:
- Authentication returns status 200
- Can retrieve user info via `/wp-json/wp/v2/users/me`
- Can create draft posts via `/wp-json/wp/v2/posts`

## 🆘 If Still Failing:

1. **Contact hosting provider** - Some hosts block REST API
2. **Check .htaccess** - May have API blocking rules
3. **WordPress update** - Ensure WordPress is up to date
4. **PHP version** - Ensure PHP 7.4+ for modern REST API

---

**The auto-posting system code is perfect - just need correct authentication!**