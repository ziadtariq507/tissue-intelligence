# Tissue Intelligence – Deployable Version

Private dashboard for your UK/European tissue manufacturing business.  
Colleagues can log in from any browser and see the latest intelligence.

## Default Login
- **Username**: `admin`
- **Password**: `admin123`  
(Change this after first login in production.)

## Easiest Free Deployment: Render.com

1. Create a free account at [render.com](https://render.com)
2. Click **New** → **Web Service**
3. Connect a GitHub repository (upload this folder to a new GitHub repo first) **or** use “Deploy from public Git repo”
4. Settings:
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Environment**: Python 3
5. Click **Create Web Service**
6. Wait 2–3 minutes. Render gives you a URL like `https://tissue-intelligence.onrender.com`

Share that URL with colleagues. They open it, log in, and see the dashboard.

## Alternative: Railway.app
1. Go to [railway.app](https://railway.app)
2. New Project → Deploy from GitHub (or upload)
3. It auto-detects the Procfile / Python app
4. You get a public URL instantly

## Feeding Daily Reports
After deployment, use the API endpoint (once logged in):

POST `/api/upload-report`  
Parameters: `report_type` (pulp / energy / shipping / tissue / ceo) and `content` (the full report text)

You can also paste reports manually via a simple form we can add later.

## Important Notes
- Free tiers sleep after inactivity (first load may take 30 seconds).
- For a always-on private tool, a $5–7/month plan removes sleep.
- SQLite works for a small team. For more users later, switch to PostgreSQL (easy on Render/Railway).
- Change the SECRET_KEY and default password before sharing widely.

## Local Test (optional)
```bash
pip install -r requirements.txt
python main.py
```
Then open http://localhost:8000

---
Once deployed, your team has one private link, login protection, and a place for the daily pulp / energy / shipping / tissue intelligence.