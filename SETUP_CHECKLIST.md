# Setup Checklist

## Pre-Installation Requirements

- [ ] Python 3.11+ installed
- [ ] Node.js 18+ installed
- [ ] Git installed
- [ ] Docker & Docker Compose installed (optional but recommended)
- [ ] PostgreSQL 14+ installed (if not using Docker)
- [ ] Redis 7+ installed (if not using Docker)

## Installation Steps

### Option A: Docker Setup (Recommended)

- [ ] Clone repository: `git clone <repo-url>`
- [ ] Navigate to project: `cd autoform-builder`
- [ ] Copy backend env: `cp backend/.env.example backend/.env`
- [ ] Copy frontend env: `cp frontend/.env.example frontend/.env.local`
- [ ] Start services: `docker-compose up -d`
- [ ] Wait 2-3 minutes for full startup
- [ ] Verify backend: `curl http://localhost:8000/health`
- [ ] Verify frontend: Open http://localhost:3000 in browser
- [ ] Test API docs: Visit http://localhost:8000/docs

### Option B: Manual Setup

**Backend**
- [ ] Navigate to backend: `cd backend`
- [ ] Create venv: `python -m venv venv`
- [ ] Activate venv: `source venv/bin/activate` (or `venv\Scripts\activate` on Windows)
- [ ] Install deps: `pip install -r requirements.txt`
- [ ] Create .env: `cp .env.example .env`
- [ ] Configure database URL in .env
- [ ] Run migrations: `alembic upgrade head`
- [ ] Start server: `python main.py`
- [ ] Verify: `curl http://localhost:8000/health`

**Frontend**
- [ ] Navigate to frontend: `cd frontend`
- [ ] Create .env.local: `cp .env.example .env.local`
- [ ] Install deps: `npm install`
- [ ] Start dev server: `npm run dev`
- [ ] Verify: Open http://localhost:3000

**Database (PostgreSQL)**
- [ ] Create database: `createdb autoform_db`
- [ ] Create user: `createuser autoform`
- [ ] Set password: `ALTER USER autoform WITH PASSWORD 'autoform_pass';`
- [ ] Grant privileges: `GRANT ALL PRIVILEGES ON DATABASE autoform_db TO autoform;`

**Ollama**
- [ ] Download & install from https://ollama.ai
- [ ] Run: `ollama serve`
- [ ] In new terminal: `ollama pull llama3`
- [ ] Verify: `curl http://localhost:11434/api/tags`

## Configuration

- [ ] Backend .env configured
- [ ] Frontend .env.local configured
- [ ] Database credentials correct
- [ ] Ollama running and model pulled
- [ ] All services accessible:
  - [ ] Frontend: http://localhost:3000
  - [ ] Backend: http://localhost:8000
  - [ ] API Docs: http://localhost:8000/docs

## Testing

- [ ] Register new account at http://localhost:3000/register
- [ ] Login with credentials
- [ ] Create a test form
- [ ] Upload a test document (PDF/image/DOCX)
- [ ] Extract from document
- [ ] View extracted JSON
- [ ] Verify confidence scores
- [ ] Test auto-fill functionality

## Post-Installation

- [ ] Review API documentation at http://localhost:8000/docs
- [ ] Read [README.md](README.md)
- [ ] Review [ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [ ] Check database: `psql -U autoform -d autoform_db -c "\dt"`
- [ ] Review logs: `docker-compose logs -f` (if using Docker)

## Common Issues

If something doesn't work:

- [ ] Check all prerequisites are installed
- [ ] Verify all services are running
- [ ] Check .env files are properly configured
- [ ] Review logs for error messages
- [ ] Ensure port conflicts don't exist
- [ ] See [README.md](README.md) Troubleshooting section

## Next Steps

After successful setup:

1. Explore the API with Swagger UI
2. Build and test your forms
3. Upload sample documents
4. Test the extraction pipeline
5. Try auto-fill functionality
6. Review the code structure
7. Plan your enhancements

## Support Resources

- [README.md](README.md) - Full documentation
- [QUICKSTART.md](docs/QUICKSTART.md) - Fast setup
- [API.md](docs/API.md) - API reference
- [ARCHITECTURE.md](docs/ARCHITECTURE.md) - System design
- [PROJECT_STATUS.md](PROJECT_STATUS.md) - Current status

---

**Status**: Ready to proceed once you check off the items above
