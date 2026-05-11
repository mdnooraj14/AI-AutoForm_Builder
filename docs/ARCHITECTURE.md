# Architecture Guide

## System Architecture

### High-Level Flow

```
┌──────────────────┐
│   User Uploads   │
│   Document       │
└────────┬─────────┘
         │ (PDF/Image/DOCX)
         ▼
┌──────────────────┐
│ File Validation  │
│ & Storage        │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ OCR Pipeline     │
│ (PaddleOCR/      │
│  Tesseract)      │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Extract Text     │
│ Clean & Preprocess
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ AI Extraction    │
│ (Ollama LLM)     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Structured JSON  │
│ + Confidence     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Field Mapping    │
│ (Semantic Match) │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Auto-Fill Form   │
│ with Extracted   │
│ Data             │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ User Review &    │
│ Edit             │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Submit Form      │
└──────────────────┘
```

## Component Architecture

### Backend Components

```
┌─────────────────────────────────────────┐
│           FastAPI Application            │
├─────────────────────────────────────────┤
│                                         │
│  Routes Layer (API Endpoints)           │
│  ├── /auth                              │
│  ├── /documents                         │
│  ├── /forms                             │
│  └── /submissions                       │
│                                         │
│  Services Layer (Business Logic)        │
│  ├── OCRService                         │
│  ├── OllamaService                      │
│  ├── FieldMappingService                │
│  └── FileUploadHandler                  │
│                                         │
│  Repository Layer (Data Access)         │
│  ├── UserRepository                     │
│  ├── FormRepository                     │
│  ├── DocumentRepository                 │
│  ├── ExtractionRepository                │
│  └── SubmissionRepository               │
│                                         │
│  Models Layer (Database Models)         │
│  ├── User                               │
│  ├── Form                               │
│  ├── FormField                          │
│  ├── UploadedDocument                   │
│  ├── ExtractedData                      │
│  ├── Submission                         │
│  └── ExtractionLog                      │
│                                         │
│  Core (Config, Security, Database)      │
│  ├── Configuration                      │
│  ├── Database Connection                │
│  ├── JWT Security                       │
│  └── Password Hashing                   │
│                                         │
└─────────────────────────────────────────┘
```

### Frontend Components

```
┌──────────────────────────────────────────┐
│         Next.js Application               │
├──────────────────────────────────────────┤
│                                          │
│  Pages (Server & Client)                 │
│  ├── /                     (Home)         │
│  ├── /login                (Login Page)   │
│  ├── /register             (Register Page)
│  └── /dashboard            (Main App)     │
│                                          │
│  Components (React)                      │
│  ├── LoginForm                           │
│  ├── RegisterForm                        │
│  ├── DocumentUpload                      │
│  ├── FormBuilder                         │
│  └── DynamicForm (TBD)                   │
│                                          │
│  Context (State Management)              │
│  ├── AuthContext                         │
│  └── FormContext                         │
│                                          │
│  Services (API Client)                   │
│  ├── APIClient                           │
│  └── Hooks (TBD)                         │
│                                          │
│  Types (TypeScript)                      │
│  └── API & Domain Types                  │
│                                          │
└──────────────────────────────────────────┘
```

## Data Flow

### Document Extraction Flow

```
User Action: Upload Document
        │
        ▼
API Route: POST /documents/upload
        │
        ▼
FileUploadHandler.save_file()
        │
        ├─► Save to disk
        ├─► Generate file_id
        └─► Store metadata in DB
        │
        ▼
Response: DocumentUploadResponse
        │
        ├─► document_id
        ├─► status: "uploaded"
        └─► file metadata
        
User Action: Extract from Document
        │
        ▼
API Route: POST /documents/extract/{document_id}
        │
        ▼
Update Document Status: "processing"
        │
        ▼
OCRService.extract_text(file_path, file_type)
        │
        ├─► Detect file type
        ├─► Apply preprocessing
        │   ├─► Grayscale conversion
        │   ├─► Noise reduction
        │   └─► Thresholding
        └─► Run OCR engine
            ├─► PaddleOCR preferred
            └─► Fallback to Tesseract
        │
        ▼
Raw OCR Text
        │
        ▼
ExtractionRepository.create()
        │
        └─► Store raw_text in DB
        
Update Document Status: "completed"
        │
        ▼
Response: ExtractedDataResponse
        │
        ├─► raw_text
        ├─► structured_data (initially empty)
        ├─► confidence_score
        └─► processing_time
```

