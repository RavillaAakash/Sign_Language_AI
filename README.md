# Sign Language AI — Learning & Assessment Platform

A full-stack real-time Sign Language Recognition, Learning, Assessment, and Certification platform combining a **React + Vite** frontend with a **FastAPI** backend and multi-model AI gesture recognition (CNN, BiLSTM, Transformer, Scikit-Learn, and MediaPipe landmark tracking).

## Project Structure

- `backend/` — FastAPI application (`app/`), Alembic migrations (`migrations/`), test suite (`tests/`), training scripts (`training/`), and deployment configs (`deploy/`).
- `frontend/` — React 19 + Vite + Tailwind CSS v4 frontend application (`src/`).

## Prerequisites

- **Python** 3.13+ (or 3.14)
- **Node.js** & **npm**
- **PostgreSQL** (optional for local development — automatically falls back to local SQLite if PostgreSQL is not running)

## Backend Setup & Run

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- API Docs (Swagger UI): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Note: `backend/app/ai_models/cnn/asl_model.h5` (~1 GB) is excluded from Git due to GitHub's 100 MB limit; the backend falls back to its built-in landmark CNN or can train one via `backend/training/train_cnn.py`.

### Running Backend Tests

```powershell
cd backend
.\venv\Scripts\python.exe -m pytest tests -v
```

## Frontend Setup & Run

```powershell
cd frontend
npm install
npm run dev
```

- Frontend URL: http://localhost:5173/
- Lint: `npm run lint`
- Production Build: `npm run build`
