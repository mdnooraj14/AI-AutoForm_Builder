# Backend Explanation - Complete Guide for Beginners

**Goal**: Understand the entire backend system, from file upload to form auto-fill, explained simply.

---

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Folder Structure & Purpose](#folder-structure--purpose)
3. [How FastAPI Works](#how-fastapi-works)
4. [How SQLAlchemy Works](#how-sqlalchemy-works)
5. [Complete Request Lifecycle](#complete-request-lifecycle)
6. [Authentication Flow](#authentication-flow)
7. [OCR Flow](#ocr-flow)
8. [Ollama AI Flow](#ollama-ai-flow)
9. [Dynamic Form Schema](#dynamic-form-schema)
10. [Auto-Fill Mapping Logic](#auto-fill-mapping-logic)
11. [Database Schema](#database-schema)
12. [Example: Complete Workflow](#example-complete-workflow)

---

## Architecture Overview

### What is the Backend Doing?

The backend is a **REST API** that:
1. Accepts file uploads (PDF, images, DOCX)
2. Extracts text using OCR
3. Sends text to Ollama (local AI) to extract structured data
4. Stores the data in PostgreSQL
5. Maps extracted data to dynamic forms
6. Returns auto-filled form data to the frontend

### Simple Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER BROWSER                             │
└────────────────┬────────────────────────────────────────────────┘
                 │ 1. Upload document + form ID
                 ↓
         ┌─────────────────┐
         │   FASTAPI       │
         │   Server        │
         └────┬────────────┘
              │
              ├─ 2. Save file to disk
              │      ↓ /uploads/2026-05-11/abc123.pdf
              │
              ├─ 3. Extract text with OCR
              │      ↓ PaddleOCR processes image
              │      ↓ Returns: "Name: John\nPhone: 555-1234..."
              │
              ├─ 4. Send text to Ollama
              │      ↓ Ollama processes with Llama3
              │      ↓ Returns: {"name": "John", "phone": "555-1234"}
              │
              ├─ 5. Save to PostgreSQL
              │      ↓ INSERT INTO extracted_data
              │      ↓ id, document_id, raw_text, json_data, confidence
              │
              ├─ 6. Map to form fields
              │      ↓ Match "name" → form_field_id_5
              │      ↓ Match "phone" → form_field_id_8
              │
              └─ 7. Return auto-filled form
                     ↓ {form_id, fields: [{id: 5, value: "John", confidence: 0.95}]}
```

---

## Folder Structure & Purpose

### Complete Backend Folder Structure

```
backend/
├── app/
│   ├── __init__.py                 # Makes 'app' a Python package
│   ├── main.py                     # FastAPI app setup + routes registration
│   ├── core/
│   │   ├── config.py               # Settings from .env file
│   │   ├── database.py             # PostgreSQL connection setup
│   │   └── security.py             # JWT tokens, password hashing
│   ├── models/
│   │   └── __init__.py             # SQLAlchemy database models
│   ├── schemas/
│   │   └── __init__.py             # Pydantic request/response validation
│   ├── routes/
│   │   ├── auth.py                 # Login/register endpoints
│   │   ├── documents.py            # Upload & OCR endpoints
│   │   ├── forms.py                # Create/list forms endpoints
│   │   └── submissions.py          # Submit form endpoints
│   ├── services/
│   │   ├── ocr_service.py          # PaddleOCR text extraction
│   │   ├── ollama_service.py       # Ollama LLM integration
│   │   └── field_mapping_service.py # Map JSON to form fields
│   ├── repositories/
│   │   └── __init__.py             # Database CRUD operations
│   └── utils/
│       └── file_handler.py         # Save/delete files from disk
├── uploads/                        # Folder for uploaded files (ignored by git)
├── main.py                         # Entry point - starts server
├── requirements.txt                # Python dependencies
├── .env.example                    # Template for .env file
└── Dockerfile                      # Docker configuration
```

### Why Each Folder Exists

| Folder | Purpose | Example |
|--------|---------|---------|
| `core/` | Configuration and setup | Database connection, secret keys, JWT setup |
| `models/` | Database schema | User, Form, Document, ExtractedData tables |
| `schemas/` | Request validation | When user uploads a file, validate it has all required fields |
| `routes/` | API endpoints | GET /forms, POST /documents/upload, etc. |
| `services/` | Business logic | Actual OCR processing, LLM calling, field mapping |
| `repositories/` | Database queries | Save user to DB, fetch form by ID, etc. |
| `utils/` | Helper functions | Save file to disk, generate UUID for uploads |
| `uploads/` | File storage | Where PDF/images are saved on the server |

---

## How FastAPI Works

### What is FastAPI?

FastAPI is a Python web framework that:
- Receives HTTP requests from the frontend
- Processes them
- Returns JSON responses

### Simple Example

```python
from fastapi import FastAPI

app = FastAPI()

@app.post("/documents/upload")
async def upload_document(file: UploadFile):
    # This function runs when frontend sends POST request to /documents/upload
    return {"status": "File uploaded"}
```

When frontend does:
```javascript
fetch("http://localhost:8000/documents/upload", {
    method: "POST",
    body: formData
})
```

FastAPI receives it, runs the `upload_document` function, and returns the JSON response.

### Request Flow in FastAPI

```
Frontend sends HTTP request
    ↓ /documents/upload (POST)
    ↓
FastAPI router receives it (@app.post)
    ↓
Function runs: upload_document(file)
    ↓
Function processes the file
    ↓
Function returns response dictionary
    ↓
FastAPI converts to JSON
    ↓
JSON sent back to frontend
```

### Key FastAPI Concepts

**1. Route Decorator** - Tells FastAPI to listen for this request
```python
@app.post("/documents/upload")  # Listens for POST requests to /documents/upload
```

**2. Function Parameters** - Automatically validated
```python
async def upload_document(file: UploadFile, form_id: int):
    # FastAPI ensures:
    # - file is actually a file
    # - form_id is actually an integer
    # If not, FastAPI returns 422 error automatically
```

**3. Return Value** - Automatically converted to JSON
```python
return {"status": "success", "document_id": 123}
# Becomes: {"status": "success", "document_id": 123}
```

**4. Async/Await** - Makes it fast
```python
async def upload_document(file: UploadFile):
    # async = function can wait for slow operations
    # without blocking other requests
    # So if one upload takes 10 seconds,
    # other requests don't have to wait
```

---

## How SQLAlchemy Works

### What is SQLAlchemy?

SQLAlchemy is an **ORM** (Object-Relational Mapping) library that:
- Converts Python objects to database records
- Converts database records back to Python objects
- So you work with Python, not raw SQL

### Simple Example

**Without SQLAlchemy** (raw SQL):
```python
import sqlite3
conn = sqlite3.connect("database.db")
cursor = conn.cursor()
cursor.execute("INSERT INTO users (email, password) VALUES (?, ?)", 
               ("john@example.com", "hashed_password"))
```

**With SQLAlchemy**:
```python
user = User(email="john@example.com", password="hashed_password")
db.add(user)
db.commit()
```

Much cleaner!

### How It Works

**1. Define a Model** (Python class = Database table)

```python
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True)
    password = Column(String)
```

This creates a table:
```
TABLE users:
├── id (INTEGER, primary key)
├── email (VARCHAR, unique)
└── password (VARCHAR)
```

**2. Create an Instance** (Python object)

```python
user = User(
    email="john@example.com",
    password="hashed_password_123"
)
```

**3. Save to Database**

```python
db.add(user)
db.commit()
```

Now in the database:
```
users table:
id | email              | password
1  | john@example.com   | hashed_password_123
```

**4. Query from Database**

```python
user = db.query(User).filter(User.email == "john@example.com").first()
print(user.email)  # "john@example.com"
print(user.password)  # "hashed_password_123"
```

### Why SQLAlchemy is Amazing

1. **No SQL injection** - SQLAlchemy handles SQL safely
2. **Works with any database** - PostgreSQL, MySQL, SQLite, etc.
3. **Relationships** - Automatically join tables

Example - relationships:
```python
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    documents = relationship("Document")  # One user has many documents

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))

# Now you can do:
user = db.query(User).first()
user.documents  # Automatically gets all documents for this user!
```

---

## Complete Request Lifecycle

### Walkthrough: File Upload Request

Let's trace a complete request from frontend to database and back.

#### Step 1: Frontend Sends Request

```javascript
// frontend/src/services/api.ts
const formData = new FormData();
formData.append("file", selectedFile);
formData.append("form_id", 5);

const response = await axios.post(
    "http://localhost:8000/documents/upload",
    formData,
    {headers: {"Authorization": "Bearer token123"}}
);
```

The request looks like:
```
POST http://localhost:8000/documents/upload HTTP/1.1
Authorization: Bearer token123
Content-Type: multipart/form-data

[binary file data]
form_id: 5
```

#### Step 2: FastAPI Receives Request

```python
# backend/app/routes/documents.py
@app.post("/documents/upload")
async def upload_document(
    file: UploadFile,
    form_id: int,
    current_user: User = Depends(get_current_user)
):
```

FastAPI automatically:
1. Extracts the token from Authorization header
2. Verifies it's valid using JWT
3. Gets the User object
4. Validates file is actually a file
5. Validates form_id is an integer

#### Step 3: Service Layer Processes File

```python
# In the upload_document route
from app.services.file_handler import FileHandler
from app.repositories import DocumentRepository

handler = FileHandler()
file_path = handler.save_file(file)
# Returns: "/uploads/2026-05-11/doc_abc123.pdf"

db_document = DocumentRepository.create(
    form_id=form_id,
    user_id=current_user.id,
    file_path=file_path,
    file_name=file.filename,
    file_size=file.size
)
```

#### Step 4: Database Stores File Record

SQLAlchemy creates a record:
```sql
INSERT INTO documents 
(form_id, user_id, file_path, file_name, file_size, status, uploaded_at)
VALUES 
(5, 1, '/uploads/2026-05-11/doc_abc123.pdf', 'invoice.pdf', 524288, 'uploaded', NOW())

-- Returns: document_id = 42
```

In Python objects:
```python
document = Document(
    id=42,
    form_id=5,
    user_id=1,
    file_path='/uploads/2026-05-11/doc_abc123.pdf',
    file_name='invoice.pdf',
    file_size=524288,
    status='uploaded',
    uploaded_at=datetime.now()
)
```

#### Step 5: Return Response

```python
# In the route
return {
    "document_id": db_document.id,
    "file_name": db_document.file_name,
    "status": "uploaded"
}
```

Response JSON sent back:
```json
{
    "document_id": 42,
    "file_name": "invoice.pdf",
    "status": "uploaded"
}
```

#### Step 6: Frontend Receives Response

```javascript
console.log(response.data);
// {document_id: 42, file_name: "invoice.pdf", status: "uploaded"}

// Frontend stores for next step (extraction)
setDocumentId(response.data.document_id);
```

### Complete Request Flow Diagram

```
┌──────────────┐
│  FRONTEND    │
│   Browser    │
└──────┬───────┘
       │ POST /documents/upload
       │ + file + form_id + token
       ↓
┌──────────────────────────┐
│    FASTAPI ROUTER        │
│  @app.post("/...")       │
│  - Extract token         │
│  - Get current_user      │
│  - Validate file         │
└──────┬───────────────────┘
       ↓
┌──────────────────────────┐
│   SERVICE LAYER          │
│  - Save file to disk     │
│  - Generate file path    │
└──────┬───────────────────┘
       ↓
┌──────────────────────────┐
│   REPOSITORY LAYER       │
│  - Save to database      │
│  - Get document_id       │
└──────┬───────────────────┘
       ↓
┌──────────────────────────┐
│    POSTGRESQL            │
│   documents table        │
│  INSERT record           │
│  RETURN id=42            │
└──────┬───────────────────┘
       ↓
┌──────────────────────────┐
│   Return Response        │
│  {document_id: 42, ...}  │
└──────┬───────────────────┘
       ↓
┌──────────────┐
│  FRONTEND    │
│  Receives:   │
│  document_id │
└──────────────┘
```

---

## Authentication Flow

### How Login Works

#### Request 1: User Sends Email + Password

```javascript
// Frontend sends:
POST /auth/login
{
    "email": "john@example.com",
    "password": "mypassword123"
}
```

#### Backend Processes

```python
# backend/app/routes/auth.py
@app.post("/auth/login")
async def login(credentials: LoginSchema, db: Session):
    # 1. Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # 2. Check password
    from app.core.security import verify_password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # 3. Create JWT token
    from app.core.security import create_access_token
    token = create_access_token(user_id=user.id)
    
    # 4. Return token
    return {"access_token": token, "token_type": "bearer"}
```

#### Response

```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer"
}
```

### How Protected Requests Work

#### Frontend Sends Request with Token

```javascript
// Frontend includes token in every request:
GET /documents/
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### Backend Verifies Token

```python
# backend/app/routes/documents.py
def get_current_user(token: str = Depends(get_token_from_header)) -> User:
    # 1. Decode token
    from app.core.security import decode_token
    payload = decode_token(token)
    user_id = payload.get("user_id")
    
    # 2. Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # 3. Return user object
    return user

@app.get("/documents/")
async def list_documents(current_user: User = Depends(get_current_user)):
    # current_user is automatically injected!
    # Backend knows who the user is
    documents = db.query(Document).filter(
        Document.user_id == current_user.id
    ).all()
    return documents
```

### JWT Token Structure

JWT tokens are three parts separated by dots:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjogMSwgImlhdCI6IDE2OTI0MDAwMDAsICJleHAiOiAxNjkyNDAzNjAwfQ.signature
│                                     │                                                                  │
├─ Header (algorithm info)            ├─ Payload (user_id, expiry time, issued_at)                     └─ Signature (secret key)
```

**Header**:
```json
{"alg": "HS256", "typ": "JWT"}
```

**Payload**:
```json
{
    "user_id": 1,
    "iat": 1692400000,    // Issued at
    "exp": 1692403600     // Expires in 1 hour
}
```

**Signature**: Created using secret key so it can't be forged

### Authentication Flow Diagram

```
┌──────────────┐
│   FRONTEND   │
└──────┬───────┘
       │
       │ 1. User enters email + password
       ↓
POST /auth/login
{"email": "...", "password": "..."}
       ↓
┌──────────────────────┐
│   BACKEND ROUTER     │
│ login(credentials)   │
└──────┬───────────────┘
       │
       ├─ 2. Query: SELECT * FROM users WHERE email = ?
       │   Database returns user record
       │
       ├─ 3. verify_password(input_password, stored_hash)
       │   ✓ Match = continue, ✗ Match = reject
       │
       ├─ 4. create_access_token(user_id=1)
       │   Returns: "eyJhbGciOi..."
       │
       └─ 5. Return: {"access_token": "...", "token_type": "bearer"}
            ↓
┌──────────────┐
│   FRONTEND   │
│ Stores token │
│ localStorage │
└──────────────┘

    Next request:
    ↓
GET /documents/
Authorization: Bearer eyJhbGciOi...
       ↓
┌──────────────────────┐
│   BACKEND ROUTER     │
│ Depends(current_user)│
└──────┬───────────────┘
       │
       ├─ 6. Extract token from header
       │
       ├─ 7. decode_token(token)
       │   Uses secret key to verify signature
       │   Extracts: user_id = 1
       │
       ├─ 8. Query: SELECT * FROM users WHERE id = 1
       │   Returns: user object
       │
       └─ 9. Pass user object to route function
            ↓
┌──────────────┐
│   ROUTE      │
│   FUNCTION   │
│ @app.get(...)│
│ current_user │
│ = User(1)    │
└──────────────┘
```

---

## OCR Flow

### What is OCR?

OCR = **Optical Character Recognition**

Converts images with text into readable text strings.

Example:
```
Input image:
[IMAGE OF INVOICE WITH TEXT]

Output text:
"Invoice #2024-001
Date: May 10, 2024
Customer: John Smith
Amount: $1,234.56"
```

### OCR Service - How It Works

```python
# backend/app/services/ocr_service.py

class OCRService:
    def extract_text_from_file(self, file_path: str) -> str:
        # 1. Determine file type
        if file_path.endswith('.pdf'):
            return self.extract_from_pdf(file_path)
        elif file_path.endswith(('.jpg', '.png')):
            return self.extract_from_image(file_path)
        elif file_path.endswith('.docx'):
            return self.extract_from_docx(file_path)
```

### OCR Processing Steps

```
1. Load image from disk
   ↓
2. Preprocess image (improve quality)
   - Convert to grayscale (remove color noise)
   - Apply blur (reduce noise)
   - Apply thresholding (make text black, background white)
   - Apply morphological operations (clean up edges)
   ↓
3. Send to PaddleOCR
   - PaddleOCR is a machine learning model
   - It looks at pixels and recognizes text
   ↓
4. Extract text from OCR result
   - Returns: all text found in image
   ↓
5. Return text string
```

### Real Example: Processing an Invoice Image

```python
from paddleocr import PaddleOCR

ocr = PaddleOCR()

# Input: invoice.jpg (photo of paper invoice)
# Image contains text: "Invoice #001, Date: 5/10/2024, Amount: $1,234.56"

result = ocr.ocr("invoice.jpg", lang='en')

# result structure:
# [[
#   [([x1,y1], [x2,y2], [x3,y3], [x4,y4]), text, confidence],
#   ...
# ]]

# Extract just the text:
text = "\n".join([line[0][1] for line in result[0]])

# Outputs:
# "Invoice #001
#  Date: 5/10/2024
#  Amount: $1,234.56"
```

### OCR Request Flow

```
Frontend sends: /documents/extract/{document_id}
    ↓
┌─────────────────────────┐
│ BACKEND ROUTE           │
│ extract_document()      │
└────┬────────────────────┘
     ↓
1. Query document from DB
   SELECT * FROM documents WHERE id = 42
   
2. Get file path from database
   Returns: /uploads/2026-05-11/invoice.pdf
   
3. Call OCR Service
   ocr_service.extract_text_from_file(...)
   ↓
   ┌────────────────┐
   │ OCR SERVICE    │
   ├────────────────┤
   │ 1. Load image  │
   │ 2. Preprocess  │
   │ 3. PaddleOCR   │
   │ 4. Extract     │
   │ Returns text   │
   └────────────────┘
   ↓
4. Save to database
   INSERT INTO extracted_data
   (document_id, raw_text, status)
   VALUES (42, "Invoice #001...", "completed")
   
5. Return response
   {
     "status": "success",
     "raw_text": "Invoice #001..."
   }
```

---

## Ollama AI Flow

### What is Ollama?

Ollama is a tool that runs **Large Language Models (LLMs)** locally on your computer.

Without Ollama:
- Use OpenAI API (costs money, sends data to cloud)

With Ollama:
- Use Llama 3 locally (free, your data stays on your computer)

### How Ollama Extracts Structured Data

```
Raw text (from OCR):
"Invoice #001
Date: May 10, 2024
Customer: John Smith
Phone: 555-123-4567
Total: $1,234.56"
    ↓
Ollama (Llama 3 model):
"Extract: invoice_number, date, customer_name, phone, total"
    ↓
Ollama responds:
{
    "invoice_number": "001",
    "date": "2024-05-10",
    "customer_name": "John Smith",
    "phone": "555-123-4567",
    "total": "1234.56"
}
```

### Ollama Service Code

```python
# backend/app/services/ollama_service.py

class OllamaService:
    def extract_structured_data(
        self, 
        raw_text: str, 
        form_schema: dict
    ) -> dict:
        """
        raw_text: "Invoice #001\nDate: May 10..."
        form_schema: {"fields": ["invoice_number", "date", "customer"]}
        
        Returns: {"invoice_number": "001", "date": "2024-05-10", ...}
        """
        
        # 1. Build prompt for Ollama
        prompt = f"""
Extract the following fields from the text.
Return ONLY valid JSON, nothing else.

Fields to extract: {form_schema['fields']}

Text:
{raw_text}

JSON:
"""
        
        # 2. Send to Ollama API
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "temperature": 0.1  # Low = more accurate
            }
        )
        
        # 3. Parse JSON from response
        response_text = response.json()["response"]
        # response_text might be: '```json\n{"invoice_number": "001"}\n```'
        
        # Extract JSON from markdown code blocks
        json_str = response_text.strip()
        if json_str.startswith("```"):
            json_str = json_str.split("```")[1]
            if json_str.startswith("json"):
                json_str = json_str[4:]
        
        # 4. Parse as JSON
        extracted_data = json.loads(json_str)
        
        # 5. Return structured data
        return extracted_data
```

### Ollama Request Flow

```
Frontend sends: /submissions/extract
{
    "raw_text": "Invoice #001...",
    "form_id": 5
}
    ↓
┌──────────────────────────┐
│ BACKEND ROUTE            │
│ extract_with_ollama()    │
└────┬─────────────────────┘
     ↓
1. Get form schema from database
   SELECT schema FROM forms WHERE id = 5
   Returns: {"fields": ["invoice_number", "date", "customer"]}

2. Call Ollama Service
   ollama_service.extract_structured_data(raw_text, schema)
   ↓
   ┌──────────────────────────┐
   │ OLLAMA SERVICE           │
   ├──────────────────────────┤
   │ 1. Build prompt          │
   │ 2. Send to Ollama API    │
   │    localhost:11434       │
   │ 3. Ollama processes      │
   │    (Llama 3 model)       │
   │ 4. Extract JSON          │
   │ Returns: {"invoice_...   │
   └──────────────────────────┘
   ↓
3. Save to database
   INSERT INTO extracted_data
   (document_id, raw_text, structured_data)
   VALUES (42, "Invoice #001...", '{"invoice_number": "001", ...}')

4. Return to frontend
   {
     "status": "success",
     "extracted_data": {
       "invoice_number": "001",
       "date": "2024-05-10",
       ...
     }
   }
```

### Example: Complete Ollama Interaction

**User has an invoice:**
```
INVOICE #2024-001
Date: May 10, 2024
Customer: John Smith
Amount Due: $1,234.56
```

**User created a form with fields:**
```
- invoice_number (text field)
- invoice_date (date field)
- customer_name (text field)
- amount (number field)
```

**Backend process:**

1. OCR extracts text:
```
"INVOICE #2024-001
Date: May 10, 2024
Customer: John Smith
Amount Due: $1,234.56"
```

2. Backend builds prompt:
```
Extract the following fields from the text.
Return ONLY valid JSON, nothing else.

Fields to extract: ["invoice_number", "invoice_date", "customer_name", "amount"]

Text:
INVOICE #2024-001
Date: May 10, 2024
Customer: John Smith
Amount Due: $1,234.56

JSON:
```

3. Ollama (Llama 3) responds:
```json
{
    "invoice_number": "2024-001",
    "invoice_date": "2024-05-10",
    "customer_name": "John Smith",
    "amount": "1234.56"
}
```

4. Backend saves to database + returns to frontend

5. Frontend auto-fills form with these values

---

## Dynamic Form Schema

### What is a Form Schema?

A form schema is a **JSON structure** that describes:
- What fields the form has
- What type each field is (text, number, date, etc.)
- What validation rules apply

### Example Form Schema

```json
{
    "form_id": 5,
    "form_name": "Invoice Form",
    "fields": [
        {
            "id": 1,
            "name": "invoice_number",
            "type": "text",
            "label": "Invoice Number",
            "required": true,
            "mapping_key": "invoice_number"
        },
        {
            "id": 2,
            "name": "invoice_date",
            "type": "date",
            "label": "Date",
            "required": true,
            "mapping_key": "invoice_date"
        },
        {
            "id": 3,
            "name": "customer_name",
            "type": "text",
            "label": "Customer Name",
            "required": true,
            "mapping_key": "customer_name"
        },
        {
            "id": 4,
            "name": "amount",
            "type": "number",
            "label": "Amount",
            "required": true,
            "mapping_key": "amount"
        }
    ]
}
```

### How Schema is Stored in Database

```python
# In models:
class Form(Base):
    __tablename__ = "forms"
    
    id = Column(Integer, primary_key=True)
    name = Column(String)
    schema = Column(JSON)  # Stores entire schema as JSON!
    created_by_id = Column(Integer, ForeignKey("users.id"))
```

**Database row:**
```
id | name          | schema                                           | created_by_id
5  | Invoice Form  | {"form_id": 5, "form_name": "Invoice Form", ...} | 1
```

### How Admin Creates Form

```
Frontend (Form Builder)
    ↓
User clicks "Add Field"
User enters: name="invoice_number", type="text", label="Invoice Number"
User clicks "Add Field" again
User enters: name="invoice_date", type="date", label="Date"
...
User clicks "Save Form"
    ↓
Frontend sends:
POST /forms/
{
    "name": "Invoice Form",
    "fields": [
        {"name": "invoice_number", "type": "text", ...},
        {"name": "invoice_date", "type": "date", ...},
        ...
    ]
}
    ↓
Backend receives request
Backend validates each field
Backend creates Form object with schema
Backend saves to PostgreSQL
    ↓
Database stores:
id=5, schema={"fields": [...]}
```

### How Frontend Renders Form Dynamically

**Backend sends form schema to frontend:**
```json
{
    "id": 5,
    "name": "Invoice Form",
    "fields": [
        {
            "id": 1,
            "name": "invoice_number",
            "type": "text",
            "label": "Invoice Number"
        },
        {
            "id": 2,
            "name": "invoice_date",
            "type": "date",
            "label": "Date"
        }
    ]
}
```

**Frontend renders dynamically:**
```tsx
// React component
export function DynamicForm({formSchema}) {
    return (
        <form>
            {formSchema.fields.map((field) => {
                if (field.type === "text") {
                    return <input type="text" label={field.label} />
                } else if (field.type === "date") {
                    return <input type="date" label={field.label} />
                } else if (field.type === "number") {
                    return <input type="number" label={field.label} />
                }
            })}
            <button type="submit">Submit</button>
        </form>
    );
}
```

This renders:
```
┌─────────────────────────────────┐
│        Invoice Form             │
├─────────────────────────────────┤
│ Invoice Number: [___________]   │
│ Date: [________]                │
├─────────────────────────────────┤
│           [Submit]              │
└─────────────────────────────────┘
```

---

## Auto-Fill Mapping Logic

### What is Field Mapping?

Field mapping **connects** extracted JSON fields **to** form fields.

```
Extracted JSON:          Form Fields:
{                        {
  "invoice_number":  →   form_field_id_1
  "2024-001"             (invoice_number)
}                        

  "customer_name":   →   form_field_id_3
  "John Smith"           (customer_name)
}
```

### Mapping Strategy

The system tries 3 strategies (in order):

**1. Exact Match** (confidence 100%)
```
Extracted field: "invoice_number"
Form field: "invoice_number"
Match! ✓
```

**2. Synonym Match** (confidence 90%)
```
Extracted field: "invoice_id"
Form field: "invoice_number"
"invoice_id" is a synonym for "invoice_number"
Match! ✓
```

**3. Semantic Match** (confidence variable)
```
Extracted field: "inv_num"
Form field: "invoice_number"
They're semantically similar (using embeddings)
Similarity score: 0.87
Match if > 0.6! ✓
```

### Semantic Similarity Explained

Uses a pre-trained model to convert text to numbers (embeddings):

```
"invoice_number" → [0.1, 0.5, 0.3, ..., 0.9]  (384 dimensions)
"inv_num"       → [0.1, 0.5, 0.4, ..., 0.8]  (384 dimensions)

Similarity = cosine distance between these vectors
           = 0.87 (very similar!)
```

### Field Mapping Code

```python
# backend/app/services/field_mapping_service.py

class FieldMappingService:
    def map_fields(self, extracted_json: dict, form_schema: dict) -> dict:
        """
        extracted_json: {"invoice_number": "001", "customer_name": "John"}
        form_schema: {"fields": [{"id": 1, "name": "invoice_number", ...}]}
        
        Returns: 
        {
            "1": {"value": "001", "confidence": 1.0},
            "3": {"value": "John", "confidence": 1.0}
        }
        """
        
        mapped_values = {}
        
        # For each form field
        for form_field in form_schema["fields"]:
            field_id = form_field["id"]
            field_name = form_field["name"]
            
            # Try to find matching extracted value
            best_match = None
            best_confidence = 0
            
            for extracted_key, extracted_value in extracted_json.items():
                confidence = self._get_match_confidence(
                    extracted_key, 
                    field_name
                )
                
                if confidence > best_confidence:
                    best_confidence = confidence
                    best_match = extracted_value
            
            # Only include if we found a match with confidence > 0.6
            if best_confidence >= 0.6:
                mapped_values[str(field_id)] = {
                    "value": best_match,
                    "confidence": best_confidence
                }
        
        return mapped_values
    
    def _get_match_confidence(self, extracted_key: str, form_field_name: str) -> float:
        # 1. Try exact match
        if extracted_key.lower() == form_field_name.lower():
            return 1.0
        
        # 2. Try synonym match
        if self._are_synonyms(extracted_key, form_field_name):
            return 0.9
        
        # 3. Try semantic match
        similarity = self._semantic_similarity(extracted_key, form_field_name)
        return max(0, similarity)
    
    def _semantic_similarity(self, text1: str, text2: str) -> float:
        # Use embeddings model
        embedding1 = self.embeddings_model.encode(text1)
        embedding2 = self.embeddings_model.encode(text2)
        
        # Calculate cosine similarity
        similarity = cosine_similarity([embedding1], [embedding2])[0][0]
        return float(similarity)
```

### Auto-Fill Request Flow

```
Frontend sends:
POST /submissions/auto-fill
{
    "document_id": 42,
    "form_id": 5
}
    ↓
┌──────────────────────────────┐
│ BACKEND ROUTE                │
│ auto_fill_form()             │
└────┬─────────────────────────┘
     ↓
1. Get extracted data
   SELECT structured_data FROM extracted_data
   WHERE document_id = 42
   Returns: {"invoice_number": "001", "customer_name": "John", ...}

2. Get form schema
   SELECT schema FROM forms WHERE id = 5
   Returns: {"fields": [{id: 1, name: "invoice_number", ...}, ...]}

3. Map fields
   field_mapping_service.map_fields(extracted_data, schema)
   ↓
   Compares each extracted field with each form field
   Returns:
   {
     "1": {"value": "001", "confidence": 1.0},      // invoice_number
     "3": {"value": "John", "confidence": 0.95},     // customer_name
     "4": {"value": "1234.56", "confidence": 0.99}   // amount
   }

4. Return auto-fill data
   {
     "form_id": 5,
     "auto_filled_fields": {
       "1": {"value": "001", "confidence": 1.0},
       "3": {"value": "John", "confidence": 0.95},
       "4": {"value": "1234.56", "confidence": 0.99}
     }
   }
    ↓
Frontend receives
Frontend renders form with pre-filled values + confidence indicators
User can accept or edit values
User clicks Submit
```

---

## Database Schema

### Visual Database Structure

```
┌─────────────────┐
│      users      │
├─────────────────┤
│ id (PK)         │──────┐
│ email           │      │
│ password_hash   │      │
│ is_active       │      │
└─────────────────┘      │
                         │
      ┌──────────────────┘
      │
      ├──────────────────────┐
      │                      │
      ↓                      ↓
┌──────────────┐      ┌────────────────┐
│   forms      │      │  documents     │
├──────────────┤      ├────────────────┤
│ id (PK)      │      │ id (PK)        │
│ name         │      │ form_id (FK)   │
│ schema (JSON)│◄─────├─ user_id (FK)  │
│ created_by_id│      │ file_path      │
└──────────────┘      │ file_name      │
      │               │ status         │
      │               └────────────────┘
      │                      │
      │                      │
      │                      ↓
      │              ┌──────────────────────┐
      │              │  extracted_data      │
      │              ├──────────────────────┤
      │              │ id (PK)              │
      │              │ document_id (FK)     │
      │              │ raw_text             │
      │              │ structured_data(JSON)│
      └─────────────►└──────────────────────┘
                            │
                            ↓
                    ┌──────────────────────┐
                    │  submissions         │
                    ├──────────────────────┤
                    │ id (PK)              │
                    │ form_id (FK)         │
                    │ document_id (FK)     │
                    │ form_data (JSON)     │
                    │ submitted_by_id (FK) │
                    └──────────────────────┘
```

### Table Definitions

**users table**
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email VARCHAR UNIQUE NOT NULL,
    password_hash VARCHAR NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

**forms table**
```sql
CREATE TABLE forms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR NOT NULL,
    schema JSON NOT NULL,  -- Stores form field definitions
    created_by_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (created_by_id) REFERENCES users(id)
);
```

**documents table**
```sql
CREATE TABLE documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    form_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    file_path VARCHAR NOT NULL,
    file_name VARCHAR NOT NULL,
    file_size INTEGER,
    status VARCHAR DEFAULT 'uploaded',  -- uploaded, processing, extracted, failed
    uploaded_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (form_id) REFERENCES forms(id),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

**extracted_data table**
```sql
CREATE TABLE extracted_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    raw_text TEXT NOT NULL,  -- OCR output
    structured_data JSON NOT NULL,  -- Ollama output
    confidence_score FLOAT,
    extracted_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (document_id) REFERENCES documents(id)
);
```

**submissions table**
```sql
CREATE TABLE submissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    form_id INTEGER NOT NULL,
    document_id INTEGER,
    form_data JSON NOT NULL,  -- User-submitted form values
    status VARCHAR DEFAULT 'submitted',
    submitted_by_id INTEGER NOT NULL,
    submitted_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (form_id) REFERENCES forms(id),
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (submitted_by_id) REFERENCES users(id)
);
```

### Example Database State

**After user uploads invoice and submits form:**

users table:
```
id | email              | password_hash      | is_active
1  | john@example.com   | $2b$12$...hash... | true
```

forms table:
```
id | name          | schema                              | created_by_id
5  | Invoice Form  | {"fields": [{id: 1, name: "inv... | 1
```

documents table:
```
id | form_id | user_id | file_path                | file_name | status
42 | 5       | 1       | /uploads/.../inv.pdf    | inv.pdf   | extracted
```

extracted_data table:
```
id | document_id | raw_text          | structured_data
1  | 42          | "Invoice #001..." | {"invoice_number": "001", ...}
```

submissions table:
```
id | form_id | document_id | form_data                      | submitted_by_id
1  | 5       | 42          | {"1": "001", "3": "John", ...} | 1
```

---

## Example: Complete Workflow

### Scenario

1. Admin creates an invoice form
2. User registers and logs in
3. User uploads an invoice PDF
4. System extracts text with OCR
5. System extracts structured data with Ollama
6. System auto-fills the form
7. User submits the form

### Step-by-Step

#### Step 1: Admin Creates Form

**Frontend**:
```
Admin clicks "Create Form"
Admin enters: Form Name = "Invoice Form"
Admin adds fields:
  - Field 1: name="invoice_number", type="text", label="Invoice #"
  - Field 2: name="invoice_date", type="date", label="Date"
  - Field 3: name="customer_name", type="text", label="Customer Name"
  - Field 4: name="amount", type="number", label="Amount"
Admin clicks "Save"
```

**Backend receives**:
```
POST /forms/
Authorization: Bearer [admin_token]
{
    "name": "Invoice Form",
    "fields": [
        {
            "name": "invoice_number",
            "type": "text",
            "label": "Invoice #",
            "mapping_key": "invoice_number"
        },
        ...
    ]
}
```

**Backend processes**:
```python
# Create Form object
form = Form(
    name="Invoice Form",
    schema={
        "fields": [
            {"id": 1, "name": "invoice_number", ...},
            {"id": 2, "name": "invoice_date", ...},
            {"id": 3, "name": "customer_name", ...},
            {"id": 4, "name": "amount", ...}
        ]
    },
    created_by_id=1  # admin
)

# Save to database
db.add(form)
db.commit()
# Returns: form.id = 5
```

**Database state**:
```
forms table:
id | name          | schema (JSON)
5  | Invoice Form  | {"fields": [{"id": 1, "name": "invoice_number", ...}]}
```

#### Step 2: User Registers & Logs In

**Frontend**:
```
User enters email + password + clicks Register
Backend saves user to database
User gets token: "eyJhbGciOi..."
Token stored in localStorage
```

**Backend processes**:
```python
user = User(
    email="john@example.com",
    password_hash=hash("mypassword123")
)
db.add(user)
db.commit()
# Returns: user.id = 2

token = create_access_token(user_id=2)
# Returns: "eyJhbGciOi..."
```

**Database state**:
```
users table:
id | email              | password_hash
2  | john@example.com   | $2b$12$...
```

#### Step 3: User Uploads Invoice

**Frontend**:
```
User selects: form_id=5 (Invoice Form)
User selects file: invoice.pdf
User clicks Upload
```

**Backend receives**:
```
POST /documents/upload
Authorization: Bearer eyJhbGciOi...
[File data: invoice.pdf]
form_id: 5
```

**Backend processes**:
```python
# Verify user is authenticated
current_user = get_current_user(token)  # Returns User(id=2)

# Save file to disk
file_path = "/uploads/2026-05-11/doc_abc123.pdf"

# Create document record
document = Document(
    form_id=5,
    user_id=2,
    file_path=file_path,
    file_name="invoice.pdf",
    status="uploaded"
)
db.add(document)
db.commit()
# Returns: document.id = 42
```

**Database state**:
```
documents table:
id | form_id | user_id | file_path                    | status
42 | 5       | 2       | /uploads/2026-05-11/...pdf   | uploaded
```

#### Step 4: System Extracts Text (OCR)

**Frontend sends**:
```
POST /documents/extract/42
Authorization: Bearer eyJhbGciOi...
```

**Backend processes**:
```python
# Get document
document = db.query(Document).get(42)

# Call OCR service
ocr_service = OCRService()
raw_text = ocr_service.extract_text_from_file(
    "/uploads/2026-05-11/doc_abc123.pdf"
)

# Result:
raw_text = """
INVOICE #2024-001
Date: May 10, 2024
Customer Name: John Smith
Amount Due: $1,234.56
"""

# Update document status
document.status = "ocr_completed"
db.commit()
```

#### Step 5: System Extracts with Ollama

**Backend calls Ollama**:
```python
# Get form schema
form = db.query(Form).get(5)
# Returns: schema with fields ["invoice_number", "invoice_date", ...]

# Call Ollama service
ollama_service = OllamaService()
extracted_json = ollama_service.extract_structured_data(
    raw_text=raw_text,
    form_schema=form.schema
)

# Ollama responds:
extracted_json = {
    "invoice_number": "2024-001",
    "invoice_date": "2024-05-10",
    "customer_name": "John Smith",
    "amount": "1234.56"
}

# Save to database
extracted_data = ExtractedData(
    document_id=42,
    raw_text=raw_text,
    structured_data=extracted_json,
    confidence_score=0.94
)
db.add(extracted_data)
db.commit()
```

**Database state**:
```
extracted_data table:
id | document_id | raw_text          | structured_data
1  | 42          | "INVOICE #2024..." | {"invoice_number": "2024-001", ...}
```

#### Step 6: System Auto-Fills Form

**Frontend sends**:
```
GET /submissions/auto-fill/42/5
```

**Backend processes**:
```python
# Get extracted data
extracted_data = db.query(ExtractedData).filter(
    ExtractedData.document_id == 42
).first()

extracted_json = extracted_data.structured_data
# {"invoice_number": "2024-001", ...}

# Get form schema
form = db.query(Form).get(5)

# Map fields
field_mapping_service = FieldMappingService()
auto_fill_data = field_mapping_service.map_fields(
    extracted_json=extracted_json,
    form_schema=form.schema
)

# Result:
auto_fill_data = {
    "1": {"value": "2024-001", "confidence": 1.0},      # invoice_number
    "2": {"value": "2024-05-10", "confidence": 1.0},    # invoice_date
    "3": {"value": "John Smith", "confidence": 0.98},   # customer_name
    "4": {"value": "1234.56", "confidence": 0.99}       # amount
}
```

**Frontend receives**:
```json
{
    "form_id": 5,
    "auto_filled_fields": {
        "1": {"value": "2024-001", "confidence": 1.0},
        "2": {"value": "2024-05-10", "confidence": 1.0},
        "3": {"value": "John Smith", "confidence": 0.98},
        "4": {"value": "1234.56", "confidence": 0.99}
    }
}
```

**Frontend renders form**:
```
┌──────────────────────────────────┐
│        Invoice Form              │
├──────────────────────────────────┤
│ Invoice #: [2024-001]  ✓ 100%    │
│ Date: [2024-05-10]     ✓ 100%    │
│ Customer: [John Smith] ✓ 98%     │
│ Amount: [1234.56]      ✓ 99%     │
├──────────────────────────────────┤
│    [Clear] [Edit] [Submit]       │
└──────────────────────────────────┘
```

#### Step 7: User Submits Form

**Frontend sends**:
```
POST /submissions/
Authorization: Bearer eyJhbGciOi...
{
    "form_id": 5,
    "document_id": 42,
    "form_data": {
        "1": "2024-001",      // User accepted all values
        "2": "2024-05-10",
        "3": "John Smith",
        "4": "1234.56"
    }
}
```

**Backend processes**:
```python
# Create submission record
submission = Submission(
    form_id=5,
    document_id=42,
    form_data={
        "1": "2024-001",
        "2": "2024-05-10",
        "3": "John Smith",
        "4": "1234.56"
    },
    submitted_by_id=2,  # current user
    status="submitted"
)
db.add(submission)
db.commit()
# Returns: submission.id = 1
```

**Database state**:
```
submissions table:
id | form_id | document_id | form_data                         | submitted_by_id
1  | 5       | 42          | {"1": "2024-001", "2": "2024-...  | 2
```

**Complete workflow finished! ✓**

---

## Summary

### What We Learned

1. **FastAPI** receives requests and returns responses
2. **SQLAlchemy** converts Python objects to database records
3. **OCR** extracts text from images/PDFs
4. **Ollama** extracts structured JSON from text
5. **Field Mapping** connects extracted data to form fields
6. **Dynamic Forms** are stored as JSON schemas
7. **Auto-Fill** predicts form values with confidence scores
8. **Database** stores everything for future reference

### The Flow (Simplified)

```
Upload → Save → OCR Extract → Ollama Extract → Map Fields → 
Auto-Fill → User Reviews → Submit → Save to Database
```

### Key Files to Understand

- **backend/app/main.py** - FastAPI setup and route registration
- **backend/app/core/database.py** - Database connection
- **backend/app/core/security.py** - Authentication
- **backend/app/models/__init__.py** - Database schema
- **backend/app/schemas/__init__.py** - Request/response validation
- **backend/app/routes/** - API endpoints
- **backend/app/services/** - Business logic (OCR, Ollama, Mapping)
- **backend/app/repositories/__init__.py** - Database CRUD

### Ready to Build

You now understand:
✓ How the backend is structured
✓ Why each folder exists
✓ How requests flow through the system
✓ How data is stored
✓ How authentication works
✓ How OCR and AI extraction work
✓ How dynamic forms are built
✓ How auto-fill works

Next step: Get the backend running locally! 🚀
