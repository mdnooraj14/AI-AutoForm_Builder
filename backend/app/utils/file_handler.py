import os
import uuid
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class FileUploadHandler:
    """Handle file uploads and storage"""

    ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".bmp", ".docx", ".doc"}
    ALLOWED_MIMETYPES = {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/bmp",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
    }

    def __init__(self, upload_directory: str = "./uploads"):
        self.upload_directory = Path(upload_directory)
        self.upload_directory.mkdir(parents=True, exist_ok=True)

    def is_file_allowed(self, filename: str, mimetype: str = None) -> bool:
        """Check if file is allowed"""
        if not filename:
            return False

        ext = Path(filename).suffix.lower()
        if ext not in self.ALLOWED_EXTENSIONS:
            logger.warning(f"File extension not allowed: {ext}")
            return False

        if mimetype and mimetype not in self.ALLOWED_MIMETYPES:
            logger.warning(f"MIME type not allowed: {mimetype}")
            return False

        return True

    def save_file(self, file_content: bytes, original_filename: str) -> tuple[str, str]:
        """
        Save uploaded file

        Returns:
            Tuple of (file_id, file_path)
        """
        if not self.is_file_allowed(original_filename):
            raise ValueError(f"File not allowed: {original_filename}")

        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_ext = Path(original_filename).suffix.lower()
        filename = f"{file_id}{file_ext}"

        # Create date-based subdirectory
        date_dir = datetime.utcnow().strftime("%Y/%m/%d")
        save_dir = self.upload_directory / date_dir
        save_dir.mkdir(parents=True, exist_ok=True)

        file_path = save_dir / filename

        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)

        logger.info(f"File saved: {file_path}")
        return file_id, str(file_path)

    def delete_file(self, file_path: str) -> bool:
        """Delete file"""
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file: {e}")
            return False

    def get_file_info(self, file_path: str) -> dict:
        """Get file information"""
        try:
            path = Path(file_path)
            if not path.exists():
                return {}

            return {
                "size": path.stat().st_size,
                "created": path.stat().st_ctime,
                "modified": path.stat().st_mtime,
                "extension": path.suffix,
            }
        except Exception as e:
            logger.error(f"Failed to get file info: {e}")
            return {}
