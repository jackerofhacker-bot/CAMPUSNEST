# CAMPUSNEST 2.0 🏛️
> **Digital Notes & Intelligent Resource Sharing Platform**  
> *"Your Campus. Your Resources. Your Community."*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.162.5-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.67.0-FF4B4B.svg)](https://streamlit.io/)
[![Vercel Ready](https://img.shields.io/badge/Vercel-Deployment%20Ready-black.svg?logo=vercel)](https://vercel.com/)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.14-3776AB.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 🌟 Executive Overview

**CAMPUSNEST 2.0** is an enterprise-grade, full-stack Academic Intelligence and Resource Sharing Ecosystem engineered for university students, educators, and campus communities.

The platform unites verified peer-to-peer note sharing, authentic examination vaults, and cutting-edge academic AI:
- **High-Yield AI Notes Summariser**: 5 distinct study modes (Executive Summary, Module Breakdown, Key Concept Ranking, Quick Exam Cheatsheet, Formulas & Laws).
- **Document-Grounded Conversational Tutor**: Retrieval-Augmented Generation (RAG) providing cited answers referencing verified syllabus materials.
- **Previous Year Question (PYQ) Vault**: Examination papers sorted by academic year, department, and semester with direct PDF downloads.
- **ReportLab PDF Engine**: Dynamic, professionally branded PDF generator.
- **Community Forum & Peer Discussions**: Interactive academic thread discussion with upvoting and moderation.
- **Dual Presentation Architecture**:
  1. **Vercel Serverless Web Experience**: Ultra-fast, responsive single-page web app and FastAPI serverless backend.
  2. **Native Streamlit Desktop Experience**: Comprehensive multi-role desktop dashboard with interactive Plotly analytics.

---

## 🏗️ Architecture & Dual Presentation Model

```
CAMPUSNEST 2.0
├── api/
│   └── index.py             # Vercel Serverless Function entry point (FastAPI ASGI)
├── public/                  # Vercel-compatible Static Web Frontend
│   ├── index.html           # Responsive Single-Page Application
│   ├── css/style.css        # Modern Cyber-Academic Dark Glassmorphism Design
│   └── js/app.js            # Async API Client (Connects to /api/*)
├── backend/                 # Core Business Logic & AI Engines
│   ├── api.py               # FastAPI REST Backend with 15+ Endpoints
│   ├── ai_engine.py         # TF-IDF Vector Space, Cosine Similarity & RAG Tutor
│   ├── database.py          # SQLite Data Layer with Serverless /tmp Replication
│   ├── pdf_generator.py     # ReportLab Educational PDF Engine
│   └── text_extractor.py    # Zero-dependency PDF & Document Text Extractor
├── app.py                   # Full Native Streamlit Multi-Page Application
├── run.py                   # Local Dual-Service Launcher (FastAPI + Streamlit)
├── assets/style.css         # Custom Streamlit CSS Design System
├── data/
│   ├── edushare.db          # Pre-seeded SQLite Database
│   └── documents/           # Seeded PDF Educational Resources
├── vercel.json              # Vercel Serverless Routing & Rewrite Configuration
├── requirements.txt         # Production-pinned Python Dependencies
├── pyproject.toml           # PEP 517/621 Build & Package Manifest
├── package.json             # NPM Scripts & Deployment Metadata
└── test_platform.py         # Automated Test Suite (100% Pass)
```

---

## 🚀 Deploying to Vercel

CAMPUSNEST is pre-configured for seamless deployment to **Vercel**.

### Method 1: Deploy with Vercel CLI (Recommended)

1. **Install Vercel CLI**:
   ```bash
   npm install -g vercel
   ```

2. **Login and Deploy**:
   ```bash
   vercel
   ```

3. **Deploy to Production**:
   ```bash
   vercel --prod
   ```

### Method 2: Deploy via Git (GitHub / GitLab / Bitbucket)

1. Push your repository to GitHub.
2. Go to the [Vercel Dashboard](https://vercel.com/new).
3. Click **"Add New Project"** and select your `campusnest` repository.
4. Keep the Framework Preset as **Other** (configured automatically by `vercel.json`).
5. Click **"Deploy"**.

### How Vercel Hosts CAMPUSNEST:
- **Serverless API**: `vercel.json` routes all `/api/*` and documentation endpoints (`/docs`, `/redoc`, `/openapi.json`) to `api/index.py`, executing the high-performance FastAPI instance in AWS Lambda serverless functions.
- **Static Frontend**: Vercel serves the responsive web interface from `public/` at the root URL (`/`).
- **Serverless SQLite Compatibility**: `backend/database.py` automatically detects Vercel environments (`VERCEL=1`) and clones the seed database and course documents to `/tmp/campusnest_data/`, ensuring persistent read/write execution without read-only filesystem errors.

---

## 💻 Local Development & Execution

### 1. Installation

Clone the repository and install the dependencies:
```bash
# Clone the repository
git clone https://github.com/your-username/campusnest.git
cd campusnest

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate       # On Linux/macOS
.venv\Scripts\activate          # On Windows

# Install production dependencies
pip install -r requirements.txt
```

### 2. Running Locally

#### Option A: Unified Launcher (FastAPI + Streamlit)
Starts the FastAPI API on `http://127.0.0.1:8000` and launches the Streamlit interface on `http://localhost:8501`:
```bash
python run.py
```

#### Option B: Run FastAPI Backend Only
```bash
uvicorn backend.api:app --reload --port 8000
```
- Interactive Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- Alternative ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

#### Option C: Run Native Streamlit App Only
```bash
streamlit run app.py
```

---

## 🧪 Automated Testing & Verification

Run the comprehensive unit test suite:
```bash
python test_platform.py
```

The test suite validates:
- SQLite Database initialization and seeded records.
- Faceted resource filtering (Department, Semester, Doc Type).
- Bookmarking lifecycle and collection sync.
- Download counters and viewing analytics.
- All 5 AI Notes Summarizer modes.
- AI RAG Conversational Tutor with document citations.
- Community discussions, replies, and upvoting.
- Administrative dashboard metrics.

---

## 🌐 API Endpoint Specification

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Platform health status and metadata |
| `GET` | `/api/health` | Service health probe |
| `GET` | `/api/resources` | Query and filter verified course notes |
| `GET` | `/api/resources/{id}` | Retrieve specific resource metadata and contents |
| `GET` | `/api/resources/{id}/file` | Download or preview the actual PDF file |
| `POST` | `/api/resources/{id}/download` | Increment and record download count |
| `POST` | `/api/resources/upload` | Upload and auto-index new course document |
| `POST` | `/api/bookmarks/toggle` | Toggle user bookmark on a study note |
| `GET` | `/api/bookmarks/{user_id}` | Retrieve all bookmarks for a student |
| `POST` | `/api/ai/summarize` | AI Summarizer (5 modes: executive, cheatsheet, etc.) |
| `POST` | `/api/ai/chat` | Conversational RAG AI Tutor with citations |
| `GET` | `/api/community/posts` | Retrieve community forum threads |
| `POST` | `/api/community/posts` | Create new community discussion thread |
| `POST` | `/api/community/posts/{id}/upvote` | Upvote a discussion post |
| `GET` | `/api/dashboard/metrics/{user_id}` | Retrieve student academic KPIs |
| `GET` | `/api/admin/analytics` | Overall platform metrics and statistics |

---

## 🔒 Environment Variables & Security

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

| Variable | Default | Purpose |
|---|---|---|
| `ENVIRONMENT` | `production` | Active runtime mode |
| `PORT` | `8000` | Port for local uvicorn server |
| `HOST` | `0.0.0.0` | Bind host address |
| `CORS_ORIGINS` | `*` | Allowed CORS origins for API requests |
| `VERCEL` | Auto | Set automatically by Vercel serverless environment |

> **Security Note**: Never commit API keys, database credentials, or secret tokens. The repository includes an extensive `.gitignore` protecting sensitive configurations and logs.

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.
