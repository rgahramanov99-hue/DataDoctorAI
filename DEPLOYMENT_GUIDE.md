# 🚀 Deployment Guide - Host Your Pitch Server

## Quick Deploy Options

### 🎯 EASIEST & FASTEST: GitHub Pages (2 minutes!)

**Perfect for:** Pitch website (static HTML)
**Cost:** FREE forever
**Time:** 2 minutes
**URL:** https://yourusername.github.io/DoctorAI

#### Steps:

1. **Push to GitHub:**
```bash
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"
git add .
git commit -m "Ready for deployment"
git push origin main
```

2. **Enable GitHub Pages:**
   - Go to: https://github.com/yourusername/DoctorAI/settings/pages
   - Source: Deploy from branch
   - Branch: main
   - Folder: / (root)
   - Click "Save"

3. **Done!** Your pitch site will be live at:
   ```
   https://yourusername.github.io/DoctorAI/pitch_website.html
   ```

4. **Update the pitch website:**
   - Edit `pitch_website.html`
   - Change `http://localhost:8000` to your API URL (see API hosting below)
   - Commit and push

---

### 🚀 RECOMMENDED: Render.com (Free API + Website)

**Perfect for:** Complete deployment (API + Website)
**Cost:** FREE tier (500 hours/month)
**Time:** 5 minutes
**URL:** https://datadoctor-api.onrender.com

#### Steps:

1. **Create account:**
   - Go to: https://render.com
   - Sign up with GitHub

2. **Deploy from GitHub:**
   - Click "New +" → "Web Service"
   - Connect your GitHub repo: DoctorAI
   - Name: `datadoctor-api`
   - Environment: Python 3
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python start_server.py`
   - Click "Create Web Service"

3. **Set Environment Variables:**
   - Go to Environment tab
   - Add:
     - `MASTER_API_KEY` = `dd_your_secure_key`
     - `REQUIRE_API_KEY` = `false`
     - `RATE_LIMIT_ENABLED` = `false`

4. **Done!** API will be live at:
   ```
   https://datadoctor-api.onrender.com
   https://datadoctor-api.onrender.com/docs
   ```

5. **Deploy Pitch Website:**
   - Click "New +" → "Static Site"
   - Same GitHub repo
   - Publish directory: `.`
   - Build command: `echo "No build"`
   - Done! Live at: `https://datadoctor-pitch.onrender.com`

6. **Update pitch website:**
   - Edit `pitch_website.html`
   - Replace `http://localhost:8000` with `https://datadoctor-api.onrender.com`
   - Commit and push (auto-deploys!)

---

### ⚡ FASTEST: Vercel (Best for Pitch Website)

**Perfect for:** Lightning-fast pitch website
**Cost:** FREE
**Time:** 1 minute
**URL:** https://datadoctor.vercel.app

#### Steps:

1. **Install Vercel CLI:**
```bash
npm install -g vercel
```

2. **Deploy:**
```bash
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"
vercel
```

3. **Follow prompts:**
   - Link to existing project? N
   - Project name: datadoctor
   - Deploy? Y

4. **Done!** Live at: `https://datadoctor.vercel.app`

Or use Vercel Dashboard:
- Go to: https://vercel.com
- Import GitHub repo
- Auto-deploy on every push!

---

### 🌐 PROFESSIONAL: Railway.app (API + Database)

**Perfect for:** Production-ready deployment with database
**Cost:** FREE $5/month credit
**Time:** 5 minutes
**URL:** https://datadoctor.up.railway.app

#### Steps:

1. **Create account:**
   - Go to: https://railway.app
   - Sign up with GitHub

2. **Deploy:**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose DoctorAI
   - Click "Deploy"

3. **Add Environment Variables:**
   - Click on service
   - Variables tab
   - Add:
     - `MASTER_API_KEY` = `dd_your_secure_key`
     - `PORT` = `8000`

4. **Generate Domain:**
   - Settings → Networking
   - Generate Domain
   - Done! Live at: `https://datadoctor.up.railway.app`

---

### 🐳 ADVANCED: Heroku (Traditional Cloud)

**Perfect for:** Enterprise deployment
**Cost:** $7/month (Eco dyno)
**Time:** 10 minutes

#### Steps:

1. **Install Heroku CLI:**
```bash
# Download from: https://devcenter.heroku.com/articles/heroku-cli
```

2. **Login:**
```bash
heroku login
```

3. **Create app:**
```bash
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"
heroku create datadoctor-api
```

4. **Add Procfile:**
```bash
echo "web: python start_server.py" > Procfile
```

5. **Deploy:**
```bash
git add .
git commit -m "Deploy to Heroku"
git push heroku main
```

6. **Set environment variables:**
```bash
heroku config:set MASTER_API_KEY=dd_your_secure_key
heroku config:set REQUIRE_API_KEY=false
```

7. **Done!** Live at: `https://datadoctor-api.herokuapp.com`

---

## 🎯 RECOMMENDED SETUP

### For Quick Demo/Pitch:

**Pitch Website:** GitHub Pages (free, fast)
```
https://yourusername.github.io/DoctorAI/pitch_website.html
```

**API Backend:** Render.com (free, reliable)
```
https://datadoctor-api.onrender.com
```

### Total Time: 5 minutes
### Total Cost: $0

---

## 📝 Step-by-Step: Complete Deployment

