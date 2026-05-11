from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories import SubmissionRepository, ExtractionRepository, FormRepository
from app.services import FieldMappingService, OllamaService
from app.schemas import SubmissionCreate, SubmissionResponse, OllamaExtractionRequest, OllamaExtractionResponse
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/submissions", tags=["submissions"])
mapping_service = FieldMappingService()


@router.post("/", response_model=SubmissionResponse)
async def create_submission(
    submission: SubmissionCreate,
    user_id: int = 1,  # TODO: Get from authenticated user
    db: Session = Depends(get_db),
):
    """Create form submission"""
    try:
        # Verify form exists
        form = FormRepository.get_by_id(db, submission.form_id)
        if not form:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Form not found",
            )

        # Create submission
        new_submission = SubmissionRepository.create(
            db=db,
            form_id=submission.form_id,
            form_data=submission.form_data,
            submitted_by_id=user_id,
            document_id=None,  # TODO: Get from request if available
        )

        logger.info(f"Submission created: {new_submission.id}")
        return new_submission
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Submission creation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
):
    """Get submission by ID"""
    submission = SubmissionRepository.get_by_id(db, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found",
        )
    return submission


@router.get("/form/{form_id}", response_model=List[SubmissionResponse])
async def get_form_submissions(
    form_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Get submissions for a form"""
    submissions = SubmissionRepository.get_by_form(db, form_id, skip=skip, limit=limit)
    return submissions


@router.post("/extract", response_model=OllamaExtractionResponse)
async def extract_with_ollama(request: OllamaExtractionRequest):
    """Extract structured data using Ollama"""
    try:
        ollama_service = OllamaService()
        extracted_data, confidence_score, raw_response = ollama_service.extract_structured_data(
            text=request.text,
            prompt_template=request.prompt,
        )

        logger.info(f"Extraction completed with confidence: {confidence_score}")

        return {
            "extracted_data": extracted_data,
            "confidence_score": confidence_score,
            "raw_response": raw_response,
        }
    except Exception as e:
        logger.error(f"Ollama extraction failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/auto-fill/{document_id}/{form_id}")
async def auto_fill_form(
    document_id: int,
    form_id: int,
    db: Session = Depends(get_db),
):
    """Auto-fill form with extracted data from document"""
    try:
        # Get extraction
        extraction = ExtractionRepository.get_by_document(db, document_id)
        if not extraction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Extraction not found",
            )

        # Get form
        form = FormRepository.get_by_id(db, form_id)
        if not form:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Form not found",
            )

        # Map fields
        extracted_data = extraction.structured_data
        form_fields = form.fields

        field_definitions = [
            {
                "field_name": f.field_name,
                "mapping_key": f.mapping_key,
            }
            for f in form_fields
        ]

        mapped_data = mapping_service.map_fields(
            extracted_data, field_definitions, threshold=0.6
        )

        logger.info(f"Form auto-filled with {len(mapped_data)} fields")

        return {
            "form_id": form_id,
            "document_id": document_id,
            "mapped_fields": mapped_data,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Auto-fill failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