### AI Extraction Flow

```
Extracted OCR Text
        │
        ▼
OllamaService.extract_structured_data()
        │
        ├─► Build extraction prompt
        ├─► Add expected fields (optional)
        └─► Format full prompt
        │
        ▼
API Call: POST localhost:11434/api/generate
        │
        ├─► Model: Llama 3 / Mistral
        ├─► Temperature: 0.1 (deterministic)
        ├─► Timeout: 120 seconds
        └─► Stream: False
        │
        ▼
LLM Response (raw text with JSON)
        │
        ▼
_parse_json_from_response()
        │
        ├─► Find first { and last }
        ├─► Extract JSON substring
        └─► Parse JSON
        │
        ▼
_calculate_confidence()
        │
        ├─► Check for null fields
        ├─► Weight confidence score
        │   ├─► 1.0 = all fields filled
        │   ├─► 0.8 = some null fields
        │   └─► 0.5 = many null fields
        └─► Return score (0-1)
        │
        ▼
Response: OllamaExtractionResponse
        │
        ├─► extracted_data (JSON)
        ├─► confidence_score (float)
        └─► raw_response (string)
```

### Field Mapping Flow

```
Extracted JSON + Form Fields
        │
        ▼
FieldMappingService.map_fields()
        │
        ├─► For each form field:
        │   │
        │   ├─► Try EXACT matching
        │   │   └─► mapping_key in extracted_data?
        │   │       ├─► YES: confidence = 1.0
        │   │       └─► NO: continue
        │   │
        │   ├─► Try SYNONYM matching
        │   │   └─► Any synonym in extracted_data?
        │   │       ├─► YES: confidence = 0.9
        │   │       └─► NO: continue
        │   │
        │   └─► Try SEMANTIC matching
        │       ├─► Encode field name (Sentence Transformer)
        │       ├─► Encode each extracted key
        │       ├─► Calculate cosine similarity
        │       └─► Best match confidence ≥ 0.6?
        │           ├─► YES: use confidence score
        │           └─► NO: no match
        │
        ▼
Mapped Fields
        │
        ├─► field_1: {value, confidence, mapping_type}
        ├─► field_2: {value, confidence, mapping_type}
        └─► ...
        │
        ▼
Response: Auto-Fill Payload
```

## Database Schema

### Core Tables

```sql
users
├── id (PK)
├── email (UNIQUE)
├── username (UNIQUE)
├── hashed_password
├── full_name
├── role (enum: admin, user)
├── is_active
├── created_at
└── updated_at

forms
├── id (PK)
├── title
├── description
├── version
├── schema (JSON)
├── created_by_id (FK: users)
├── is_active
├── created_at
└── updated_at

form_fields
├── id (PK)
├── form_id (FK: forms)
├── field_name
├── field_type
├── label
├── placeholder
├── required
├── validation_rules (JSON)
├── default_value
├── mapping_key
├── order
├── visible
├── created_at
└── updated_at

uploaded_documents
├── id (PK)
├── file_name
├── file_path
├── file_type
├── file_size
├── uploaded_by_id (FK: users)
├── status (enum: uploaded, processing, completed, failed)
├── created_at
└── updated_at

extracted_data
├── id (PK)
├── document_id (FK: uploaded_documents)
├── raw_text
├── structured_data (JSON)
├── confidence_score
├── processing_time
├── created_at
└── updated_at

submissions
├── id (PK)
├── form_id (FK: forms)
├── document_id (FK: uploaded_documents, nullable)
├── submitted_by_id (FK: users)
├── form_data (JSON)
├── status (enum: draft, submitted, approved, rejected)
├── notes
├── created_at
└── updated_at

extraction_logs
├── id (PK)
├── document_id (FK: uploaded_documents)
├── stage (ocr, extraction, validation)
├── status (pending, processing, completed, failed)
├── message
├── error_details (JSON)
└── created_at

field_mappings
├── id (PK)
├── field_id (FK: form_fields)
├── extracted_key
├── confidence_score
├── mapping_type (exact, synonym, semantic)
└── created_at
```

