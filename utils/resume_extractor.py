"""
Resume Text Extractor Module
Handles secure, local parsing of PDF and DOCX resume documents with robust
validation, empty/corrupted document handling, and scanned PDF detection.
"""

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional, Union
from docx import Document
from pypdf import PdfReader
from pypdf.errors import PdfReadError

# Constants
SUPPORTED_EXTENSIONS = {".pdf", ".docx"}
DEFAULT_MAX_FILE_SIZE_MB = 10.0


@dataclass
class ExtractionResult:
    """Structured result returned by resume document extraction."""
    text: str
    file_name: str
    file_type: str
    file_size_bytes: int
    is_success: bool
    is_scanned: bool = False
    error_message: Optional[str] = None
    page_count: int = 0
    word_count: int = 0
    character_count: int = 0

    @property
    def formatted_file_size(self) -> str:
        """Returns human-readable file size in KB or MB."""
        kb = round(self.file_size_bytes / 1024, 1)
        if kb < 1024:
            return f"{kb} KB"
        return f"{round(kb / 1024, 2)} MB"


def _read_file_bytes_and_name(file_source: Any, file_name: Optional[str] = None) -> tuple[bytes, str]:
    """Helper to safely extract raw bytes and filename from various input types."""
    # Handle Streamlit UploadedFile
    if hasattr(file_source, "name") and hasattr(file_source, "getvalue"):
        name = file_source.name
        content = file_source.getvalue()
        return content, name

    # Handle string or Path file path
    if isinstance(file_source, (str, Path)):
        path = Path(file_source)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        return path.read_bytes(), path.name

    # Handle file-like objects (BytesIO, temp files)
    if hasattr(file_source, "read"):
        name = file_name or getattr(file_source, "name", None)
        if hasattr(file_source, "seek"):
            file_source.seek(0)
        content = file_source.read()
        if not name:
            if content.startswith(b"%PDF"):
                name = "document.pdf"
            elif content.startswith(b"PK\x03\x04"):
                name = "document.docx"
            else:
                name = "document"
        return content, name

    # Handle raw bytes
    if isinstance(file_source, bytes):
        name = file_name
        if not name:
            if file_source.startswith(b"%PDF"):
                name = "document.pdf"
            elif file_source.startswith(b"PK\x03\x04"):
                name = "document.docx"
            else:
                name = "document"
        return file_source, name

    raise ValueError(f"Unsupported file source type: {type(file_source)}")


def extract_resume_document(
    file_source: Any,
    file_name: Optional[str] = None,
    max_size_mb: float = DEFAULT_MAX_FILE_SIZE_MB,
) -> ExtractionResult:
    """
    Validates and extracts plain text from a resume document (PDF or DOCX).
    
    Performs comprehensive validation:
    - Extension checking (.pdf, .docx)
    - File size validation (<= max_size_mb)
    - Empty file detection (0 bytes)
    - Corrupted or malformed file error handling
    - Scanned PDF detection (image-only document with zero extractable text)
    """
    try:
        content_bytes, resolved_name = _read_file_bytes_and_name(file_source, file_name)
    except Exception as e:
        return ExtractionResult(
            text="",
            file_name=file_name or "unknown",
            file_type="unknown",
            file_size_bytes=0,
            is_success=False,
            error_message=f"Unable to read uploaded file: {str(e)}",
        )

    file_size = len(content_bytes)
    ext = Path(resolved_name).suffix.lower()

    # 1. Validate Empty File
    if file_size == 0:
        return ExtractionResult(
            text="",
            file_name=resolved_name,
            file_type=ext.lstrip("."),
            file_size_bytes=0,
            is_success=False,
            error_message="The uploaded file is empty (0 bytes). Please upload a valid document.",
        )

    # 2. Validate File Extension
    if ext not in SUPPORTED_EXTENSIONS:
        return ExtractionResult(
            text="",
            file_name=resolved_name,
            file_type=ext.lstrip(".") or "unknown",
            file_size_bytes=file_size,
            is_success=False,
            error_message=(
                f"Unsupported file format '{ext}'. SmartHire AI supports text-based "
                f"PDF (.pdf) and Microsoft Word (.docx) documents only."
            ),
        )

    # 3. Validate Maximum File Size
    max_allowed_bytes = int(max_size_mb * 1024 * 1024)
    if file_size > max_allowed_bytes:
        return ExtractionResult(
            text="",
            file_name=resolved_name,
            file_type=ext.lstrip("."),
            file_size_bytes=file_size,
            is_success=False,
            error_message=(
                f"File size ({round(file_size / (1024 * 1024), 2)} MB) exceeds the "
                f"maximum allowed limit of {max_size_mb} MB."
            ),
        )

    # 4. Process PDF
    if ext == ".pdf":
        return _extract_from_pdf(content_bytes, resolved_name, file_size)

    # 5. Process DOCX
    if ext == ".docx":
        return _extract_from_docx(content_bytes, resolved_name, file_size)

    return ExtractionResult(
        text="",
        file_name=resolved_name,
        file_type="unknown",
        file_size_bytes=file_size,
        is_success=False,
        error_message="Unexpected error during file type evaluation.",
    )


