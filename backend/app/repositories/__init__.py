from sqlalchemy.orm import Session
from app.models import User, Form, FormField, UploadedDocument, ExtractedData, Submission
from app.core.security import get_password_hash, verify_password
from typing import Optional


class UserRepository:
    """User data operations"""

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def create(db: Session, email: str, username: str, password: str, full_name: str = None) -> User:
        hashed_password = get_password_hash(password)
        user = User(
            email=email,
            username=username,
            hashed_password=hashed_password,
            full_name=full_name,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user


class FormRepository:
    """Form data operations"""

    @staticmethod
    def get_by_id(db: Session, form_id: int) -> Optional[Form]:
        return db.query(Form).filter(Form.id == form_id).first()

    @staticmethod
    def get_all(db: Session, skip: int = 0, limit: int = 100):
        return db.query(Form).offset(skip).limit(limit).all()

    @staticmethod
    def create(db: Session, title: str, description: str, schema: dict, created_by_id: int) -> Form:
        form = Form(
            title=title,
            description=description,
            schema=schema,
            created_by_id=created_by_id,
        )
        db.add(form)
        db.commit()
        db.refresh(form)
        return form

    @staticmethod
    def update(db: Session, form_id: int, **kwargs) -> Optional[Form]:
        form = db.query(Form).filter(Form.id == form_id).first()
        if form:
            for key, value in kwargs.items():
                setattr(form, key, value)
            db.commit()
            db.refresh(form)
        return form


class DocumentRepository:
    """Document data operations"""

    @staticmethod
    def get_by_id(db: Session, doc_id: int) -> Optional[UploadedDocument]:
        return db.query(UploadedDocument).filter(UploadedDocument.id == doc_id).first()

    @staticmethod
    def create(
        db: Session,
        file_name: str,
        file_path: str,
        file_type: str,
        file_size: int,
        uploaded_by_id: int,
    ) -> UploadedDocument:
        document = UploadedDocument(
            file_name=file_name,
            file_path=file_path,
            file_type=file_type,
            file_size=file_size,
            uploaded_by_id=uploaded_by_id,
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        return document

    @staticmethod
    def update_status(db: Session, doc_id: int, status: str) -> Optional[UploadedDocument]:
        document = db.query(UploadedDocument).filter(UploadedDocument.id == doc_id).first()
        if document:
            document.status = status
            db.commit()
            db.refresh(document)
        return document


class ExtractionRepository:
    """Extraction data operations"""

    @staticmethod
    def create(
        db: Session,
        document_id: int,
        raw_text: str,
        structured_data: dict,
        confidence_score: float,
        processing_time: float,
    ) -> ExtractedData:
        extraction = ExtractedData(
            document_id=document_id,
            raw_text=raw_text,
            structured_data=structured_data,
            confidence_score=confidence_score,
            processing_time=processing_time,
        )
        db.add(extraction)
        db.commit()
        db.refresh(extraction)
        return extraction

    @staticmethod
    def get_by_document(db: Session, document_id: int) -> Optional[ExtractedData]:
        return db.query(ExtractedData).filter(ExtractedData.document_id == document_id).first()


class SubmissionRepository:
    """Submission data operations"""

    @staticmethod
    def create(
        db: Session,
        form_id: int,
        form_data: dict,
        submitted_by_id: int,
        document_id: int = None,
    ) -> Submission:
        submission = Submission(
            form_id=form_id,
            form_data=form_data,
            submitted_by_id=submitted_by_id,
            document_id=document_id,
        )
        db.add(submission)
        db.commit()
        db.refresh(submission)
        return submission

    @staticmethod
    def get_by_id(db: Session, submission_id: int) -> Optional[Submission]:
        return db.query(Submission).filter(Submission.id == submission_id).first()

    @staticmethod
    def get_by_form(db: Session, form_id: int, skip: int = 0, limit: int = 100):
        return (
            db.query(Submission)
            .filter(Submission.form_id == form_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
