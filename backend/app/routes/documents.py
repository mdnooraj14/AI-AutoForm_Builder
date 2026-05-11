from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories import DocumentRepository, ExtractionRepository
from app.services import OCRService
from app.schemas import DocumentUploadResponse, ExtractedDataResponse
from app.utils import FileUploadHandler
from app.core.config import get_settings
import logging
import time

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/documents", tags=["documents"])
file_handler = FileUploadHandler(settings.upload_directory)


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: int = 1,  # TODO: Get from authenticated user
    db: Session = Depends(get_db),
):
    """Upload document for processing"""
    try:
        # Read file content
        content = await file.read()

        # Validate file
        if not file_handler.is_file_allowed(file.filename, file.content_type):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File type not allowed",
            )

        # Save file
        file_id, file_path = file_handler.save_file(content, file.filename)

        # Get file extension for type
        file_ext = file.filename.split(".")[-1].lower()
        if file_ext == "pdf":
            file_type = "pdf"
        elif file_ext in ["jpg", "jpeg", "png", "bmp"]:
            file_type = "image"
        elif file_ext in ["docx", "doc"]:
            file_type = "docx"
        else:
            file_type = "unknown"

        # Save to database
        document = DocumentRepository.create(
            db=db,
            file_name=file.filename,
            file_path=file_path,
            file_type=file_type,
            file_size=len(content),
            uploaded_by_id=user_id,
        )

        logger.info(f"Document uploaded: {document.id} - {file.filename}")

        return document

    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/extract/{document_id}")
async def extract_from_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Extract text and structured data from document"""
    try:
        # Get document
        document = DocumentRepository.get_by_id(db, document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found",
            )

        # Update status
        DocumentRepository.update_status(db, document_id, "processing")

        # Extract text using OCR
        logger.info(f"Starting OCR for document {document_id}")
        start_time = time.time()

        ocr_service = OCRService(engine=settings.ocr_engine)
        raw_text, ocr_info = ocr_service.extract_text(
            document.file_path, document.file_type
        )

        processing_time = time.time() - start_time

        logger.info(f"OCR completed in {processing_time:.2f}s, extracted {len(raw_text)} chars")

        # Save extracted data
        extraction = ExtractionRepository.create(
            db=db,
            document_id=document_id,
            raw_text=raw_text,
            structured_data={"ocr_info": ocr_info},
            confidence_score=1.0,
            processing_time=processing_time,
        )

        # Update status
        DocumentRepository.update_status(db, document_id, "completed")

        return extraction

    except Exception as e:
        logger.error(f"Extraction failed: {e}")
        DocumentRepository.update_status(db, document_id, "failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/extraction/{document_id}", response_model=ExtractedDataResponse)
async def get_extraction(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Get extraction results for document"""
    extraction = ExtractionRepository.get_by_document(db, document_id)
    if not extraction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Extraction not found",
        )
    return extraction
