# Local MVP Setup - Get Running in 15 Minutes

**Goal**: Get the full workflow working locally ASAP (no Docker, just raw speed).

---

## ⏰ Timeline: 15-20 Minutes Total

- 2 min: Install prerequisites
- 3 min: Setup PostgreSQL
- 3 min: Setup Ollama + download model
- 5 min: Setup backend
- 2 min: Test backend
- Optional: Setup frontend

---

## Prerequisites Check

✅ Already installed?
```powershell
python --version     # Should be 3.10+
node --version       # Should be 18+
```

❌ Need to install:
```powershell
# PostgreSQL: https://www.postgresql.org/download/windows/
# Ollama: https://ollama.ai/download/windows
# Git: https://git-scm.com/download/win
```

---

## Step 1: Setup PostgreSQL (3 minutes)

### Option A: Windows Installer (Easiest)
```
1. Download from: https://www.postgresql.org/download/windows/
2. Run installer
3. Choose password: "autoform_pass" (matching .env.example)
4. Port: 5432 (default)
5. Finish installation
```

### Option B: Windows Services (If already installed)
```powershell
# Start PostgreSQL if not running
Get-Service postgresql-x64*  # Check status

# If not running:
Start-Service postgresql-x64-15  # (version may differ)
```

### Create Database & User

```powershell
# Connect to PostgreSQL
psql -U postgres

# In psql prompt (password: postgres by default):
```

```sql
-- Create database
CREATE DATABASE autoform_db;

-- Create user
CREATE USER autoform WITH PASSWORD 'autoform_pass';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE autoform_db TO autoform;

-- Verify
\l  # List databases
\du # List users

-- Exit
\q
```

✅ **Verify it worked**:
```powershell
psql -U autoform -d autoform_db -c "SELECT 1"
# Should return: 1 row
```

---

## Step 2: Setup Ollama (3 minutes)

### Install & Download Model

```powershell
# 1. Download installer: https://ollama.ai/download/windows
# 2. Run installer (this auto-starts Ollama service)
# 3. Open PowerShell and pull the model

ollama pull llama3

# This downloads ~4-5GB (takes 2-5 min depending on internet)
# You'll see: "[====================] 100% 4.0GB"
```

✅ **Verify it works**:
```powershell
# Test Ollama API
curl http://localhost:11434/api/tags

# Should return: {"models": [...]}
```

---

## Step 3: Setup Backend (5 minutes)

### Create Python Virtual Environment

```powershell
# Navigate to backend folder
cd "d:\Autoform builder\backend"

# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# If you get error about execution policy:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
# Then try activate again
```

### Install Dependencies

```powershell
# Make sure you're in: d:\Autoform builder\backend
# And venv is activated (you should see (venv) in prompt)

pip install --upgrade pip

pip install -r requirements.txt

# This takes 3-5 minutes (lots of ML packages)
# Watch for any errors - note them!
```

### Setup Environment File

```powershell
# Copy .env.example to .env
Copy-Item .env.example .env

# Edit .env and verify these values:
notepad .env
```

**Check these values in .env**:
```
DATABASE_URL=postgresql://autoform:autoform_pass@localhost:5432/autoform_db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3
OCR_ENGINE=paddleocr
UPLOAD_DIRECTORY=./uploads
MAX_UPLOAD_SIZE_MB=50
ENVIRONMENT=development
DEBUG=True
```

### Create Tables in Database

```powershell
# While in: d:\Autoform builder\backend
# And venv is activated

# Run this Python script to create tables:
python -c "
from app.core.database import Base, engine
Base.metadata.create_all(bind=engine)
print('✓ Database tables created!')
"

# Verify it worked:
psql -U autoform -d autoform_db -c "\dt"
# Should show: forms, users, documents, extracted_data, submissions, etc.
```

### Start Backend Server

```powershell
# Make sure you're in: d:\Autoform builder\backend
# And venv is activated

python main.py

# You should see:
# INFO:     Application startup complete
# INFO:     Uvicorn running on http://0.0.0.0:8000
```

✅ **Verify it's running**:
Open new PowerShell window:
```powershell
curl http://localhost:8000/health
# Should return: {"status": "ok"}

# Or visit in browser:
# http://localhost:8000/docs  (Swagger UI)
```

---

## Step 4: Test Backend APIs (2 minutes)

### Test 1: Health Check
```powershell
curl http://localhost:8000/health
# Returns: {"status": "ok"}
```

### Test 2: Register User

```powershell
$body = @{
    email = "test@example.com"
    username = "testuser"
    password = "testpass123"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:8000/auth/register" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$response.Content | ConvertFrom-Json | ConvertTo-Json

# Should return user info
```

### Test 3: Login

```powershell
$body = @{
    email = "test@example.com"
    password = "testpass123"
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:8000/auth/login" `
    -Method POST `
    -Headers @{"Content-Type"="application/json"} `
    -Body $body

$token = ($response.Content | ConvertFrom-Json).access_token

Write-Host "Your token: $token"
```

Store the token for next tests.

### Test 4: Create Form

```powershell
# Replace $token with actual token from login
$token = "YOUR_TOKEN_HERE"

