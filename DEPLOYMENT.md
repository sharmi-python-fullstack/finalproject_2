# Deployment Guide for Luma Gatherings

## Quick Deploy to Render (Free Tier)

### Prerequisites
1. GitHub account with this repository pushed
2. Render account (free at render.com)
3. Neon PostgreSQL free database (neon.tech) OR use Render's paid PostgreSQL

### Step 1: Create PostgreSQL Database (if using free tier)
If you want a completely free deployment:
1. Go to https://neon.tech and create a free account
2. Create a new project/database
3. Copy the connection string (starts with `postgresql://`)

**OR** use Render's PostgreSQL (requires paid plan):
- Skip to Step 2 and use `render.yaml` instead of `render-free.yaml`

### Step 2: Deploy to Render

#### Option A: Using Render Dashboard (Recommended)

1. **Connect your GitHub repository to Render:**
   - Go to https://dashboard.render.com
   - Click "New +" → "Blueprint"
   - Connect your GitHub account and select this repository
   - Choose `render-free.yaml` (for free tier with external DB) or `render.yaml` (for paid tier with Render DB)

2. **Set Environment Variables:**
   After the initial deployment, go to each service and set these variables:

   **For `luma-gatherings-api` (Backend):**
   - `DATABASE_URL`: Your Neon PostgreSQL connection string (or auto-set if using Render DB)
   - `FRONTEND_ORIGIN`: The URL of your frontend (e.g., `https://luma-gatherings-web.onrender.com`)
   - `DEFAULT_FROM_EMAIL`: Your sender email (e.g., `Luma Gatherings <noreply@yourdomain.com>`)
   - `RESEND_API_KEY`: (Optional) Get from resend.com for email functionality
   
   **For `luma-gatherings-web` (Frontend):**
   - `VITE_API_URL`: The URL of your backend API (e.g., `https://luma-gatherings-api.onrender.com`)

3. **Trigger Redeploy:**
   - After setting variables, click "Manual Deploy" → "Deploy latest commit" for both services
   - Backend will run migrations automatically
   - Frontend will build with the API URL baked in

#### Option B: Using Render CLI

```bash
# Install Render CLI
npm install -g @render/cli

# Login
render login

# Deploy using blueprint
render blueprint launch
```

### Step 3: Create Django Admin User

Once the backend is deployed:

1. Go to your Render dashboard → `luma-gatherings-api` service
2. Click "Shell" tab
3. Run:
```bash
python manage.py createsuperuser
```
4. Enter username, email, and password when prompted

### Step 4: Access Your Site

- **Frontend:** https://luma-gatherings-web.onrender.com (or your custom domain)
- **Admin Panel:** https://luma-gatherings-api.onrender.com/admin
- **API Docs:** https://luma-gatherings-api.onrender.com/api/

### Step 5: Configure Email (Optional)

For email notifications to work on free tier:

1. Sign up at https://resend.com (free tier: 100 emails/day)
2. Get your API key
3. Add `RESEND_API_KEY` to backend environment variables
4. Set `DEFAULT_FROM_EMAIL` to a verified sender address

**Note:** Render Free tier blocks SMTP ports 465/587, so you must use an HTTP-based email service like Resend.

---

## Alternative Deployment Options

### Deploy Backend Only (for testing)

```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Deploy Frontend Only (connecting to deployed backend)

```bash
cd frontend
# Create .env.local with your backend URL
echo "VITE_API_URL=https://your-backend-url.onrender.com" > .env.local
npm install
npm run build
npm run preview
```

---

## Environment Variables Reference

### Backend (`luma-gatherings-api`)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Auto-generated | Django secret key | Auto-set by Render |
| `DJANGO_DEBUG` | No | Debug mode | `false` (production) |
| `DJANGO_ALLOWED_HOSTS` | Auto-set | Allowed hosts | Auto-set from Render |
| `DATABASE_URL` | Yes | PostgreSQL connection | `postgresql://user:pass@host/db` |
| `FRONTEND_ORIGIN` | Yes | Frontend URL for CORS | `https://yourapp.onrender.com` |
| `DEFAULT_FROM_EMAIL` | Yes | Email sender | `Luma <noreply@example.com>` |
| `RESEND_API_KEY` | For emails | Resend API key | `re_xxxxxxxxxxxxx` |

### Frontend (`luma-gatherings-web`)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `VITE_API_URL` | Yes | Backend API URL | `https://api.onrender.com` |

---

## Troubleshooting

### Frontend shows "Failed to fetch"
- Check that `VITE_API_URL` is set correctly in frontend service
- Redeploy frontend after changing the variable (it's baked into the build)
- Check backend `FRONTEND_ORIGIN` matches your frontend URL exactly

### Backend 500 errors
- Check logs in Render dashboard
- Verify `DATABASE_URL` is correct
- Ensure migrations ran: check build logs for `python manage.py migrate`

### Email not sending
- Free Render blocks SMTP - must use Resend or similar
- Check `RESEND_API_KEY` is set
- Verify sender email is verified in Resend dashboard

### Static files (CSS) not loading on backend
- Check that `python manage.py collectstatic` ran during build
- Look for whitenoise middleware in settings
- Check `STATIC_ROOT` and `STATIC_URL` in settings.py

---

## Post-Deployment Checklist

- [ ] Both services deployed and running
- [ ] Environment variables configured
- [ ] Frontend can reach backend API
- [ ] Django admin accessible
- [ ] Created superuser account
- [ ] Test inquiry form submission
- [ ] Test booking assistant
- [ ] Configure custom domain (optional)
- [ ] Set up email service (optional)
- [ ] Add initial WebsiteText entries via admin

---

## Custom Domain Setup (Optional)

1. In Render dashboard, go to your service
2. Click "Settings" → "Custom Domain"
3. Add your domain
4. Update your DNS records as instructed
5. Update `FRONTEND_ORIGIN` and `VITE_API_URL` to use custom domains
6. Redeploy both services

---

## Cost Breakdown

**Free Tier (using render-free.yaml + Neon):**
- Backend (Render Web Service): Free (spins down after 15min inactivity)
- Frontend (Render Static Site): Free
- Database (Neon PostgreSQL): Free (512MB storage)
- Email (Resend): Free (100 emails/day)
- **Total: $0/month**

**Paid Tier (using render.yaml):**
- Backend: $7/month (always on)
- Frontend: Free
- Database (Render PostgreSQL): $7/month
- **Total: $14/month**

---

## Need Help?

- Render Docs: https://render.com/docs
- Django Deployment: https://docs.djangoproject.com/en/stable/howto/deployment/
- Vite Production Build: https://vitejs.dev/guide/build.html