def _extract_from_pdf(content_bytes: bytes, file_name: str, file_size: int) -> ExtractionResult:
    """Extracts text from every page of a PDF document."""
    try:
        stream = io.BytesIO(content_bytes)
        reader = PdfReader(stream)

        # Check for encrypted or password-protected PDF
        if reader.is_encrypted:
            try:
                # Try empty password in case of default permissions
                decrypted = reader.decrypt("")
                if decrypted == 0:
                    return ExtractionResult(
                        text="",
                        file_name=file_name,
                        file_type="pdf",
                        file_size_bytes=file_size,
                        is_success=False,
                        error_message="The uploaded PDF is password-protected. Please remove the password and try again.",
                    )
            except Exception:
                return ExtractionResult(
                    text="",
                    file_name=file_name,
                    file_type="pdf",
                    file_size_bytes=file_size,
                    is_success=False,
                    error_message="The uploaded PDF is password-protected. Please remove the password and try again.",
                )

        page_count = len(reader.pages)
        if page_count == 0:
            return ExtractionResult(
                text="",
                file_name=file_name,
                file_type="pdf",
                file_size_bytes=file_size,
                is_success=False,
                error_message="The uploaded PDF contains no pages.",
            )

        extracted_pages: list[str] = []
        for page_idx, page in enumerate(reader.pages, 1):
            try:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    extracted_pages.append(page_text.strip())
            except Exception as e:
                # Log or tolerate single-page extraction error
                continue

        combined_text = "\n\n".join(extracted_pages).strip()

        # 7. Detect Scanned PDF (no digital text found)
        if not combined_text or len(combined_text) < 15:
            return ExtractionResult(
                text="",
                file_name=file_name,
                file_type="pdf",
                file_size_bytes=file_size,
                is_success=False,
                is_scanned=True,
                page_count=page_count,
                error_message=(
                    "Scanned Document Detected: This PDF appears to be a scanned image or photo without selectable text. "
                    "SmartHire AI requires digital, selectable text. An Optical Character Recognition (OCR) step is required "
                    "to process scanned images. Please upload a digital text-based PDF or export your resume directly from Word or Google Docs."
                ),
            )

        words = len(combined_text.split())
        chars = len(combined_text)

        return ExtractionResult(
            text=combined_text,
            file_name=file_name,
            file_type="pdf",
            file_size_bytes=file_size,
            is_success=True,
            page_count=page_count,
            word_count=words,
            character_count=chars,
        )

    except PdfReadError as e:
        return ExtractionResult(
            text="",
            file_name=file_name,
            file_type="pdf",
            file_size_bytes=file_size,
            is_success=False,
            error_message=f"Corrupted or invalid PDF structure: {str(e)}",
        )
    except Exception as e:
        return ExtractionResult(
            text="",
            file_name=file_name,
            file_type="pdf",
            file_size_bytes=file_size,
            is_success=False,
            error_message=f"Unexpected error parsing PDF document: {str(e)}",
        )


def _extract_from_docx(content_bytes: bytes, file_name: str, file_size: int) -> ExtractionResult:
    """Extracts text from paragraphs and tables in a DOCX document."""
    try:
        stream = io.BytesIO(content_bytes)
        doc = Document(stream)

        collected_lines: list[str] = []

        # 1. Extract paragraphs
        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                collected_lines.append(text)

        # 2. Extract tables (resumes often format skills/experience in tables)
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                # Deduplicate identical adjacent cells caused by merged columns
                deduped_cells = []
                for cell in cells:
                    if not deduped_cells or cell != deduped_cells[-1]:
                        deduped_cells.append(cell)
                if deduped_cells:
                    collected_lines.append(" | ".join(deduped_cells))

        combined_text = "\n".join(collected_lines).strip()

        if not combined_text:
            return ExtractionResult(
                text="",
                file_name=file_name,
                file_type="docx",
                file_size_bytes=file_size,
                is_success=False,
                error_message="The uploaded Word document (.docx) does not contain any readable text.",
            )

        words = len(combined_text.split())
        chars = len(combined_text)

        return ExtractionResult(
            text=combined_text,
            file_name=file_name,
            file_type="docx",
            file_size_bytes=file_size,
            is_success=True,
            page_count=len(doc.paragraphs),
            word_count=words,
            character_count=chars,
        )

    except Exception as e:
        return ExtractionResult(
            text="",
            file_name=file_name,
            file_type="docx",
            file_size_bytes=file_size,
            is_success=False,
            error_message=f"Failed to read Word document. The file may be corrupted or not a valid .docx: {str(e)}",
        )


def extract_resume_text(uploaded_file: Any) -> str:
    """
    Beginner-friendly convenience wrapper that directly returns extracted text.
    Raises ValueError with a user-friendly error message if extraction fails.
    """
    result = extract_resume_document(uploaded_file)
    if not result.is_success:
        raise ValueError(result.error_message or "Failed to extract text from document.")
    return result.text
