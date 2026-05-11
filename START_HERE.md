# 🚀 START HERE - Get Running in 15 Minutes

**You have a complete, production-ready backend already built.**

This file tells you exactly what to do to get it running locally RIGHT NOW.

---

## ⏱️ What You'll Have in 15 Minutes

- ✅ Backend running on http://localhost:8000
- ✅ Database working with PostgreSQL
- ✅ API docs available at http://localhost:8000/docs
- ✅ Complete workflow: Upload → OCR → AI Extract → Auto-Fill

---

## 📋 Prerequisites (3 min to check)

Check if you have these installed:

```powershell
# Open PowerShell and check:
python --version    # Need: 3.10 or higher
node --version      # Need: 18 or higher (optional, for frontend)

# If you see version numbers, you're good!
# If not, install from:
# - Python: https://www.python.org/downloads/
# - Node: https://nodejs.org/
```

---

## 🗄️ Step 1: PostgreSQL Setup (3 minutes)

You need a database to store forms, documents, extracted data, etc.

### Option A: Already Have PostgreSQL?
Skip this and go to Step 2.

### Option B: Download & Install PostgreSQL

1. Go to: https://www.postgresql.org/download/windows/
2. Download the installer
3. Run it
4. When asked for password: use `autoform_pass`
5. Port: keep as `5432` (default)
6. Finish installation

### Create the Database

Open PowerShell and paste this:

```powershell
# Connect to PostgreSQL
psql -U postgres

# You'll be asked for password (default: postgres)
# Once connected, paste these commands:
```

Then in psql (copy-paste line by line):

```sql
CREATE DATABASE autoform_db;
CREATE USER autoform WITH PASSWORD 'autoform_pass';
GRANT ALL PRIVILEGES ON DATABASE autoform_db TO autoform;
\q
```

✅ **Verify it worked**:
```powershell
psql -U autoform -d autoform_db -c "SELECT 1"
# Should return: 1
```

---

## 🤖 Step 2: Ollama Setup (3-5 minutes)

Ollama runs the AI model locally on your computer (no APIs needed).

1. Download from: https://ollama.ai/download/windows
2. Run the installer
3. Ollama starts automatically
4. Download the LLM model:

```powershell
# This downloads the AI model (~4-5GB, takes 2-5 min)
ollama pull llama3

# You'll see progress bar: [====================] 100%
```

✅ **Verify it works**:
```powershell
curl http://localhost:11434/api/tags
# Should return: {"models": [...]}
```

---

## 💻 Step 3: Backend Setup (5 minutes)

Everything's already built. Just activate and run.

### 3a. Open PowerShell and Navigate

```powershell
cd "d:\Autoform builder\backend"
```

### 3b. Create Virtual Environment

```powershell
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# If you get an error about execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then run the Activate.ps1 line again
```

You should see `(venv)` in your prompt now.

### 3c. Install Dependencies

```powershell
# Make sure you see (venv) in the prompt
# Then:

pip install --upgrade pip
pip install -r requirements.txt

# This takes 3-5 minutes
# Wait for it to finish (don't interrupt)
```

### 3d. Create .env File

```powershell
# Copy the template
Copy-Item .env.example .env

# That's it! The defaults in .env are correct for local setup
```

### 3e. Create Database Tables

```powershell
# Run this one command
python -c "from app.core.database import Base, engine; Base.metadata.create_all(bind=engine); print('✓ Database tables created!')"

# Should print: ✓ Database tables created!
```

### 3f. START THE SERVER!

```powershell
python main.py

# You should see:
# INFO:     Application startup complete
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

🎉 **BACKEND IS NOW RUNNING!**

---

## ✅ Verify It Works

Open a **NEW** PowerShell window (keep the backend running in the first one):

```powershell
# Test 1: Health check
curl http://localhost:8000/health

# Test 2: Visit API docs in browser
# http://localhost:8000/docs
# (You'll see a beautiful interactive API documentation)
```

---

## 🧪 Quick Test: Register & Create Form

All in one PowerShell command:

```powershell
# 1. Register a user
$register = @{
    email = "test@example.com"
    username = "testuser"
    password = "testpass123"
} | ConvertTo-Json

Invoke-WebRequest -Uri "http://localhost:8000/auth/register" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $register

Write-Host "✓ User registered!"

# 2. Login to get token
$login = @{
    email = "test@example.com"
    password = "testpass123"
} | ConvertTo-Json

