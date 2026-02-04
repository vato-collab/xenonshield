# Enterprise Deployment (10-Min Path)

This guide targets a fast, production-grade deployment using Vercel for the UI and Render for the API + Postgres.

## Prerequisites
- GitHub account (repo push)
- Vercel account
- Render account
- A custom domain (optional but recommended)

## 1) Push repo to GitHub
```bash
cd "/Users/vato/Documents/New project"
git init
git add .
git commit -m "Initial enterprise deployment"
# Create a GitHub repo and add origin
# git remote add origin <your-repo-url>
# git push -u origin main
```

## 2) Backend on Render (FastAPI + Postgres)
1. Create a **Render Postgres** database (internal URL will be used for the API).
2. Create a **Web Service** from your GitHub repo.
3. For the backend service:
   - Root directory: `backend`
   - Runtime: Docker
   - Build command: (leave blank; Dockerfile handles it)
   - Start command: (leave blank; Dockerfile handles it)
4. Set environment variables for the backend service:
   - `ENVIRONMENT=production`
   - `DEMO_MODE=false`
   - `DATABASE_URL=<Render Postgres internal URL>`
   - `JWT_SECRET=<strong random string>`
   - `ALLOWED_ORIGINS=https://<your-vercel-domain>`
   - `ALLOW_CREDENTIALS=false`
   - `KAFKA_ENABLED=false`
   - `KAFKA_CONSUMER_ENABLED=false`
   - `REDIS_URL=` (optional)
5. Deploy. After deploy, copy the Render service URL (your API base URL).

Render Postgres details and internal/external URLs are described here:
```
https://render.com/docs/postgresql-creating-connecting
```

## 3) Frontend on Vercel (Next.js)
1. Import your GitHub repo into Vercel.
2. Set the **Root Directory** to `frontend`.
3. Add environment variables:
   - `NEXT_PUBLIC_API_URL=https://<your-render-api-domain>`
   - `NEXT_PUBLIC_DEMO_MODE=false`
4. Deploy. Your UI will be live on a Vercel domain.

Vercel’s Next.js deployment guide:
```
https://vercel.com/docs/frameworks/full-stack/nextjs
```

## 4) Configure CORS
- Ensure `ALLOWED_ORIGINS` on the backend matches your Vercel domain.

## 5) (Optional) Custom Domain
- Point your domain to Vercel (frontend) and Render (backend) via DNS.
- Add those domains to `ALLOWED_ORIGINS` and `NEXT_PUBLIC_API_URL`.

## Health Check
- `https://<render-api-domain>/health` should return `{"status": "ok"}`
- `https://<vercel-domain>` should load the UI