## API Communication

### Request Flow

```
Browser Request
        │
        ▼
Next.js Client (Middleware)
        │
        ├─► Add Authorization header
        ├─► Validate request data
        └─► Add Content-Type
        │
        ▼
HTTP Request → FastAPI
        │
        ▼
FastAPI Middleware
        │
        ├─► CORS validation
        ├─► Trusted host check
        └─► Request logging
        │
        ▼
Route Handler
        │
        ├─► Parse request body
        ├─► Validate with Pydantic
        └─► Extract dependencies (DB session, auth)
        │
        ▼
Service Layer (Business Logic)
        │
        ├─► Execute business logic
        ├─► Call repositories
        └─► Interact with external services
        │
        ▼
Repository Layer (Database Operations)
        │
        ├─► Execute SQL queries
        ├─► Commit transactions
        └─► Handle errors
        │
        ▼
Service Returns Result
        │
        ▼
Route Handler Returns Response
        │
        ▼
FastAPI Response
        │
        └─► JSON serialization
        │
        ▼
Browser Receives Response
        │
        ▼
React Updates State/UI
```

## Concurrency & Performance

### OCR Processing
- **Single document**: ~5-30 seconds
- **Bottleneck**: Large document size, image quality
- **Optimization**: Image preprocessing reduces time by ~30%

### AI Extraction
- **Processing time**: ~5-15 seconds (Ollama dependent)
- **Bottleneck**: Model inference, token generation
- **Optimization**: Smaller models (7B) vs larger (13B+)

### Field Mapping
- **Exact matching**: <1ms per field
- **Semantic matching**: ~100-500ms per field (embedding calculation)
- **Optimization**: Cache embeddings, batch processing

## Security Considerations

### Authentication
- JWT tokens with configurable expiry (default: 30 minutes)
- Password hashed with bcrypt (cost factor: 12)
- Tokens stored in browser localStorage

### Database
- SQL injection prevention via SQLAlchemy ORM
- Connection pooling for safety
- Prepared statements for all queries

### File Upload
- File type validation (extension + MIME type)
- File size limits (default: 50MB)
- Unique file IDs with date-based directory structure
- Files not directly accessible via URL

### API Security
- CORS middleware restricts origins
- Trusted host middleware validates domains
- Request logging for audit trail
- Error messages don't leak sensitive info

## Scalability Strategy

### Current (Single Server)
- Works for ~1000 concurrent users
- Single Ollama instance
- PostgreSQL on same server

### Phase 1 (Distributed Processing)
- Separate Ollama servers
- Load balancer for FastAPI
- Database replication

### Phase 2 (Microservices)
- Separate OCR service
- Separate AI extraction service
- Message queue (Celery + Redis)
- Horizontal scaling of services

### Phase 3 (Enterprise)
- Kubernetes orchestration
- Distributed vector DB
- CDN for static assets
- Advanced caching layer

## Monitoring & Logging

### Logs Generated
- API request/response logs
- Database query logs
- OCR extraction logs
- AI processing logs
- Error traces

### Metrics to Track
- Document processing time
- Extraction confidence scores
- API response times
- Error rates
- Database connection pool usage

---

*This architecture is designed for scalability, maintainability, and ease of extension.*
