from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.repositories import FormRepository
from app.schemas import FormCreate, FormResponse, FormUpdate
from typing import List
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/forms", tags=["forms"])


@router.post("/", response_model=FormResponse)
async def create_form(
    form: FormCreate,
    user_id: int = 1,  # TODO: Get from authenticated user
    db: Session = Depends(get_db),
):
    """Create new form"""
    try:
        new_form = FormRepository.create(
            db=db,
            title=form.title,
            description=form.description,
            schema=form.schema,
            created_by_id=user_id,
        )
        logger.info(f"Form created: {new_form.id} - {form.title}")
        return new_form
    except Exception as e:
        logger.error(f"Form creation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.get("/{form_id}", response_model=FormResponse)
async def get_form(
    form_id: int,
    db: Session = Depends(get_db),
):
    """Get form by ID"""
    form = FormRepository.get_by_id(db, form_id)
    if not form:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Form not found",
        )
    return form


@router.get("/", response_model=List[FormResponse])
async def list_forms(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """List all forms"""
    forms = FormRepository.get_all(db, skip=skip, limit=limit)
    return forms


@router.put("/{form_id}", response_model=FormResponse)
async def update_form(
    form_id: int,
    form_update: FormUpdate,
    db: Session = Depends(get_db),
):
    """Update form"""
    try:
        existing_form = FormRepository.get_by_id(db, form_id)
        if not existing_form:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Form not found",
            )

        update_data = form_update.dict(exclude_unset=True)
        updated_form = FormRepository.update(db, form_id, **update_data)

        logger.info(f"Form updated: {form_id}")
        return updated_form
    except Exception as e:
        logger.error(f"Form update failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )
