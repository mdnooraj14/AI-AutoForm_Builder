import logging
from typing import Optional
import io
from PIL import Image
import cv2
import numpy as np

logger = logging.getLogger(__name__)


class OCRService:
    """Unified OCR service supporting multiple engines"""

    def __init__(self, engine: str = "paddleocr"):
        self.engine = engine
        self._initialize_engine()

    def _initialize_engine(self):
        """Initialize OCR engine"""
        try:
            if self.engine == "paddleocr":
                try:
                    from paddleocr import PaddleOCR
                    self.ocr = PaddleOCR(use_angle_cls=True, lang='en')
                    logger.info("PaddleOCR initialized successfully")
                except ImportError:
                    logger.warning("PaddleOCR not available, falling back to Tesseract")
                    self._init_tesseract()
            elif self.engine == "tesseract":
                self._init_tesseract()
        except Exception as e:
            logger.error(f"Failed to initialize OCR: {e}")
            raise

    def _init_tesseract(self):
        """Initialize Tesseract OCR"""
        try:
            import pytesseract
            self.ocr = pytesseract
            logger.info("Tesseract OCR initialized successfully")
        except ImportError:
            logger.error("Tesseract OCR not available")
            raise

    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results
        - Convert to grayscale
        - Apply thresholding
        - Reduce noise
        """
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Apply Gaussian blur to reduce noise
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)

            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )

            # Denoise
            denoised = cv2.morphologyEx(
                thresh, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            )

            return denoised
        except Exception as e:
            logger.error(f"Image preprocessing failed: {e}")
            return image

    def extract_text_from_image(self, image_path: str) -> tuple[str, dict]:
        """Extract text from image using OCR"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Failed to read image: {image_path}")

            # Preprocess
            processed_image = self.preprocess_image(image)

            # Extract text based on engine
            if self.engine == "paddleocr":
                result = self.ocr.ocr(processed_image, cls=True)
                text = self._parse_paddle_result(result)
            else:
                text = self.ocr.image_to_string(processed_image)

            return text, {"engine": self.engine, "status": "success"}

        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return "", {"engine": self.engine, "status": "failed", "error": str(e)}

    def extract_text_from_pdf(self, pdf_path: str) -> tuple[str, dict]:
        """Extract text from PDF"""
        try:
            import fitz  # PyMuPDF
            
            document = fitz.open(pdf_path)
            full_text = ""

            for page_num in range(len(document)):
                page = document[page_num]
                
                # First try to extract text directly
                text = page.get_text()
                
                if not text.strip():
                    # If no text extracted, render as image and use OCR
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    image_path = f"/tmp/page_{page_num}.png"
                    pix.save(image_path)
                    text, _ = self.extract_text_from_image(image_path)

                full_text += text + "\n"

            return full_text, {"engine": self.engine, "status": "success", "pages": len(document)}

        except ImportError:
            logger.error("PyMuPDF not installed. Install with: pip install PyMuPDF")
            return "", {"status": "failed", "error": "PyMuPDF not installed"}
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return "", {"status": "failed", "error": str(e)}

    def extract_text_from_docx(self, docx_path: str) -> tuple[str, dict]:
        """Extract text from DOCX"""
        try:
            from docx import Document
            
            doc = Document(docx_path)
            full_text = ""

            for para in doc.paragraphs:
                full_text += para.text + "\n"

            # Also extract from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        full_text += cell.text + "\n"

            return full_text, {"engine": "docx", "status": "success"}

        except ImportError:
            logger.error("python-docx not installed")
            return "", {"status": "failed", "error": "python-docx not installed"}
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            return "", {"status": "failed", "error": str(e)}

    def extract_text(self, file_path: str, file_type: str) -> tuple[str, dict]:
        """
        Extract text from file based on type
        file_type: 'pdf', 'image', 'docx'
        """
        logger.info(f"Extracting text from {file_type}: {file_path}")

        if file_type.lower() in ['pdf']:
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in ['jpg', 'jpeg', 'png', 'bmp', 'image']:
            return self.extract_text_from_image(file_path)
        elif file_type.lower() in ['docx', 'doc']:
            return self.extract_text_from_docx(file_path)
        else:
            return "", {"status": "failed", "error": f"Unsupported file type: {file_type}"}

    def _parse_paddle_result(self, result: list) -> str:
        """Parse PaddleOCR result"""
        text = ""
        if result:
            for line in result:
                for word_info in line:
                    text += word_info[1][0] + " "
                text += "\n"
        return text.strip()
