# 🚀 Quick Deploy Checklist

## ✅ Pre-Deployment (Complete)
- [x] Fixed frontend API calls to use `VITE_API_URL`
- [x] Added whitenoise for static file serving
- [x] Configured `STATIC_ROOT` in Django settings
- [x] Updated build commands to run `collectstatic`
- [x] Added whitenoise to requirements.txt
- [x] Updated both render.yaml and render-free.yaml

## 📋 Deploy Steps (Do These Now)

### 1. Push to GitHub
```bash
git add .
git commit -m "Configure for Render deployment"
git push origin main
```

### 2. Create PostgreSQL Database (Free Option)
**Option A: Neon (100% Free)**
1. Go to https://neon.tech
2. Sign up/login
3. Create new project
4. Copy connection string (looks like: `postgresql://user:pass@ep-xxx.us-east-2.aws.neon.tech/neondb`)

**Option B: Render PostgreSQL ($7/month)**
- Skip this step, Render will create it automatically

### 3. Deploy to Render
1. Go to https://dashboard.render.com
2. Click **"New +"** → **"Blueprint"**
3. Connect GitHub and select your repository
4. Choose the blueprint file:
   - `render-free.yaml` (for free tier with Neon DB)
   - `render.yaml` (for paid tier with Render DB)
5. Click **"Apply"**

### 4. Configure Environment Variables

After initial deployment, set these for **Backend API** (`luma-gatherings-api`):

**Required:**
- `DATABASE_URL`: Your Neon connection string (if using free tier)
- `FRONTEND_ORIGIN`: Wait for frontend URL, then set it (e.g., `https://luma-gatherings-web.onrender.com`)
- `DEFAULT_FROM_EMAIL`: `Luma Gatherings <noreply@yourdomain.com>`

**Optional (for email to work):**
- `RESEND_API_KEY`: Get from https://resend.com (free tier: 100 emails/day)

Configure for **Frontend** (`luma-gatherings-web`):

**Required:**
- `VITE_API_URL`: Backend URL (e.g., `https://luma-gatherings-api.onrender.com`)

### 5. Redeploy Both Services
After setting variables:
1. Go to `luma-gatherings-api` → Manual Deploy → Deploy latest commit
2. Go to `luma-gatherings-web` → Manual Deploy → Deploy latest commit

### 6. Create Admin User
1. Go to `luma-gatherings-api` service
2. Click **"Shell"** tab
3. Run:
```bash
python manage.py createsuperuser
```
4. Enter username, email, password

### 7. Test Your Deployment
- ✅ Visit frontend URL
- ✅ Test inquiry form
- ✅ Check admin panel: `https://your-api-url.onrender.com/admin`
- ✅ Login and add WebsiteText entries if needed

## 🔗 URLs After Deployment

- **Frontend**: `https://luma-gatherings-web.onrender.com`
- **Backend API**: `https://luma-gatherings-api.onrender.com`
- **Admin Panel**: `https://luma-gatherings-api.onrender.com/admin`

## 💡 Important Notes

1. **Free Tier Limitations:**
   - Services spin down after 15 minutes of inactivity
   - First request after spin-down takes ~30 seconds
   - 750 hours/month free (enough for one service 24/7)

2. **Build Time Variables:**
   - `VITE_API_URL` is baked into the frontend build
   - Must redeploy frontend after changing this variable

3. **Email on Free Tier:**
   - Render blocks SMTP ports 465/587
   - Must use HTTP email API (Resend recommended)

## 🐛 Troubleshooting

**"Failed to fetch" errors:**
- Check `VITE_API_URL` is set correctly
- Redeploy frontend after changing variable
- Verify `FRONTEND_ORIGIN` matches frontend URL exactly

**500 errors on backend:**
- Check Render logs
- Verify `DATABASE_URL` is correct
- Check migrations ran in build logs

**Emails not sending:**
- Set `RESEND_API_KEY` in backend
- Verify sender email in Resend dashboard
- Check backend logs for errors

## 📊 Cost Summary

**Free Setup (Neon + Render Free):**
- Backend: Free (spins down after 15min)
- Frontend: Free
- Database: Free (Neon 512MB)
- Email: Free (Resend 100/day)
- **Total: $0/month** ✨

**Paid Setup (Render):**
- Backend: $7/month
- Frontend: Free
- Database: $7/month
- **Total: $14/month**

## 🎉 You're Done!

Once deployed, your event management platform is live and ready to accept inquiries and bookings!
