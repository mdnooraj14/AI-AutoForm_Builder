# API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
All authenticated endpoints require a Bearer token in the Authorization header:
```
Authorization: Bearer {access_token}
```

## Response Format

### Success Response (2xx)
```json
{
  "data": {...},
  "message": "Success message"
}
```

### Error Response (4xx, 5xx)
```json
{
  "detail": "Error message"
}
```

---

## Authentication Endpoints

### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "securepassword",
  "full_name": "User Name"
}
```

**Response (201)**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "full_name": "User Name",
  "role": "user",
  "is_active": true,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

### Login
```http
POST /auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response (200)**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "username": "username",
    "full_name": "User Name",
    "role": "user",
    "is_active": true,
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z"
  }
}
```

---

## Document Upload Endpoints

### Upload Document
```http
POST /documents/upload
Authorization: Bearer {token}
Content-Type: multipart/form-data

file: <binary>
user_id: 1
```

**Response (200)**
```json
{
  "id": 1,
  "file_name": "document.pdf",
  "file_type": "pdf",
  "file_size": 1024000,
  "status": "uploaded",
  "created_at": "2024-01-01T10:00:00Z"
}
```

### Extract from Document
```http
POST /documents/extract/{document_id}
Authorization: Bearer {token}
```

**Response (200)**
```json
{
  "id": 1,
  "raw_text": "Extracted text from OCR...",
  "structured_data": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "1234567890"
  },
  "confidence_score": 0.95,
  "processing_time": 12.5,
  "created_at": "2024-01-01T10:05:00Z"
}
```

### Get Extraction Results
```http
GET /documents/extraction/{document_id}
Authorization: Bearer {token}
```

**Response (200)**
```json
{
  "id": 1,
  "raw_text": "...",
  "structured_data": {...},
  "confidence_score": 0.95,
  "processing_time": 12.5,
  "created_at": "2024-01-01T10:05:00Z"
}
```

---

## Form Management Endpoints

### Create Form
```http
POST /forms/
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Contact Form",
  "description": "Simple contact form",
  "schema": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "email": {"type": "string"}
    }
  },
  "fields": [
    {
      "field_name": "name",
      "field_type": "text",
      "label": "Full Name",
      "required": true,
      "mapping_key": "full_name",
      "order": 1,
      "visible": true
    },
    {
      "field_name": "email",
      "field_type": "email",
      "label": "Email Address",
      "required": true,
      "mapping_key": "email",
      "order": 2,
      "visible": true
    }
  ]
}
```

**Response (200)**
```json
{
  "id": 1,
  "title": "Contact Form",
  "description": "Simple contact form",
  "version": 1,
  "schema": {...},
  "fields": [...],
  "created_by_id": 1,
  "is_active": true,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

### Get Form
```http
GET /forms/{form_id}
Authorization: Bearer {token}
```

**Response (200)**
```json
{
  "id": 1,
  "title": "Contact Form",
  "description": "Simple contact form",
  "version": 1,
  "schema": {...},
  "fields": [...],
  "created_by_id": 1,
  "is_active": true,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

### List Forms
```http
GET /forms/?skip=0&limit=100
Authorization: Bearer {token}
```

**Response (200)**
```json
[
  {
    "id": 1,
    "title": "Contact Form",
    "description": "Simple contact form",
    ...
  },
  {
    "id": 2,
    "title": "Registration Form",
    ...
  }
]
```

### Update Form
```http
PUT /forms/{form_id}
Authorization: Bearer {token}
Content-Type: application/json

{
  "title": "Updated Contact Form",
  "description": "Updated description",
  "schema": {...},
  "fields": [...]
}
```

**Response (200)**
```json
{
  "id": 1,
  "title": "Updated Contact Form",
  ...
}
```

---

## Form Submission Endpoints

### Create Submission
```http
POST /submissions/
Authorization: Bearer {token}
Content-Type: application/json

{
  "form_id": 1,
  "form_data": {
    "name": "John Doe",
    "email": "john@example.com"
  },
  "status": "draft",
  "notes": "Optional notes"
}
```

**Response (200)**
```json
{
  "id": 1,
  "form_id": 1,
  "document_id": null,
  "submitted_by_id": 1,
  "form_data": {...},
  "status": "draft",
  "notes": null,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

### Get Submission
```http
GET /submissions/{submission_id}
Authorization: Bearer {token}
```

**Response (200)**
```json
{
  "id": 1,
  "form_id": 1,
  "document_id": null,
  "submitted_by_id": 1,
  "form_data": {...},
  "status": "draft",
  "notes": null,
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

### Get Form Submissions
```http
GET /submissions/form/{form_id}?skip=0&limit=100
Authorization: Bearer {token}
```

**Response (200)**
```json
[
  {
    "id": 1,
    "form_id": 1,
    ...
  }
]
```

---

## AI Extraction Endpoints

### Extract with Ollama
```http
POST /submissions/extract
Authorization: Bearer {token}
Content-Type: application/json

{
  "text": "Name: John Doe DOB: 12/12/2000 Phone: 9999999999",
  "prompt": "Optional custom prompt"
}
```

**Response (200)**
```json
{
  "extracted_data": {
    "name": "John Doe",
    "dob": "12/12/2000",
    "phone": "9999999999"
  },
  "confidence_score": 0.95,
  "raw_response": "Full Ollama response..."
}
```

### Auto-Fill Form
```http
POST /submissions/auto-fill/{document_id}/{form_id}
Authorization: Bearer {token}
```

**Response (200)**
```json
{
  "form_id": 1,
  "document_id": 1,
  "mapped_fields": {
    "name": {
      "value": "John Doe",
      "confidence": 1.0,
      "mapping_type": "exact"
    },
    "email": {
      "value": "john@example.com",
      "confidence": 0.92,
      "mapping_type": "semantic"
    }
  }
}
```

---

## Error Codes

| Code | Message | Description |
|------|---------|-------------|
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid authentication token |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Resource already exists |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server error |

---

## Rate Limiting

Currently not implemented. Subject to change in production.

---

## Pagination

List endpoints support `skip` and `limit` parameters:
- `skip`: Number of items to skip (default: 0)
- `limit`: Maximum items to return (default: 100, max: 1000)

Example:
```
GET /forms/?skip=10&limit=20
```

---

## Testing API with cURL

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user",
    "password": "password123"
  }'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'

# Create Form (requires token from login)
curl -X POST http://localhost:8000/forms/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Contact Form",
    ...
  }'
```

---

## Interactive API Documentation

FastAPI auto-generates interactive API docs:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Visit these endpoints to explore and test the API interactively.
