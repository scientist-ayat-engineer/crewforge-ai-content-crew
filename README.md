<div align="center">

<img src="frontend/assets/logo.svg" width="84" alt="CrewForge logo">

# CrewForge

### AI-Powered Research & Content Creation Crew with CI/CD

Enter a topic. Five CrewAI agents research it, outline it, write it, fact-check it and optimise it for SEO.

[![CI](https://github.com/scientistayat-engineer/crewforge-ai-content-crew/actions/workflows/ci.yml/badge.svg)](https://github.com/scientistayat-engineer/crewforge-ai-content-crew/actions/workflows/ci.yml)
[![Deploy](https://github.com/scientistayat-engineer/crewforge-ai-content-crew/actions/workflows/deploy.yml/badge.svg)](https://github.com/scientistayat-engineer/crewforge-ai-content-crew/actions/workflows/deploy.yml)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-FF5A50?style=for-the-badge)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-F55036?style=for-the-badge)

![Firebase](https://img.shields.io/badge/Firebase-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Tests](https://img.shields.io/badge/tests-pytest-22d3ee?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-e879f9?style=for-the-badge)

**[Live Demo](https://crewforge-ai-content-crew.vercel.app)** &nbsp;|&nbsp; **[API Docs](https://crewforge-ai-content-crew.vercel.app/api/docs)** &nbsp;|&nbsp; **[Report Issue](../../issues)**

</div>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Architecture](#architecture)
- [The Agents](#the-agents)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [API Reference](#api-reference)
- [Testing](#testing)
- [CI/CD Pipeline](#cicd-pipeline)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)
- [Author](#author)

## Overview

CrewForge is an AI content platform built with **CrewAI**. A user enters a topic such as
*"Impact of Artificial Intelligence in Healthcare"*. Five collaborating agents research the topic,
plan the article, write it, review its quality and generate SEO metadata. The result is a final report
the user can read, copy or download.

The project ships with a **CI/CD pipeline** (GitHub Actions) that lints and tests every change and
automatically deploys approved code on `main` to **Vercel** (website + Python API) and **Firebase Hosting** (website mirror).

## Features

| | Feature | Description |
|---|---|---|
| 🤖 | **5 specialist agents** | Research, Strategy, Writing, Editing and Fact-Checking, SEO |
| 🔗 | **Sequential collaboration** | Each task receives the earlier results as context |
| ✅ | **Fact-checking** | The editor checks claims against the research and lists its notes |
| 🔎 | **SEO output** | Title, meta description, keywords and suggested headings |
| ⚡ | **Live progress** | The UI shows each agent starting and finishing |
| 🕘 | **History** | Reopen earlier runs (stored in your browser) |
| ⬇️ | **Export** | Copy or download the article as Markdown with SEO front matter |
| 🧪 | **Demo mode** | Works offline without an API key, which is also used by the tests |
| 🚀 | **CI/CD** | Lint, test, build, then auto-deploy |

## Screenshots

> Add your own screenshots to `docs/screenshots/` after running the app locally, then keep these links.

| Landing page | App page |
|---|---|
| ![Landing](docs/screenshots/landing.png) | ![App](docs/screenshots/app.png) |

## Architecture

```mermaid
flowchart LR
    U[User] -->|topic| FE[Frontend<br/>HTML, CSS, JS]
    FE -->|POST /api/run<br/>streamed NDJSON| API[FastAPI function<br/>Vercel]
    API --> CREW{CrewAI Crew}
    CREW --> A1[Research Agent]
    A1 --> A2[Content Strategist]
    A2 --> A3[Content Writer]
    A3 --> A4[Editor and Fact-Checker]
    A4 --> A5[SEO Agent]
    CREW -.LLM calls.-> G[(Groq API)]
    A5 --> OUT[Final article + SEO]
    OUT --> FE
    FH[Firebase Hosting<br/>static mirror] -.calls API.-> API
```

Serverless functions cannot keep state between requests, so the frontend sends **one request** and the
backend **streams** progress events (`start`, `done`, `seo`, `complete`) back as newline-delimited JSON
while the crew works. The UI updates each agent card the moment its event arrives.

## The Agents

| # | Agent | Responsibility |
|---|---|---|
| 1 | **Research Agent** | Collects relevant information about the topic and identifies key findings |
| 2 | **Content Strategist Agent** | Creates an outline, identifies the target audience and organises research into sections |
| 3 | **Content Writer Agent** | Writes a structured article based on the research and outline |
| 4 | **Editor & Fact-Checker Agent** | Reviews clarity, grammar and consistency, and checks factual claims against the research |
| 5 | **SEO Agent** | Generates an SEO title, meta description, keywords and suggested headings |

Agents live in `backend/app/agents.py`, their tasks in `backend/app/tasks.py` and the crew in `backend/app/crew.py`.

## Tech Stack

- **AI:** CrewAI, Groq (`openai/gpt-oss-120b` by default), optional Serper web search
- **Backend:** Python 3.11, FastAPI, Uvicorn, Pydantic
- **Frontend:** HTML5, CSS3, vanilla JavaScript (no build step)
- **Testing and quality:** pytest, httpx, Ruff
- **DevOps:** GitHub Actions, Vercel (website + Python function), Firebase Hosting

## Project Structure

```
crewforge/
├── api/
│   └── index.py             # Vercel serverless entry point
├── backend/
│   ├── app/
│   │   ├── agents.py        # 5 CrewAI agents
│   │   ├── tasks.py         # tasks and context chaining
│   │   ├── crew.py          # crew runner + offline demo runner
│   │   ├── stream.py        # streams progress events (NDJSON)
│   │   ├── pipeline.py      # agent metadata shared with the UI
│   │   ├── schemas.py       # Pydantic models
│   │   ├── config.py        # environment settings
│   │   └── main.py          # FastAPI app and routes
│   ├── requirements-ci.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── frontend/
│   ├── index.html           # landing page
│   ├── app.html             # app page
│   ├── css/styles.css
│   ├── js/                  # config.js, landing.js, app.js
│   └── assets/logo.svg
├── tests/                   # pytest suite
├── .github/workflows/       # ci.yml and deploy.yml
├── requirements.txt         # production dependencies
├── vercel.json              # Vercel config
├── firebase.json            # Firebase Hosting config
├── .firebaserc
└── README.md
```

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/scientistayat-engineer/crewforge-ai-content-crew.git
cd crewforge-ai-content-crew
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements-dev.txt
```

### 2. Add your API key

```bash
cp backend/.env.example backend/.env      # Windows: copy backend\.env.example backend\.env
```

Get a free key from the [Groq console](https://console.groq.com/keys) and set `GROQ_API_KEY` in `backend/.env`.
Without a key the app starts in **demo mode** so you can still try the interface.

### 3. Run

```bash
uvicorn backend.app.main:app --reload --port 8000
```

Open **http://localhost:8000**. The backend also serves the frontend.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | none | Groq API key. If empty, demo mode is used |
| `CREW_MODEL` | `openai/gpt-oss-120b` | Model used by every agent |
| `SERPER_API_KEY` | none | Optional. Gives the Research Agent live web search |
| `DEMO_MODE` | `false` | Force the offline simulation |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |

## API Reference

Interactive docs are available at `/api/docs`.

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Status, version and mode (`live` or `demo`) |
| `POST` | `/api/run` | Runs the crew for `{"topic": "..."}` and streams NDJSON events |

Event types: `meta`, `start`, `done`, `seo`, `complete`, `error`.

```bash
curl -N -X POST http://localhost:8000/api/run \
  -H "Content-Type: application/json" \
  -d '{"topic": "Impact of Artificial Intelligence in Healthcare"}'
```

## Testing

```bash
pytest -q        # runs in demo mode, no API key needed
ruff check .     # lint
```

The suite covers the health endpoint, a complete five-agent run, input validation, 404 handling and SEO parsing.

## CI/CD Pipeline

```mermaid
flowchart LR
    P[Push or PR] --> L[Ruff lint]
    L --> T[pytest]
    T --> F[JS syntax check]
    F -->|main branch only| V[Deploy to Vercel]
    F -->|main branch only| FB[Deploy to Firebase Hosting]
```

- **`ci.yml`** runs on every push and pull request: lint, tests and frontend checks.
- **`deploy.yml`** runs only after CI succeeds on `main`: it deploys to Vercel with the Vercel CLI and to Firebase Hosting with the official Firebase action.

## Deployment

### 1. Vercel (website + Python API)

1. Push the repo to GitHub and import it at [vercel.com/new](https://vercel.com/new). `vercel.json` is already configured.
2. In **Settings → Environment Variables** add `GROQ_API_KEY` (and optionally `CREW_MODEL`).
3. Deploy. The site is served from `frontend/` and `/api/*` runs the FastAPI function (`maxDuration` is 300 seconds).
4. Open `https://YOUR-VERCEL-APP.vercel.app/api/health` to confirm it says `"mode": "live"`.

### 2. Firebase Hosting (website mirror)

1. Create a project in the [Firebase console](https://console.firebase.google.com) and note the project ID.
2. Put the ID in `.firebaserc`, and your Vercel URL in `VERCEL_API` inside `frontend/js/config.js`.
3. Deploy once from your machine:

```bash
npm install -g firebase-tools
firebase login
firebase deploy --only hosting
```

Firebase serves only static files, so the site there calls the API on Vercel.

---

### 3. GitHub secrets for auto-deploy

| Secret | Where to find it |
|---|---|
| `VERCEL_TOKEN` | Vercel account settings, Tokens |
| `VERCEL_ORG_ID` | `.vercel/project.json` after running `vercel link` |
| `VERCEL_PROJECT_ID` | `.vercel/project.json` after running `vercel link` |
| `FIREBASE_SERVICE_ACCOUNT` | Run `firebase init hosting:github`, or create a service account key with the Firebase Hosting Admin role |
| `FIREBASE_PROJECT_ID` | Firebase project settings |

Add them under **Repository Settings → Secrets and variables → Actions**. A deploy step is skipped safely when its secret is missing.

## Troubleshooting

| Problem | Fix |
|---|---|
| UI says "Cannot reach the API" | Locally run `uvicorn backend.app.main:app --port 8000`. On Firebase, check `VERCEL_API` in `config.js` |
| Results look like a short template | You are in demo mode. Set `GROQ_API_KEY` in Vercel or `.env` |
| Vercel build says the function is too large | Python functions allow 500 MB. Keep `crewai-tools` out of `requirements.txt` and check sizes with `VERCEL_ANALYZE_BUILD_OUTPUT=1` |
| Run stops after about 5 minutes | Vercel Hobby limits a function to 300 seconds. Use a faster model in `CREW_MODEL` |
| Groq rate limit errors | Wait a minute and retry, or use a smaller model in `CREW_MODEL` |
| `pip install crewai` fails | Use Python 3.10 to 3.13 and upgrade pip |

## Roadmap

- [ ] Save history to Firebase Firestore
- [ ] Stream the article text token by token
- [ ] PDF export
- [ ] User accounts and saved projects

## Author

**Anushay Ayat**: Artificial Intelligence and Data Science, Saylani IT Training

[![GitHub](https://img.shields.io/badge/GitHub-scientistayat--engineer-181717?style=for-the-badge&logo=github)](https://github.com/scientistayat-engineer)

## License

Released under the [MIT License](LICENSE).
