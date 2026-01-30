# Islamic Mental Wellness Platform (Phase 1 MVP)

An AI-powered platform combining emotional guidance with Islamic teachings.

## Project Structure

- `backend/`: Django + DRF (User Management[JWT], CMS, Assessments, Chat History)
- `frontend/`: Next.js 14 + Tailwind CSS (User Interface)
- `ai_service/`: FastAPI (AI Logic, RAG, Emotional Analysis)

## Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL (Required)

## Setup Instructions

### 1. Environment Variables
Copy `.env.example` to `.env` in the root directory.
**Crucial**: Update `DATABASE_URL` with your local PostgreSQL credentials.

### 2. Backend (Django)

```bash
python -m venv myenv
source myenv/bin/activate
# Install all dependencies (Django, DRF, JWT, AllAuth, etc.)
pip install django djangorestframework django-cors-headers psycopg2-binary python-dotenv djangorestframework-simplejwt django-allauth dj-rest-auth dj-database-url httpx

cd backend
# Make sure Postgres is running!
python manage.py makemigrations users chat content assessments core
python manage.py migrate
python manage.py seed_data # Populates Categories and GAD-7 Assessment
python manage.py runserver
```
Runs on `http://localhost:8000`

### 3. Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```
Runs on `http://localhost:3000`
API Client is located at `lib/api.ts`

### 4. AI Service (FastAPI)

```bash
cd ai_service
pip install fastapi uvicorn openai pinecone-client pydantic-settings
python -m app.main
```
Runs on `http://localhost:8001`

## Features Implemented
- **Auth**: Email Registration, JWT Tokens.
- **Assessments**: GAD-7 Scoring logic.
- **Chat**: RAG-ready service architecture.
- **CMS**: SEO-optimized content models.
