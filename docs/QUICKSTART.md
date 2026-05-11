# Quick Start Guide

## Prerequisites

- Docker & Docker Compose (easiest)
- OR: Python 3.11+, Node.js 18+, PostgreSQL 14+, Ollama

## Option 1: Docker Setup (5 minutes)

### Step 1: Clone and Configure
```bash
# Clone repository
git clone <repository-url>
cd autoform-builder

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

### Step 2: Start Services
```bash
# Start all services
docker-compose up -d

# Wait for services to initialize (2-3 minutes)
docker-compose logs -f
```

### Step 3: Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

### Step 4: Try It Out
1. Register an account at http://localhost:3000/register
2. Login at http://localhost:3000/login
3. Create a test form
4. Upload a sample document
5. Extract data
6. Auto-fill form

---

## Option 2: Manual Setup

### Backend Setup

```bash
# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure database (PostgreSQL)
# Update DATABASE_URL in .env

# Create .env file
cp .env.example .env
# Edit .env with your settings

# Run migrations
alembic upgrade head

# Start server
python main.py
```

### Frontend Setup

```bash
# Install dependencies
cd frontend
npm install

# Create environment file
cp .env.example .env.local

# Start dev server
npm run dev
```

### Install Ollama

```bash
# Option 1: Download from https://ollama.ai
# Option 2: On Linux
curl https://ollama.ai/install.sh | sh

# Run Ollama
ollama serve

# In another terminal, pull a model
ollama pull llama3
```

### Database Setup

```bash
# Create database
createdb autoform_db

# Create user
createuser autoform

# Set password
ALTER USER autoform WITH PASSWORD 'autoform_pass';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE autoform_db TO autoform;
```

---

## Troubleshooting

### Docker Issues

**Containers not starting?**
```bash
# Check logs
docker-compose logs backend
docker-compose logs frontend
docker-compose logs postgres

# Restart
docker-compose restart

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

**Database connection error?**
```bash
# Make sure postgres is healthy
docker-compose ps

# Check if database exists
docker-compose exec postgres psql -U autoform -d autoform_db -c "\dt"
```

### Backend Issues

**Ollama connection error?**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
# Make sure ollama serve is running
```

**OCR not working?**
```bash
# Make sure Python dependencies are installed
pip install paddleocr pytesseract

# Check OCR engine setting in .env
OCR_ENGINE=paddleocr  # or tesseract
```

### Frontend Issues

**Blank page or 404?**
```bash
# Clear Next.js cache
rm -rf .next
npm run dev
```

**API not responding?**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check frontend .env.local has correct API URL
NEXT_PUBLIC_API_URL=http://localhost:8000
```

---

## Testing the API

### Using cURL

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# Login
TOKEN=$(curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }' | jq -r '.access_token')

# Create form
curl -X POST http://localhost:8000/forms/ \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Form",
    "description": "Testing",
    "schema": {},
    "fields": []
  }'
```

### Using Swagger UI
Visit http://localhost:8000/docs to try endpoints interactively

---

## Sample Workflow

1. **Upload Document**
   - Drag PDF/image/DOCX to upload widget
   - Document is saved and gets an ID

2. **Extract Data**
   - Click "Extract" button
   - System runs OCR (2-10 seconds)
   - OCR runs AI extraction (5-15 seconds)
   - Review extracted JSON

3. **Create Form**
   - Go to "Create Form" tab
   - Add fields with mapping keys
   - Save form

4. **Auto-Fill**
   - Select form and document
   - Click "Auto-Fill"
   - System maps extracted fields to form fields
   - Review and edit values

5. **Submit**
   - Validate form data
   - Submit form

---

## Performance Tips

### Optimize OCR
- Use good quality documents (300+ DPI for scans)
- Ensure proper lighting (not too dark/bright)
- Use landscape orientation for better results

### Optimize AI Extraction
- Use simpler model (Mistral 7B) for faster results
- Use Llama 3 for better accuracy
- Reduce temperature (0.1) for deterministic output

### Database Performance
- Keep uploads directory on fast storage (SSD)
- Regular backups of PostgreSQL
- Monitor disk space for document storage

---

## Next Steps

1. [Read Full Documentation](../README.md)
2. [API Reference](API.md)
3. [Architecture Guide](ARCHITECTURE.md)
4. [Deployment Guide](DEPLOYMENT.md)

---

## Support

- Check [README.md](../README.md) for detailed setup
- Review [API.md](API.md) for API endpoints
- See [ARCHITECTURE.md](ARCHITECTURE.md) for system design

Enjoy building forms with AI! 🚀