$loginResponse = Invoke-WebRequest -Uri "http://localhost:8000/auth/login" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $login

$token = ($loginResponse.Content | ConvertFrom-Json).access_token

Write-Host "✓ Logged in! Token: $token"

# 3. Create a form
$form = @{
    name = "Invoice Form"
    fields = @(
        @{ name = "invoice_number"; type = "text"; label = "Invoice #" }
        @{ name = "invoice_date"; type = "date"; label = "Date" }
        @{ name = "amount"; type = "number"; label = "Amount" }
    )
} | ConvertTo-Json

$formResponse = Invoke-WebRequest -Uri "http://localhost:8000/forms/" `
    -Method POST `
    -Headers @{"Authorization"="Bearer $token"; "Content-Type"="application/json"} `
    -Body $form

Write-Host "✓ Form created!"
Write-Host ($formResponse.Content | ConvertFrom-Json)
```

---

## 📚 What You Have Now

The complete backend system with:
- ✅ **API Server** running on port 8000
- ✅ **Database** storing everything
- ✅ **Authentication** working (login/register)
- ✅ **Form Management** (create, list, update forms)
- ✅ **Document Upload** (upload PDF/images/DOCX)
- ✅ **OCR** (extract text from documents)
- ✅ **Ollama Integration** (extract structured JSON with AI)
- ✅ **Auto-Fill** (map extracted data to form fields)
- ✅ **API Documentation** at http://localhost:8000/docs

---

## 🎯 Next Steps

### To Understand the System
👉 Read: **[backend-explanation.md](backend-explanation.md)**
(Explains everything in beginner-friendly detail)

### To See Full API Documentation  
👉 Visit: http://localhost:8000/docs
(Interactive Swagger UI - try all endpoints!)

### To Test Complete Workflow
👉 Follow: **[QUICKSTART_LOCAL.md](QUICKSTART_LOCAL.md)**
(Test upload → OCR → extraction → auto-fill)

### To Build Frontend (Optional)
👉 See: **[QUICKSTART_LOCAL.md](QUICKSTART_LOCAL.md#step-5-frontend-setup-optional)**

---

## 🚨 Common Issues

### "ModuleNotFoundError: No module named 'paddleocr'"
```powershell
# Make sure venv is activated (you should see (venv) in prompt)
# Then:
pip install -r requirements.txt --force-reinstall
```

### "could not connect to server: Connection refused"
```powershell
# PostgreSQL not running
# Start it:
# Windows: Services → postgresql → Right-click → Start
# Or restart PostgreSQL service
Start-Service postgresql-x64-15  # version may differ
```

### "Connection refused at http://localhost:11434"
```powershell
# Ollama not running
ollama serve
# And in another window:
ollama pull llama3
```

### "Port 8000 already in use"
```powershell
# Find what's using it
Get-NetTCPConnection -LocalPort 8000

# Kill the process
Stop-Process -Id [ProcessId] -Force
```

---

## 🎓 Learning Path

1. **Now**: Backend is running ✓
2. **Next**: Read [backend-explanation.md](backend-explanation.md) to understand how it works
3. **Then**: Try all API endpoints at http://localhost:8000/docs
4. **Then**: Test complete workflow with [QUICKSTART_LOCAL.md](QUICKSTART_LOCAL.md)
5. **Then**: Build frontend (optional)
6. **Then**: Add more features!

---

## 📊 Architecture (Simple View)

```
Your Browser
    ↓ (HTTP requests)
http://localhost:8000 (FastAPI Backend)
    ↓ (queries)
PostgreSQL Database (http://localhost:5432)

+ Ollama (http://localhost:11434)
+ PaddleOCR (local ML model)
+ Sentence Transformers (local embeddings)
```

All running locally on your machine. No cloud APIs. No costs. Full privacy.

---

## ✨ You're Ready!

**Follow these steps in order**:

1. ✅ PostgreSQL setup (3 min)
2. ✅ Ollama setup (3-5 min)
3. ✅ Backend setup (5 min)
4. ✅ Run `python main.py`
5. ✅ Visit http://localhost:8000/docs

**Total time: ~15 minutes**

🚀 **START NOW!** Go to **Step 1: PostgreSQL Setup** ⬆️

---

**Questions?** Check:
- [backend-explanation.md](backend-explanation.md) - Detailed guide
- [QUICKSTART_LOCAL.md](QUICKSTART_LOCAL.md) - Step-by-step testing
- http://localhost:8000/docs - Interactive API documentation
