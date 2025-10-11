# 🚀 DEPLOY NOW - 5 Minute Guide

## ⚡ Fastest Way to Host Your Pitch (FREE)

### Option 1: GitHub Pages (RECOMMENDED - 2 Minutes)

**Perfect for pitch website - No credit card needed!**

#### Step 1: Push to GitHub
```bash
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"

# If you haven't pushed yet:
git add .
git commit -m "Ready to deploy"
git push origin main
```

#### Step 2: Enable GitHub Pages
1. Go to: https://github.com/YOUR_USERNAME/DoctorAI/settings/pages
2. Under "Source", select: **main** branch
3. Click **Save**
4. Wait 30 seconds

#### Step 3: Your Pitch is LIVE!
```
https://YOUR_USERNAME.github.io/DoctorAI/pitch_website.html
```

**Done! Share this link with investors!**

---

### Option 2: Render.com (For Full API - 5 Minutes)

**Deploy both API and pitch website - FREE tier!**

#### Step 1: Create Account
- Go to: https://render.com
- Click "Get Started" → Sign up with GitHub

#### Step 2: Deploy API
1. Click **"New +"** → **"Web Service"**
2. Click **"Connect GitHub"** → Select your **DoctorAI** repo
3. Fill in:
   - **Name:** `datadoctor-api`
   - **Environment:** Python 3
   - **Build Command:** `pip install fastapi uvicorn pydantic pydantic-settings python-multipart click pandas python-dotenv rapidfuzz`
   - **Start Command:** `python start_server.py`
4. Click **"Create Web Service"**

#### Step 3: Set Environment Variables
1. Click on your service → **"Environment"** tab
2. Add these variables:
   - `MASTER_API_KEY` = `dd_cY5MKqg40fs_IySJTQRwpQ6brCwSwOpbZADS6apCNyI`
   - `REQUIRE_API_KEY` = `false`
   - `RATE_LIMIT_ENABLED` = `false`
   - `PORT` = `8000`

#### Step 4: Wait for Deploy (2-3 minutes)
Watch the logs. When you see "Application startup complete", you're done!

#### Step 5: Get Your URL
Your API is live at:
```
https://datadoctor-api.onrender.com
https://datadoctor-api.onrender.com/docs
```

#### Step 6: Deploy Pitch Website
1. Click **"New +"** → **"Static Site"**
2. Connect same GitHub repo
3. **Publish directory:** `.`
4. Click **"Create Static Site"**

Your pitch is live at:
```
https://datadoctor-pitch.onrender.com
```

#### Step 7: Update Pitch Website (Important!)
Edit `pitch_website.html` and replace:

```javascript
// Find this (around line 420):
fetch('http://localhost:8000/health')

// Replace with:
fetch('https://datadoctor-api.onrender.com/health')
```

```html
<!-- Find all instances of: -->
http://localhost:8000

<!-- Replace with: -->
https://datadoctor-api.onrender.com
```

Then commit and push:
```bash
git add pitch_website.html
git commit -m "Update API URL"
git push
```

**Render will auto-deploy in 30 seconds!**

---

### Option 3: One-Command Deploy with Vercel

**Super fast for pitch website!**

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy (run in your project folder)
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"
vercel

# Follow prompts:
# - Set up and deploy? Y
# - Link to existing project? N
# - What's your project's name? datadoctor
# - In which directory is your code located? ./
# - Want to override settings? N

# Done! Your URL:
# https://datadoctor.vercel.app/pitch_website.html
```

---

## 🎯 RECOMMENDED: Quick Start

**For showing to investors TODAY:**

1. **Deploy pitch website to GitHub Pages** (2 min)
   - Free, reliable, professional URL
   - https://yourusername.github.io/DoctorAI/pitch_website.html

2. **Keep API local for now** (already running!)
   - Show live demo on your laptop
   - Deploy API later when you have paying customers

**For serious demos/beta:**

1. **Deploy everything to Render.com** (5 min)
   - API: https://datadoctor-api.onrender.com
   - Pitch: https://datadoctor-pitch.onrender.com
   - Both FREE tier, auto-deploy on git push

---

## 📋 Pre-Deploy Checklist

Before deploying:

- [x] API is working locally ✅ (already done!)
- [x] Pitch website looks good ✅ (already done!)
- [ ] Update contact email in pitch_website.html (line ~500)
- [ ] Update company name if needed
- [ ] Add your GitHub username to URLs
- [ ] Test all links in pitch website

---

## 🎬 After Deployment

### Share These Links:

**Pitch Website (for investors/clients):**
```
https://YOUR_USERNAME.github.io/DoctorAI/pitch_website.html
```

**API Documentation (for developers):**
```
https://datadoctor-api.onrender.com/docs
```

**API Health Check (show it works):**
```
https://datadoctor-api.onrender.com/health
```

### Update Your Materials:

1. **LinkedIn Post:**
   > "Excited to launch DataDoctor.AI! 🚀
   >
   > An AI-powered API that cleans and deduplicates CRM data in seconds.
   >
   > Try the live demo: [your-pitch-url]
   > API docs: [your-api-url]/docs
   >
   > #AI #CRM #DataQuality #SaaS"

2. **Email Signature:**
   ```
   [Your Name]
   Founder, DataDoctor.AI
   AI-Powered CRM Data Cleaning
   Demo: [pitch-url] | API: [api-url]
   ```

3. **Business Card:**
   ```
   DataDoctor.AI
   Try Live Demo: [short-link]
   ```

---

## 🔧 Troubleshooting

### GitHub Pages not showing?
- Wait 1-2 minutes after enabling
- Check repo is public (Settings → Danger Zone)
- Try: https://yourusername.github.io/DoctorAI/pitch_website.html

### Render build failing?
- Check logs for errors
- Simplify requirements.txt (remove annoy, sentence-transformers)
- Ensure Python 3.10 selected

### Pitch website can't connect to API?
- Update all `localhost:8000` to your Render URL
- Check CORS settings
- Test API health endpoint directly

---

## 💡 Pro Tips

**Custom Domain (Optional):**
- Buy domain: www.datadoctor.ai ($12/year)
- Point to GitHub Pages or Render
- Looks more professional for pitches

**Auto-Deploy:**
- Every git push auto-deploys to Render/Vercel
- No manual deployment needed!
- Perfect for rapid iteration

**Analytics (Optional):**
- Add Google Analytics to track visitors
- See which features investors look at
- Optimize your pitch based on data

---

## ✅ Done?

After deploying, you should have:

- ✅ Public URL for pitch website
- ✅ Live API with documentation
- ✅ Professional links to share
- ✅ Auto-deploy on every update

**Next:** Share your links and start pitching! 🎉

---

## 🆘 Need Help?

**Quick Deploy Issues?**
- Check: `DEPLOYMENT_GUIDE.md` (detailed guide)
- GitHub: https://pages.github.com
- Render: https://render.com/docs/deploy-fastapi

**Still stuck?**
- Open `DEPLOYMENT_GUIDE.md` for step-by-step instructions
- Check platform status pages
- Review deployment logs for errors

---

**Time to deploy:** 2-5 minutes
**Cost:** $0 (FREE tier)
**Result:** Professional hosting ready for pitches! 🚀
