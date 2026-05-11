# Autoform Builder - AI-Powered Dynamic Form Builder

A fully open-source, locally-run AI-powered form builder system that automatically extracts structured data from documents and populates forms intelligently.

## Features

- **Document Upload**: Support PDF, images (JPG, PNG), and DOCX formats
- **OCR Extraction**: Extract text using PaddleOCR or Tesseract
- **AI Extraction**: Convert OCR text to structured JSON using Ollama + Llama 3/Mistral
- **Dynamic Forms**: Create customizable forms with multiple field types
- **Auto-Fill**: Intelligent field mapping and auto-population based on extracted data
- **Semantic Matching**: Field mapping using embeddings and Sentence Transformers
- **User Authentication**: JWT-based auth with role-based access (Admin/User)
- **100% Open Source**: No proprietary APIs or external services required
- **Privacy-Focused**: All processing happens locally, no data sent to external services

## Tech Stack

### Frontend
- **Next.js 15**: React framework for production
- **TypeScript**: Type-safe development
- **TailwindCSS**: Utility-first styling
- **ShadCN UI**: Pre-built accessible components
- **React Hook Form**: Efficient form state management
- **Zod**: TypeScript-first schema validation
- **Axios**: HTTP client for API communication

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database with PGVector extension
- **SQLAlchemy**: ORM for database interactions
- **Alembic**: Database migration tool
- **Pydantic**: Data validation
- **JWT**: Secure authentication

### AI & OCR
- **Ollama**: Local LLM runtime
- **Llama 3/Mistral**: Open-source language models
- **PaddleOCR**: Superior OCR for document images
- **Tesseract**: Alternative OCR engine
- **Sentence Transformers**: Semantic similarity embeddings
- **PGVector**: Vector database for similarity search

### Queue & Async
- **Celery**: Distributed task queue
- **Redis**: Message broker and cache

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (Next.js)                       │
│              Dashboard | Form Builder | Upload               │
└─────────────────────────────────────────────────────────────┘
                              ↓ HTTP/REST
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│   Routes | Services | Models | Repositories | Core          │
└─────────────────────────────────────────────────────────────┘
                    ↓              ↓              ↓
         ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
         │  PostgreSQL  │  │  PGVector    │  │    Redis     │
         │   Database   │  │   Embeddings │  │   Cache      │
         └──────────────┘  └──────────────┘  └──────────────┘

┌─────────────────────────────────────────────────────────────┐
│                  AI Services (Local)                         │
│    Ollama (Llama 3/Mistral) | PaddleOCR | Tesseract         │
└─────────────────────────────────────────────────────────────┘
```

## Project Structure

```
autoform-builder/
├── frontend/                     # Next.js frontend
│   ├── src/
│   │   ├── app/                 # Next.js app directory
│   │   ├── components/          # React components
│   │   ├── context/             # Auth & Form context
│   │   ├── services/            # API client
│   │   ├── types/               # TypeScript types
│   │   └── lib/                 # Utilities
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── backend/                      # FastAPI backend
│   ├── app/
│   │   ├── core/                # Config, database, security
│   │   ├── models/              # SQLAlchemy models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── routes/              # API endpoints
│   │   ├── services/            # Business logic
│   │   │   ├── ocr_service.py
│   │   │   ├── ollama_service.py
│   │   │   └── field_mapping_service.py
│   │   ├── repositories/        # Data access layer
│   │   ├── utils/               # Utilities
│   │   └── main.py
│   ├── migrations/              # Alembic migrations
│   ├── uploads/                 # Uploaded files
│   ├── requirements.txt
│   ├── .env.example
│   ├── Dockerfile
│   └── main.py                  # Entry point
│
├── shared/                       # Shared types and utilities
│   └── types.ts
│
├── docs/                         # Documentation
│   ├── API.md
│   ├── SETUP.md
│   └── ARCHITECTURE.md
│
├── docker-compose.yml           # Full stack Docker setup
└── README.md
```

## Prerequisites

- **Docker & Docker Compose** (recommended) OR
- **Python 3.11+** for backend
- **Node.js 18+** for frontend
- **PostgreSQL 14+**
- **Redis 7+**
- **Ollama** (for AI extraction)

## Installation

### Option 1: Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/autoform-builder.git
cd autoform-builder

# Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start services
docker-compose up -d

# Wait for services to be ready (2-3 minutes)
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# Backend API docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure .env
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
alembic upgrade head

# Start FastAPI server
python main.py
# Server will be at http://localhost:8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Copy environment file
cp .env.example .env.local

# Start development server
npm run dev
# App will be at http://localhost:3000
```

#### Install & Run Ollama

```bash
# Download and install Ollama from https://ollama.ai
# Or on Linux:
curl https://ollama.ai/install.sh | sh

# Pull model (first time, large download ~4GB for Llama 3)
ollama pull llama3

# Ollama will run on http://localhost:11434
# To keep it running in background:
ollama serve
```

#### Database Setup (PostgreSQL)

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

## Configuration

### Backend (.env)

