# QuotePro

A sales quotation tool for food supplement companies — built with **Vue 3** (frontend) and **FastAPI** (backend).

## Project Structure

```
quotepro/
├── frontend/          ← Vue 3 + Vite + Tailwind (GitHub Pages)
├── backend/           ← FastAPI + ReportLab (Railway / Render)
│   └── rawmaterial.xlsx
└── .github/workflows/ ← Auto-deploy to GitHub Pages on push
```

---

## 1 — GitHub Setup

```bash
# clone / init repo
git init
git add .
git commit -m "initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/quotepro.git
git push -u origin main
```

**Enable GitHub Pages:**
1. Go to your repo → Settings → Pages
2. Source: **GitHub Actions**
3. Save

**Set the repo name in vite.config.js:**
```js
base: '/quotepro/',  // ← must match your GitHub repo name exactly
```

---

## 2 — Deploy Backend

### Railway (recommended)
1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Select the `backend/` folder as root
3. It auto-detects the `Procfile`
4. Copy the public URL (e.g. `https://quotepro-production.up.railway.app`)

### Render
1. Go to [render.com](https://render.com) → New Web Service
2. Connect your GitHub repo, set root to `backend/`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

---

## 3 — Connect Frontend to Backend

In your GitHub repo → **Settings → Secrets → Actions**, add:

| Secret | Value |
|--------|-------|
| `VITE_API_URL` | `https://your-backend-url.railway.app` |

Then push any change to `main` — GitHub Actions will rebuild with the correct API URL.

---

## 4 — Local Development

```bash
# backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173
Backend:  http://localhost:8000

---

## Updating the Raw Material List

Replace `backend/rawmaterial.xlsx` with your updated file and redeploy the backend.
The frontend will automatically pick up the new catalogue on next load.
