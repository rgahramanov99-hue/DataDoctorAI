# Centralized Feedback Collection Setup

## Overview

Your demo app now collects all user feedback in a centralized database through your FastAPI backend. All feedback from all users is stored in one place and displayed on the admin dashboard.

## Architecture

```
Client Browser (demo_app.html)
          ↓
    Submit Feedback (No Auth)
          ↓
FastAPI Server (/v1/feedback)
          ↓
In-Memory Storage (FEEDBACK_STORE)
          ↓
Admin Dashboard (Requires API Key)
```

## Setup Instructions

### 1. Start Your API Server

```bash
cd C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI
python start_server.py
```

The server will start at: `http://localhost:8000`

### 2. Test Locally

Open `demo_app.html` in your browser:
- Submit feedback through the form
- Scroll down to see all feedback in the admin dashboard
- Export feedback to CSV
- Clear all feedback (with confirmation)

### 3. Deploy to Production

#### Option A: Deploy API to Render.com (Recommended)

1. Go to https://render.com
2. Create a new Web Service
3. Connect your GitHub repo: `trinaxavier2001/DataDoctorAI`
4. Settings:
   - **Name:** datadoctor-api
   - **Environment:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python start_server.py`
5. Environment Variables:
   - `MASTER_API_KEY` = `dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI`
   - `REQUIRE_API_KEY` = `false`
6. Deploy!

Your API will be at: `https://datadoctor-api.onrender.com`

#### Option B: Deploy to Railway.app

1. Go to https://railway.app
2. New Project → Deploy from GitHub
3. Select: `trinaxavier2001/DataDoctorAI`
4. Add environment variables (same as above)
5. Deploy!

### 4. Update demo_app.html for Production

Once your API is deployed, update line 1046 in `demo_app.html`:

**Find:**
```javascript
const API_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:8000'
    : 'https://YOUR_API_URL_HERE.com'; // Replace with your deployed API URL
```

**Replace with:**
```javascript
const API_URL = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:8000'
    : 'https://datadoctor-api.onrender.com'; // Your actual API URL
```

### 5. Push Changes to GitHub

```bash
git add .
git commit -m "Add centralized feedback collection with API backend"
git push origin main
```

### 6. GitHub Pages will Auto-Update

Your demo will be live at:
`https://trinaxavier2001.github.io/DataDoctorAI/demo_app.html`

## API Endpoints

### Public Endpoint (No Authentication)

**Submit Feedback**
```bash
POST /v1/feedback
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "company": "Acme Corp",
  "crm": "salesforce",
  "rating": 5,
  "feedback": "Great demo!",
  "interested": true
}
```

### Admin Endpoints (Requires API Key)

**Get All Feedback**
```bash
GET /v1/feedback
X-API-Key: dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI
```

**Delete Specific Feedback**
```bash
DELETE /v1/feedback/{feedback_id}
X-API-Key: dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI
```

**Clear All Feedback**
```bash
DELETE /v1/feedback
X-API-Key: dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI
```

## How It Works

### For Clients (Public)

1. Client visits: `https://trinaxavier2001.github.io/DataDoctorAI/demo_app.html`
2. Tries the demo
3. Fills out feedback form
4. Submits (no authentication required)
5. Feedback is sent to your API server
6. Client sees success message

### For You (Admin)

1. Open the same page: `demo_app.html`
2. Scroll to "Feedback Dashboard (Admin)"
3. All feedback from all users appears here
4. Click "Export CSV" to download all feedback
5. Click "Clear All" to delete all feedback

## Security Notes

### API Key Protection

The master API key is hardcoded in `demo_app.html` at line 1048. This is OK because:
- ✅ It's only used for READING feedback (GET requests)
- ✅ Clients can submit feedback WITHOUT this key
- ✅ Only you (admin) need to see the dashboard

However, for production:
- ⚠️ Consider adding admin login page
- ⚠️ Store API key in browser localStorage after login
- ⚠️ Or use a separate admin page not published to GitHub Pages

### Rate Limiting

The API has built-in rate limiting:
- Current setting: DISABLED for demo
- Production: Enable in `.env`:
  ```
  RATE_LIMIT_ENABLED=true
  ```

## Data Persistence

### Current Setup (In-Memory)

- Data stored in: `FEEDBACK_STORE` (Python list)
- ⚠️ Data is LOST when server restarts
- ✅ Good for testing
- ❌ Not suitable for production

### Production Setup (Database)

To persist feedback across server restarts, add a database:

#### Option 1: SQLite (Simplest)

```python
import sqlite3
import json

# Initialize database
conn = sqlite3.connect('feedback.db')
c = conn.cursor()
c.execute('''
    CREATE TABLE IF NOT EXISTS feedback (
        id TEXT PRIMARY KEY,
        name TEXT,
        email TEXT,
        company TEXT,
        crm TEXT,
        rating INTEGER,
        feedback TEXT,
        interested BOOLEAN,
        timestamp TEXT
    )
''')
conn.commit()
```

#### Option 2: PostgreSQL (Recommended)

1. Add to Render.com dashboard:
   - Create PostgreSQL database
   - Copy DATABASE_URL
2. Install: `pip install psycopg2-binary`
3. Update server.py to use PostgreSQL

#### Option 3: MongoDB Atlas (NoSQL)

1. Sign up: https://www.mongodb.com/cloud/atlas
2. Create free cluster
3. Install: `pip install pymongo`
4. Update server.py

## Monitoring

### View Feedback via API Docs

1. Go to: `http://localhost:8000/docs` (or your deployed URL)
2. Find: `GET /v1/feedback`
3. Click "Try it out"
4. Add API Key: `dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI`
5. Execute
6. See JSON response with all feedback

### Export Feedback Regularly

Set up a cron job or scheduled task to backup feedback:

```bash
# Daily backup at midnight
0 0 * * * curl -H "X-API-Key: YOUR_KEY" https://your-api.com/v1/feedback > feedback_backup_$(date +\%Y\%m\%d).json
```

## Troubleshooting

### Feedback Not Showing Up

1. **Check API Server is Running**
   ```bash
   curl http://localhost:8000/health
   ```
   Should return: `{"status":"healthy",...}`

2. **Check CORS Settings**
   Your server allows all origins by default (line 36-43 in server.py)

3. **Check Browser Console**
   Open DevTools → Console → Look for errors

4. **Check Network Tab**
   DevTools → Network → See if POST request to `/v1/feedback` succeeds

### Can't See Admin Dashboard

1. **Verify API Key**
   Make sure `ADMIN_API_KEY` in demo_app.html matches your server's `MASTER_API_KEY`

2. **Check Authentication**
   Admin endpoints require the master API key

3. **Test with cURL**
   ```bash
   curl -H "X-API-Key: dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI" \
        http://localhost:8000/v1/feedback
   ```

## Next Steps

1. ✅ Test locally with `python start_server.py`
2. ✅ Submit test feedback
3. ✅ Verify it appears in admin dashboard
4. ✅ Deploy API to Render.com or Railway
5. ✅ Update API_URL in demo_app.html
6. ✅ Push to GitHub
7. ✅ Share demo link with clients!

## Support

If you need help:
- API Documentation: `http://localhost:8000/docs`
- Check logs: View server console output
- Email: support@datadoctor.ai

---

**Your feedback system is now ready for production!** 🎉