### 1️⃣ Push to GitHub (if not already)

```bash
cd "C:\Users\HP\OneDrive\Documents\GitHub\DoctorAI"

# Initialize git (if needed)
git init
git add .
git commit -m "Initial commit - DataDoctor.AI"

# Create repo on GitHub, then:
git remote add origin https://github.com/yourusername/DoctorAI.git
git branch -M main
git push -u origin main
```

### 2️⃣ Deploy API to Render.com

1. Go to https://render.com
2. Click "New +" → "Web Service"
3. Connect GitHub repo
4. Settings:
   - Name: `datadoctor-api`
   - Environment: Python 3
   - Build: `pip install -r requirements.txt`
   - Start: `python start_server.py`
5. Add env vars (see above)
6. Deploy!

**Result:** https://datadoctor-api.onrender.com

### 3️⃣ Deploy Pitch to GitHub Pages

1. Go to repo settings: https://github.com/yourusername/DoctorAI/settings/pages
2. Source: Deploy from branch
3. Branch: main, Folder: / (root)
4. Save

**Result:** https://yourusername.github.io/DoctorAI/pitch_website.html

### 4️⃣ Update API URL in Pitch Website

Edit `pitch_website.html`, find and replace:
```javascript
// OLD:
fetch('http://localhost:8000/health')

// NEW:
fetch('https://datadoctor-api.onrender.com/health')
```

Also update all links:
```html
<!-- OLD: -->
<a href="http://localhost:8000/docs">Try API Now</a>

<!-- NEW: -->
<a href="https://datadoctor-api.onrender.com/docs">Try API Now</a>
```

Commit and push:
```bash
git add pitch_website.html
git commit -m "Update API URL for production"
git push
```

### 5️⃣ Share Your Links!

**Pitch Website:**
```
https://yourusername.github.io/DoctorAI/pitch_website.html
```

**API Documentation:**
```
https://datadoctor-api.onrender.com/docs
```

**API Health:**
```
https://datadoctor-api.onrender.com/health
```

---

## 🎨 Custom Domain (Optional)

### Add Your Own Domain

**For GitHub Pages:**
1. Buy domain (Namecheap, GoDaddy, etc.)
2. Add CNAME record: `www.datadoctor.ai` → `yourusername.github.io`
3. Add A records: `@` → GitHub Pages IPs:
   - 185.199.108.153
   - 185.199.109.153
   - 185.199.110.153
   - 185.199.111.153
4. In GitHub repo settings → Pages → Custom domain → `www.datadoctor.ai`

**For Render.com:**
1. Go to service → Settings → Custom Domains
2. Add domain: `api.datadoctor.ai`
3. Add CNAME record in DNS: `api` → `datadoctor-api.onrender.com`

---

## 🔒 Production Checklist

Before sharing publicly:

- [ ] Set strong `MASTER_API_KEY`
- [ ] Enable authentication: `REQUIRE_API_KEY=true`
- [ ] Enable rate limiting: `RATE_LIMIT_ENABLED=true`
- [ ] Add HTTPS (automatic on all platforms)
- [ ] Set up monitoring (Render/Railway provide this)
- [ ] Configure CORS for your domain
- [ ] Add error tracking (Sentry, etc.)
- [ ] Set up backups
- [ ] Update contact info in pitch website
- [ ] Test all endpoints

---

## 💰 Cost Comparison

| Platform | Free Tier | Paid Tier | Best For |
|----------|-----------|-----------|----------|
| **GitHub Pages** | ✅ Unlimited | N/A | Static sites |
| **Render.com** | ✅ 500 hrs/mo | $7/mo | APIs + Sites |
| **Vercel** | ✅ Unlimited | $20/mo | Frontend |
| **Railway** | ✅ $5 credit | $5/mo | Full-stack |
| **Heroku** | ❌ None | $7/mo | Traditional |

**Recommendation:** Start with GitHub Pages (pitch) + Render.com (API) = $0

---

## 🚀 Quick Deploy Commands

### Deploy to Render (One Command):
```bash
# Install Render CLI
npm install -g @render/cli

# Deploy
render deploy
```

### Deploy to Vercel (One Command):
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
vercel --prod
```

### Deploy to Netlify (One Command):
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Deploy
netlify deploy --prod
```

---

## 📞 Need Help?

**Platform Documentation:**
- GitHub Pages: https://pages.github.com
- Render.com: https://render.com/docs
- Vercel: https://vercel.com/docs
- Railway: https://docs.railway.app
- Netlify: https://docs.netlify.com

**Common Issues:**

**Q: API not starting on Render?**
A: Check logs, ensure Python 3.10+ selected

**Q: Pitch website shows "can't connect"?**
A: Update API URL from localhost to production URL

**Q: CORS errors?**
A: Set `CORS_ORIGINS` env var to your pitch website URL

**Q: Build failing?**
A: Check `requirements.txt`, remove `annoy` and `sentence-transformers` if causing issues

---

## ✅ Next Steps

1. Choose deployment platform (recommend: GitHub Pages + Render)
2. Follow steps above
3. Test deployed site
4. Share links with investors!

**You'll have:**
- ✅ Public pitch website
- ✅ Live API with documentation
- ✅ Professional URLs to share
- ✅ Auto-deploy on every update
- ✅ Free hosting (or very cheap)

**Happy deploying! 🚀**
