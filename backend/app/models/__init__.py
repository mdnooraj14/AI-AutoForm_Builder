from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    role = Column(Enum(UserRole), default=UserRole.USER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    forms = relationship("Form", back_populates="created_by")
    documents = relationship("UploadedDocument", back_populates="uploaded_by")
    submissions = relationship("Submission", back_populates="submitted_by")


class Form(Base):
    __tablename__ = "forms"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    version = Column(Integer, default=1)
    schema = Column(JSON, nullable=False)  # Form schema as JSON
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_by = relationship("User", back_populates="forms")
    fields = relationship("FormField", back_populates="form", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="form")
    versions = relationship("FormVersion", back_populates="form", cascade="all, delete-orphan")


class FormVersion(Base):
    __tablename__ = "form_versions"

    id = Column(Integer, primary_key=True, index=True)
    form_id = Column(Integer, ForeignKey("forms.id"), nullable=False)
    version_number = Column(Integer, nullable=False)
    schema = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    form = relationship("Form", back_populates="versions")


class FormField(Base):
    __tablename__ = "form_fields"

    id = Column(Integer, primary_key=True, index=True)
    form_id = Column(Integer, ForeignKey("forms.id"), nullable=False)
    field_name = Column(String(255), nullable=False)
    field_type = Column(String(50), nullable=False)  # text, textarea, email, etc.
    label = Column(String(255), nullable=False)
    placeholder = Column(String(255))
    required = Column(Boolean, default=False)
    validation_rules = Column(JSON)  # Validation rules as JSON
    default_value = Column(Text)
    mapping_key = Column(String(255))  # Key to map extracted data
    order = Column(Integer)
    visible = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    form = relationship("Form", back_populates="fields")
    mappings = relationship("FieldMapping", back_populates="field")


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(Integer, primary_key=True, index=True)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, image, docx
    file_size = Column(Integer)  # in bytes
    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String(50), default="uploaded")  # uploaded, processing, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    uploaded_by = relationship("User", back_populates="documents")
    extracted_data = relationship("ExtractedData", back_populates="document", uselist=False)
    extraction_logs = relationship("ExtractionLog", back_populates="document")


class ExtractedData(Base):
    __tablename__ = "extracted_data"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id"), nullable=False)
    raw_text = Column(Text)  # OCR extracted text
    structured_data = Column(JSON)  # AI extracted JSON data
    confidence_score = Column(Float)  # Overall confidence (0-1)
    processing_time = Column(Float)  # in seconds
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    document = relationship("UploadedDocument", back_populates="extracted_data")


class ExtractionLog(Base):
    __tablename__ = "extraction_logs"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id"), nullable=False)
    stage = Column(String(100))  # ocr, extraction, validation
    status = Column(String(50))  # pending, processing, completed, failed
    message = Column(Text)
    error_details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    document = relationship("UploadedDocument", back_populates="extraction_logs")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    form_id = Column(Integer, ForeignKey("forms.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("uploaded_documents.id"))
    submitted_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    form_data = Column(JSON, nullable=False)  # Submitted form data
    status = Column(String(50), default="draft")  # draft, submitted, approved, rejected
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    form = relationship("Form", back_populates="submissions")
    submitted_by = relationship("User", back_populates="submissions")


class FieldMapping(Base):
    __tablename__ = "field_mappings"

    id = Column(Integer, primary_key=True, index=True)
    field_id = Column(Integer, ForeignKey("form_fields.id"), nullable=False)
    extracted_key = Column(String(255), nullable=False)  # Key from extracted data
    confidence_score = Column(Float)  # Mapping confidence (0-1)
    mapping_type = Column(String(50))  # exact, synonym, semantic
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    field = relationship("FormField", back_populates="mappings")
