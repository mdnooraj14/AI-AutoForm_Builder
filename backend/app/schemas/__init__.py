from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
from enum import Enum


# User Schemas
class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"


class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: Optional[str] = None
    role: UserRole = UserRole.USER


class UserCreate(UserBase):
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Form Schemas
class FormFieldSchema(BaseModel):
    id: Optional[int] = None
    field_name: str
    field_type: str
    label: str
    placeholder: Optional[str] = None
    required: bool = False
    validation_rules: Optional[dict] = None
    default_value: Optional[str] = None
    mapping_key: Optional[str] = None
    order: int
    visible: bool = True


class FormBase(BaseModel):
    title: str
    description: Optional[str] = None
    schema: dict
    fields: List[FormFieldSchema]


class FormCreate(FormBase):
    pass


class FormUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    schema: Optional[dict] = None
    fields: Optional[List[FormFieldSchema]] = None


class FormResponse(FormBase):
    id: int
    version: int
    created_by_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Document Upload Schemas
class DocumentUploadResponse(BaseModel):
    id: int
    file_name: str
    file_type: str
    file_size: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# Extraction Schemas
class ExtractedDataResponse(BaseModel):
    id: int
    raw_text: str
    structured_data: dict
    confidence_score: float
    processing_time: float
    created_at: datetime

    class Config:
        from_attributes = True


class ExtractionLogResponse(BaseModel):
    id: int
    stage: str
    status: str
    message: Optional[str] = None
    error_details: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Submission Schemas
class SubmissionBase(BaseModel):
    form_data: dict
    status: str = "draft"
    notes: Optional[str] = None


class SubmissionCreate(SubmissionBase):
    form_id: int


class SubmissionResponse(SubmissionBase):
    id: int
    form_id: int
    submitted_by_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Field Mapping Schemas
class FieldMappingResponse(BaseModel):
    id: int
    extracted_key: str
    confidence_score: float
    mapping_type: str
    created_at: datetime

    class Config:
        from_attributes = True


# Auth Schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class OllamaExtractionRequest(BaseModel):
    text: str
    prompt: Optional[str] = None
    model: Optional[str] = None


class OllamaExtractionResponse(BaseModel):
    extracted_data: dict
    confidence_score: float
    raw_response: str