$body = @{
    name = "Invoice Form"
    fields = @(
        @{ name = "invoice_number"; type = "text"; label = "Invoice #" }
        @{ name = "invoice_date"; type = "date"; label = "Date" }
        @{ name = "amount"; type = "number"; label = "Amount" }
    )
} | ConvertTo-Json

$response = Invoke-WebRequest -Uri "http://localhost:8000/forms/" `
    -Method POST `
    -Headers @{"Authorization"="Bearer $token"; "Content-Type"="application/json"} `
    -Body $body

$form = $response.Content | ConvertFrom-Json
$formId = $form.id

Write-Host "Created form with ID: $formId"
```

---

## Step 5: Test Complete Workflow (Optional but Recommended)

### Test OCR + Ollama Extraction

**Create a test image first**:
1. Take a photo of an invoice or document
2. Save as: `d:\Autoform builder\backend\test_invoice.jpg`

**Test extraction**:
```powershell
# In new PowerShell, from backend folder

# 1. Upload document
$token = "YOUR_TOKEN_HERE"
$formId = 1  # From previous test

$file = "test_invoice.jpg"
$uri = "http://localhost:8000/documents/upload?form_id=$formId"

$response = Invoke-WebRequest -Uri $uri `
    -Method POST `
    -Headers @{"Authorization"="Bearer $token"} `
    -InFile $file -Form @{file=Get-Item $file}

$doc = $response.Content | ConvertFrom-Json
$docId = $doc.document_id

Write-Host "Uploaded document with ID: $docId"

# 2. Extract text (OCR)
$uri = "http://localhost:8000/documents/extract/$docId"

$response = Invoke-WebRequest -Uri $uri `
    -Method POST `
    -Headers @{"Authorization"="Bearer $token"}

$extractResult = $response.Content | ConvertFrom-Json

Write-Host "Extracted text:"
Write-Host $extractResult.raw_text

# 3. Auto-fill form
$uri = "http://localhost:8000/submissions/auto-fill/$docId/$formId"

$response = Invoke-WebRequest -Uri $uri `
    -Method GET `
    -Headers @{"Authorization"="Bearer $token"}

$autoFill = $response.Content | ConvertFrom-Json

Write-Host "Auto-filled data:"
Write-Host ($autoFill | ConvertTo-Json)
```

---

## Frontend Setup (Optional - Backend works without it)

### Only if you want to test the UI

```powershell
# In new terminal
cd "d:\Autoform builder\frontend"

# Install dependencies
npm install

# Create .env.local
Copy-Item .env.example .env.local

# Start dev server
npm run dev

# Frontend runs at: http://localhost:3000
```

---

## 🎉 Success Checklist

✅ PostgreSQL running and database created
✅ Ollama running with llama3 model
✅ Backend server running on :8000
✅ /health endpoint returns 200
✅ Can register and login users
✅ Can create forms
✅ Can upload documents
✅ Can extract text with OCR
✅ Can extract JSON with Ollama
✅ Can auto-fill forms

---

## 🚨 Troubleshooting

### PostgreSQL Won't Connect
```powershell
# Check if running
Get-Service postgresql*

# Start if needed
Start-Service postgresql-x64-15

# Verify with:
psql -U postgres -c "SELECT 1"
```

### Ollama Not Responding
```powershell
# Check if running
Get-Process ollama

# Restart it
$ollama = Get-Process ollama
Stop-Process $ollama.Id
Start-Sleep -Seconds 2
ollama serve

# Test with:
curl http://localhost:11434/api/tags
```

### Python Module Errors
```powershell
# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Reinstall requirements
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall

# Check for specific errors
pip install -r requirements.txt -vv
```

### PaddleOCR Download Issues
```powershell
# If PaddleOCR fails to download models:
python -c "
from paddleocr import PaddleOCR
ocr = PaddleOCR(use_angle_cls=True, lang='en')
print('✓ PaddleOCR initialized')
"

# Wait 2-3 minutes for model download (large files)
```

### Port 8000 Already in Use
```powershell
# Find what's using it
Get-NetTCPConnection -LocalPort 8000

# Kill the process
Stop-Process -Id 12345  # Replace with actual ID
```

---

## API Documentation

Once backend is running:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Next Steps

1. ✅ Backend running
2. ✅ Test complete workflow
3. 🔄 Build frontend (next phase)
4. 🔄 Add more features
5. 🔄 Deploy with Docker

---

## Quick Commands Reference

```powershell
# Terminal 1: Backend
cd "d:\Autoform builder\backend"
.\venv\Scripts\Activate.ps1
python main.py

# Terminal 2: Frontend (if running)
cd "d:\Autoform builder\frontend"
npm run dev

# Terminal 3: Tests
curl http://localhost:8000/health
curl http://localhost:8000/docs

# Terminal 4: Database
psql -U autoform -d autoform_db
```

---

## Understanding What's Happening

- **main.py** - Starts FastAPI server on port 8000
- **app/routes/** - API endpoints you're calling
- **app/services/** - OCR, Ollama, field mapping logic
- **app/models/** - Database tables
- **uploads/** - Stores uploaded files

See **backend-explanation.md** for complete details!

---

Ready? Start with **Step 1: PostgreSQL Setup** above! 🚀
