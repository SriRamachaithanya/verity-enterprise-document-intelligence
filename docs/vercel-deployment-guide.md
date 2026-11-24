# Verity — Vercel Deployment Guide

> [!IMPORTANT]
> **Vercel hosts the React frontend only.** The FastAPI backend requires a separate server with persistent disk storage (SQLite + FAISS), Ollama access, and long-running process support — none of which Vercel's serverless runtime provides.

---

## Architecture Overview

```
┌─────────────────────────────┐       HTTPS        ┌────────────────────────────────┐
│   Vercel (Frontend)         │ ◄────────────────► │  Backend Server                │
│   React + Vite + Tailwind   │                    │  FastAPI + Uvicorn             │
│   your-app.vercel.app       │                    │  Railway / Render / Fly / VPS  │
└─────────────────────────────┘                    └────────────────────────────────┘
                                                             │
                                                    ┌────────┴────────┐
                                                    │  Local Services │
                                                    │  SQLite + FAISS │
                                                    │  Ollama LLM     │
                                                    └─────────────────┘
```

---

## Step 1 — Deploy the Backend First

The backend **must be live** before the frontend can function. Recommended platforms:

| Platform | Free Tier | Persistent Disk | Notes |
|----------|-----------|-----------------|-------|
| **Railway** | ✅ \$5 credit/mo | ✅ Volumes | Best DX, easy env vars |
| **Render** | ✅ 750 hrs/mo | ✅ Disks | Auto-deploy from Git |
| **Fly.io** | ✅ 3 shared VMs | ✅ Volumes | Best for heavy workloads |
| **VPS** (Hetzner/DO) | ❌ Paid | ✅ Full | Full control |

> [!WARNING]
> **Ollama cannot run on Vercel or any serverless platform.** It requires a persistent process with GPU/CPU. If you don't want to self-host Ollama, consider replacing it with **Groq**, **OpenAI**, or **Gemini** API calls.

### Backend environment variables to set:

```env
VERITY_ENV=production
VERITY_DEBUG=false
VERITY_HOST=0.0.0.0
VERITY_PORT=8000

# Replace with your Vercel frontend URL
CORS_ORIGINS=["https://your-verity-app.vercel.app"]

# Replace with your actual backend storage paths
VERITY_DB_PATH=/app/data/sqlite/verity.db
VERITY_FAISS_DIR=/app/data/faiss
VERITY_UPLOAD_DIR=/app/data/uploads

# Ollama (use host.docker.internal in Docker, or the service URL)
OLLAMA_BASE_URL=http://localhost:11434

# Strong random secrets — CHANGE THESE
VERITY_ADMIN_API_KEY=change-me-strong-random-secret
VERITY_AUDITOR_API_KEY=change-me-strong-random-secret
VERITY_USER_API_KEY=change-me-strong-random-secret
```

---

## Step 2 — Deploy the Frontend to Vercel

### 2a. Import the project

1. Go to [vercel.com](https://vercel.com) → **Add New Project**
2. Import your Git repository
3. Set **Root Directory** to `frontend`
4. Vercel auto-detects **Vite** — confirm framework preset

### 2b. Set Environment Variables

In Vercel Dashboard → **Project → Settings → Environment Variables**, add:

| Variable | Value |
|----------|-------|
| `VITE_API_BASE_URL` | `https://your-backend.up.railway.app` |
| `VITE_DEFAULT_ROLE` | `admin` |
| `VITE_DEFAULT_API_KEY` | Your `VERITY_ADMIN_API_KEY` value |

> [!CAUTION]
> `VITE_*` variables are **bundled into the browser JS** and visible to all users. Never put database passwords or private secrets here — only the API key your users are allowed to use.

### 2c. Build & Deploy Settings (auto-detected, verify these match)

| Setting | Value |
|---------|-------|
| Framework Preset | **Vite** |
| Root Directory | `frontend` |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Install Command | `npm install` |

The `vercel.json` in the `frontend/` folder handles SPA routing (all paths → `index.html`) and sets security + cache headers automatically.

---

## Step 3 — Update Backend CORS

After your Vercel URL is assigned (e.g. `https://verity-abc123.vercel.app`), update the backend's `CORS_ORIGINS`:

```env
CORS_ORIGINS=["https://verity-abc123.vercel.app", "https://your-custom-domain.com"]
```

Then redeploy the backend.

---

## Files Changed / Created

| File | Change |
|------|--------|
| `frontend/vercel.json` | **NEW** — SPA routing rewrites + security headers + asset caching |
| `frontend/vite.config.ts` | Added `build.rollupOptions` with vendor code-splitting |
| `frontend/index.html` | Fixed page title + added meta description |
| `frontend/.env.vercel.example` | **NEW** — Vercel environment variables template |
| `.env.production.example` | Added Vercel URL placeholder in `CORS_ORIGINS` |
| `docs/vercel-deployment-guide.md` | **NEW** — This guide |

---

## Checklist Before Going Live

- [ ] Backend deployed and health endpoint `GET /health` returns 200
- [ ] `VITE_API_BASE_URL` set in Vercel to the live backend URL
- [ ] `CORS_ORIGINS` on backend includes the Vercel frontend URL
- [ ] Strong random secrets set for `VERITY_ADMIN_API_KEY`, `VERITY_AUDITOR_API_KEY`, `VERITY_USER_API_KEY`
- [ ] SQLite + FAISS data directories mounted as persistent volumes on backend
- [ ] Ollama service running and reachable from backend (`OLLAMA_BASE_URL`)
- [ ] Test a full round-trip: open Vercel URL → upload a document → run a chat query

---

## Local Build Verification

Before pushing, verify the production build works locally:

```bash
cd frontend
npm run build      # Must complete with 0 errors
npm run preview    # Serves dist/ at http://localhost:4173
```
