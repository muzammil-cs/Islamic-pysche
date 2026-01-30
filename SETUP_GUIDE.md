# Islamic Psychiatrist - Complete Setup Guide

## Quick Start (Docker - Recommended)

### Prerequisites
- Docker and Docker Compose installed
- Ports 3000, 8000, and 5432 available

### Run Everything

```bash
# From project root
cd /home/linked/islamic/Islamic-pysche

# Build and start all services
sudo docker compose up --build

# Or run in detached mode
sudo docker compose up -d --build
```

**Access the application:**
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **Admin Panel:** http://localhost:8000/admin

### View Logs

```bash
# All services
sudo docker compose logs -f

# Specific service
sudo docker compose logs -f frontend
sudo docker compose logs -f backend
sudo docker compose logs -f db
```

### Stop Services

```bash
sudo docker compose down

# Remove volumes (database data)
sudo docker compose down -v
```

---

## Architecture Overview

```
┌─────────────┐      ┌─────────────┐      ┌──────────────┐
│   Frontend  │─────▶│   Backend   │─────▶│  PostgreSQL  │
│  (React)    │      │  (Django)   │      │   Database   │
│  Port 3000  │      │  Port 8000  │      │  Port 5432   │
└─────────────┘      └─────────────┘      └──────────────┘
                            │
                            ▼
                     ┌──────────────┐
                     │  ChromaDB    │
                     │ (Vector DB)  │
                     └──────────────┘
```

---

## Backend Setup (Django)

### Local Development

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

### Docker

```bash
# Build backend image
sudo docker compose build backend

# Run migrations
sudo docker compose run backend python manage.py migrate

# Create superuser
sudo docker compose run backend python manage.py createsuperuser
```

### API Endpoints

**Authentication:**
- `POST /api/auth/registration/` - Register
- `POST /api/auth/login/` - Login
- `POST /api/auth/logout/` - Logout
- `POST /api/auth/token/refresh/` - Refresh token

**Users:**
- `GET /api/users/me/` - Get current user

**Chat:**
- `GET /api/chat/conversations/` - List conversations
- `POST /api/chat/conversations/` - Create conversation
- `GET /api/chat/conversations/{id}/` - Get conversation
- `POST /api/chat/conversations/{id}/add_message/` - Send message

---

## Frontend Setup (React)

### Local Development

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local:
# VITE_API_BASE_URL=http://localhost:8000

# Start dev server
npm run dev
```

Frontend will be available at http://localhost:5173

### Docker

```bash
# Build frontend image
sudo docker compose build frontend

# Frontend runs on port 3000
```

---

## Environment Variables

### Backend (.env)

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=postgres://user:password@db:5432/islamic_psyche_db
OPENROUTER_API_KEY=your-api-key
OPENROUTER_MODEL=liquid/lfm-2.5-1.2b-instruct:free
```

### Frontend (.env.local)

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## Common Tasks

### Reset Database

```bash
sudo docker compose down -v
sudo docker compose up -d db
sudo docker compose run backend python manage.py migrate
sudo docker compose run backend python manage.py createsuperuser
```

### View Backend Logs

```bash
# Real-time logs
sudo docker compose logs -f backend

# Last 100 lines
sudo docker compose logs --tail=100 backend
```

### Rebuild Specific Service

```bash
# Rebuild frontend
sudo docker compose build --no-cache frontend
sudo docker compose up -d frontend

# Rebuild backend
sudo docker compose build --no-cache backend
sudo docker compose up -d backend
```

---

## Troubleshooting

### Port Already in Use

```bash
# Check what's using port 3000
sudo lsof -i :3000

# Kill process
sudo kill -9 <PID>
```

### CORS Errors

- Backend already has CORS configured for all origins in development
- Check `VITE_API_BASE_URL` in frontend matches backend URL

### Database Connection Issues

```bash
# Check database is running
sudo docker compose ps

# Restart database
sudo docker compose restart db

# Check database logs
sudo docker compose logs db
```

### Frontend Build Errors

```bash
cd frontend

# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Clear Vite cache
rm -rf node_modules/.vite
```

### Backend Migration Issues

```bash
# Reset migrations (WARNING: deletes data)
sudo docker compose down -v
sudo docker compose up -d db
sudo docker compose run backend python manage.py migrate
```

---

## Testing the Application

### 1. Register a New User

1. Open http://localhost:3000
2. Click "Register here"
3. Fill in the form:
   - Email: test@example.com
   - Password: testpass123
   - Accept terms
4. Click "Create account"

### 2. Start a Conversation

1. After login, you'll see the chat interface
2. Click "New Conversation"
3. Type a message: "I am feeling anxious and stressed"
4. Press Enter or click Send
5. Wait for AI response

### 3. View Backend Logs

```bash
# Watch the RAG pipeline in action
sudo docker compose logs -f backend

# You should see:
# - RAG retrieval (Quran, Hadith, Psychology sources)
# - LLM generation
# - Sentiment score
```

---

## Production Deployment

### Security Checklist

- [ ] Change `DJANGO_SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False` in backend
- [ ] Configure proper `ALLOWED_HOSTS` in Django
- [ ] Use HTTPS (configure reverse proxy like Nginx)
- [ ] Set secure CORS origins (remove `CORS_ALLOW_ALL_ORIGINS`)
- [ ] Use strong database password
- [ ] Enable rate limiting
- [ ] Set up proper logging and monitoring
- [ ] Configure backup strategy for database

### Environment Updates

**Backend:**
```env
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
CORS_ALLOWED_ORIGINS=https://yourdomain.com
```

**Frontend:**
```env
VITE_API_BASE_URL=https://api.yourdomain.com
```

---

## Project Structure

```
Islamic-pysche/
├── backend/                 # Django backend
│   ├── ai_engine/          # RAG pipeline & LLM
│   ├── chat/               # Chat models & views
│   ├── users/              # User management
│   ├── config/             # Django settings
│   └── requirements.txt
├── frontend/               # React frontend
│   ├── src/
│   │   ├── api/           # API layer
│   │   ├── components/    # React components
│   │   ├── contexts/      # State management
│   │   ├── pages/         # Page components
│   │   └── utils/         # Utilities
│   ├── Dockerfile
│   └── package.json
├── data/                   # RAG data (JSON files)
├── chroma_db_local/       # Vector database
└── docker-compose.yml     # Full-stack orchestration
```

---

## Support

For issues or questions:
1. Check logs: `sudo docker compose logs -f`
2. Review troubleshooting section above
3. Ensure all services are running: `sudo docker compose ps`

---

## License

Proprietary - Islamic Psychiatrist Project
