# Islamic Psychiatrist - Quick Start Guide

## 🚀 Fastest Way to Run

```bash
cd /home/linked/islamic/Islamic-pysche
sudo docker compose up --build
```

**Access:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Admin: http://localhost:8000/admin

---

## 📋 What You Can Do

### 1. Register & Login
- Go to http://localhost:3000
- Click "Register here"
- Fill in email, password, accept terms
- You'll be logged in automatically

### 2. Chat with AI
- Click "New Conversation"
- Type: "I am feeling anxious and stressed"
- Press Enter
- Wait for AI response with sentiment score

### 3. View Logs
```bash
# Watch backend processing
sudo docker compose logs -f backend

# You'll see:
# - RAG retrieval (Quran, Hadith, Psychology)
# - LLM generation
# - Sentiment analysis
```

---

## 🛠️ Development Mode

### Backend Only
```bash
cd backend
source venv/bin/activate
python manage.py runserver
# http://localhost:8000
```

### Frontend Only
```bash
cd frontend
npm run dev
# http://localhost:5173
```

---

## 📁 Project Structure

```
Islamic-pysche/
├── backend/          # Django + RAG + AI
├── frontend/         # React + Vite
├── data/             # RAG knowledge base
├── chroma_db_local/  # Vector database
└── docker-compose.yml
```

---

## 🔧 Common Commands

```bash
# Stop everything
sudo docker compose down

# Rebuild specific service
sudo docker compose build frontend
sudo docker compose up -d frontend

# View logs
sudo docker compose logs -f backend
sudo docker compose logs -f frontend

# Reset database
sudo docker compose down -v
sudo docker compose up -d
```

---

## ❗ Troubleshooting

**Port already in use:**
```bash
sudo lsof -i :3000  # or :8000, :5432
sudo kill -9 <PID>
```

**CORS errors:**
- Check `VITE_API_BASE_URL` in frontend/.env.local
- Should be `http://localhost:8000`

**Frontend not loading:**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run build
```

---

## 📚 Full Documentation

- **Setup Guide:** `SETUP_GUIDE.md`
- **Frontend README:** `frontend/README.md`
- **Implementation Plan:** `.gemini/antigravity/brain/.../implementation_plan.md`
- **Walkthrough:** `.gemini/antigravity/brain/.../walkthrough.md`

---

## ✅ Features Implemented

- ✅ JWT authentication with auto-refresh
- ✅ Protected routes
- ✅ Chat interface with conversations
- ✅ Real-time messaging
- ✅ Sentiment score display
- ✅ Auto-scroll to latest message
- ✅ Responsive design
- ✅ Docker deployment
- ✅ Error handling
- ✅ Loading states

---

## 🎯 Next Steps

1. **Test the app:** Register → Chat → View logs
2. **Customize:** Update colors in `frontend/tailwind.config.js`
3. **Deploy:** See `SETUP_GUIDE.md` for production setup
4. **Monitor:** Check logs for RAG pipeline performance

---

**Questions?** Check `SETUP_GUIDE.md` for detailed instructions.