```env
# Database
DATABASE_URL=postgresql://autoform:autoform_pass@localhost:5432/autoform_db

# JWT
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3

# OCR
OCR_ENGINE=paddleocr  # or tesseract

# Redis
REDIS_URL=redis://localhost:6379/0

# File Upload
UPLOAD_DIRECTORY=./uploads
MAX_UPLOAD_SIZE_MB=50

# Environment
ENVIRONMENT=development
DEBUG=True
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Usage

### 1. Register & Login

- Visit http://localhost:3000
- Create account or login

### 2. Create Form

- Go to Dashboard → Create Form
- Add fields with mapping keys
- Save form

### 3. Upload Document

- Dashboard → Upload Document
- Select PDF, image, or DOCX

### 4. Extract Data

- Click "Extract" on uploaded document
- System runs OCR + AI extraction
- Review extracted JSON

### 5. Auto-Fill Form

- Select form to fill
- System maps extracted fields to form fields
- Review and edit auto-filled data
- Submit

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/me` - Get current user

### Documents
- `POST /documents/upload` - Upload document
- `POST /documents/extract/{document_id}` - Extract from document
- `GET /documents/extraction/{document_id}` - Get extraction results

### Forms
- `POST /forms/` - Create form
- `GET /forms/{form_id}` - Get form
- `GET /forms/` - List all forms
- `PUT /forms/{form_id}` - Update form

### Submissions
- `POST /submissions/` - Create submission
- `GET /submissions/{submission_id}` - Get submission
- `GET /submissions/form/{form_id}` - Get form submissions
- `POST /submissions/extract` - Extract with Ollama
- `POST /submissions/auto-fill/{document_id}/{form_id}` - Auto-fill form

See [API Documentation](docs/API.md) for detailed endpoint information.

## Development

### Backend Development

```bash
cd backend

# Activate venv
source venv/bin/activate

# Format code
black .

# Run linting
pylint app/

# Type checking
mypy app/

# Run tests
pytest

# Create migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

### Frontend Development

```bash
cd frontend

# Format code
npx prettier --write .

# Lint
npm run lint

# Type check
npm run type-check

# Build
npm run build
```

## Deployment

See [Deployment Guide](docs/DEPLOYMENT.md) for production deployment instructions.

## Database Migrations

```bash
cd backend

# Create new migration
alembic revision --autogenerate -m "add_new_table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1

# Show current version
alembic current
```

## Performance Optimization

1. **Database**:
   - Create indexes on frequently queried fields
   - Use PGVector for semantic search
   - Connection pooling with SQLAlchemy

2. **Caching**:
   - Redis caching for form definitions
   - Cache embeddings for semantic matching

3. **Processing**:
   - Celery for async document processing
   - Background jobs for OCR + extraction
   - Batch processing for large documents

4. **Frontend**:
   - Next.js image optimization
   - Code splitting and lazy loading
   - SWR for data fetching with caching

## Troubleshooting

### Ollama Connection Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

### Database Connection Issues
```bash
# Test PostgreSQL connection
psql -U autoform -d autoform_db -h localhost

# Check if postgres is running
sudo systemctl status postgresql
```

### API Not Working
```bash
# Check backend logs
docker logs autoform-backend

# Check if backend is running
curl http://localhost:8000/health
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support & Documentation

- [API Documentation](docs/API.md)
- [Architecture Guide](docs/ARCHITECTURE.md)
- [Setup Guide](docs/SETUP.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## Roadmap

- [ ] Form versioning and rollback
- [ ] Advanced field validations
- [ ] PDF signature field support
- [ ] Bulk document processing
- [ ] Custom LLM prompt templates
- [ ] Field confidence visualization
- [ ] Real-time WebSocket updates
- [ ] Mobile app support
- [ ] Multi-language support
- [ ] Export to CSV/Excel

## Technology Choices

**Why Ollama?**
- ✅ Completely local, no internet required
- ✅ 100% open source
- ✅ No API costs
- ✅ Full data privacy
- ✅ Customizable models
- ✅ Easy to self-host

**Why PostgreSQL + PGVector?**
- ✅ Powerful relational database
- ✅ Native vector search with PGVector
- ✅ Open source and free
- ✅ Excellent performance
- ✅ Great tooling ecosystem

**Why FastAPI?**
- ✅ Modern, fast Python framework
- ✅ Type hints for safety
- ✅ Automatic API documentation
- ✅ Built-in async support
- ✅ Easy dependency injection

**Why Next.js?**
- ✅ Production-ready React framework
- ✅ Server-side rendering capabilities
- ✅ Excellent developer experience
- ✅ Built-in optimization
- ✅ Great TypeScript support

## Performance Metrics

- **Document Processing**: ~5-30 seconds (varies by size)
- **OCR Extraction**: ~2-10 seconds
- **AI Extraction**: ~5-15 seconds (Ollama dependent)
- **Field Mapping**: <1 second
- **API Response Time**: <500ms average

## Security

- JWT authentication with configurable expiry
- CORS middleware for cross-origin protection
- Secure password hashing with bcrypt
- SQL injection prevention with SQLAlchemy ORM
- HTTPS support for production
- Environment-based configuration

---

**Built with ❤️ for privacy-conscious form automation**
