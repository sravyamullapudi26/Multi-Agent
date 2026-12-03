"""
Unit Tests for Resume Text Extraction Module (Phase 3)
Verifies PDF, DOCX, validation rules, scanned document detection, and error handling.
Runs standalone with standard Python without requiring external test runners.
"""

import io
import sys
from pathlib import Path
import pypdf
import docx

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.resume_extractor import (
    extract_resume_document,
    extract_resume_text,
    ExtractionResult,
)


def _generate_text_pdf(text: str = "Candidate: Sravya\nSkills: Python, Machine Learning, CrewAI") -> bytes:
    """Creates a valid in-memory PDF with extractable text."""
    clean_text = text.replace("(", "").replace(")", "").replace("\n", " ")
    pdf_content = f"""%PDF-1.4
1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj
2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj
3 0 obj << /Type /Page /Parent 2 0 R /Resources << /Font << /F1 4 0 R >> >> /MediaBox [0 0 612 792] /Contents 5 0 R >> endobj
4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj
5 0 obj << /Length {len(clean_text) + 35} >> stream
BT
/F1 12 Tf
72 712 Td
({clean_text}) Tj
ET
endstream
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000229 00000 n 
0000000305 00000 n 
trailer << /Size 6 /Root 1 0 R >>
startxref
500
%%EOF
"""
    return pdf_content.encode("latin-1")


def _generate_docx_with_tables() -> bytes:
    """Generates a valid in-memory DOCX with paragraphs and tables."""
    doc = docx.Document()
    doc.add_heading("Sravya - AI Engineer", level=0)
    doc.add_paragraph("Summary: Experienced in Generative AI, CrewAI, and Python.")
    doc.add_paragraph("Education: B.Tech in Computer Science & AI")

    # Add a table (simulating skills & project tables common in resumes)
    table = doc.add_table(rows=2, cols=2)
    table.rows[0].cells[0].text = "Skill"
    table.rows[0].cells[1].text = "Proficiency"
    table.rows[1].cells[0].text = "Python"
    table.rows[1].cells[1].text = "Advanced"

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_extract_valid_pdf():
    """Verify text is accurately extracted from text-based PDF documents."""
    pdf_bytes = _generate_text_pdf("Candidate: Sravya Skills: Python, Machine Learning, CrewAI")
    result = extract_resume_document(pdf_bytes, file_name="resume.pdf")

    assert result.is_success is True, f"Expected success but got: {result.error_message}"
    assert "Sravya" in result.text
    assert "Python" in result.text
    assert result.file_type == "pdf"
    assert result.word_count > 0
    assert result.is_scanned is False
    assert result.error_message is None
    print("  [PASS] test_extract_valid_pdf")


def test_extract_valid_docx():
    """Verify paragraphs and tables are extracted from DOCX files."""
    docx_bytes = _generate_docx_with_tables()
    result = extract_resume_document(docx_bytes, file_name="resume.docx")

    assert result.is_success is True, f"Expected success but got: {result.error_message}"
    assert "Sravya - AI Engineer" in result.text
    assert "Generative AI" in result.text
    # Table rows should be separated with pipe delimiter
    assert "Python | Advanced" in result.text
    assert result.file_type == "docx"
    assert result.word_count > 0
    print("  [PASS] test_extract_valid_docx")


def test_scanned_pdf_detection():
    """Verify scanned PDFs (blank / image-only with no text) trigger helpful OCR warnings."""
    writer = pypdf.PdfWriter()
    writer.add_blank_page(width=300, height=300)
    buf = io.BytesIO()
    writer.write(buf)
    scanned_pdf_bytes = buf.getvalue()

    result = extract_resume_document(scanned_pdf_bytes, file_name="scanned_resume.pdf")

    assert result.is_success is False
    assert result.is_scanned is True
    assert result.text == ""
    assert "Scanned Document Detected" in result.error_message
    assert "OCR" in result.error_message
    print("  [PASS] test_scanned_pdf_detection")


def test_unsupported_file_extension():
    """Verify unsupported file extensions are rejected with a clear message."""
    dummy_bytes = b"Just plain text file content"
    result = extract_resume_document(dummy_bytes, file_name="resume.txt")

    assert result.is_success is False
    assert "Unsupported file format '.txt'" in result.error_message
    print("  [PASS] test_unsupported_file_extension")


def test_empty_file_validation():
    """Verify empty 0-byte files are caught and handled gracefully."""
    empty_bytes = b""
    result = extract_resume_document(empty_bytes, file_name="empty_resume.pdf")

    assert result.is_success is False
    assert "empty (0 bytes)" in result.error_message
    print("  [PASS] test_empty_file_validation")


def test_max_file_size_validation():
    """Verify files exceeding maximum size limit are rejected."""
    oversized_bytes = b"A" * 5000
    result = extract_resume_document(oversized_bytes, file_name="large_resume.pdf", max_size_mb=0.002)

    assert result.is_success is False
    assert "exceeds the maximum allowed limit" in result.error_message
    print("  [PASS] test_max_file_size_validation")


def test_corrupted_pdf_handling():
    """Verify corrupted PDF bytes produce clean error message instead of crashing."""
    corrupted_bytes = b"%PDF-1.4 corrupted garbage bytes here..."
    result = extract_resume_document(corrupted_bytes, file_name="corrupt.pdf")

    assert result.is_success is False
    assert "corrupted" in result.error_message.lower() or "error" in result.error_message.lower()
    print("  [PASS] test_corrupted_pdf_handling")


def test_corrupted_docx_handling():
    """Verify corrupted DOCX bytes produce clean error message instead of crashing."""
    corrupted_bytes = b"PK\x03\x04corrupted zip archive"
    result = extract_resume_document(corrupted_bytes, file_name="corrupt.docx")

    assert result.is_success is False
    assert "failed to read word document" in result.error_message.lower()
    print("  [PASS] test_corrupted_docx_handling")


def test_extract_resume_text_convenience_function():
    """Verify extract_resume_text returns text on success and raises ValueError on failure."""
    pdf_bytes = _generate_text_pdf("Candidate: Sravya Valid")
    extracted_text = extract_resume_text(io.BytesIO(pdf_bytes))
    assert "Sravya" in extracted_text

    raised = False
    try:
        extract_resume_text(io.BytesIO(b""))
    except ValueError as e:
        raised = True
        assert "empty" in str(e).lower()
    assert raised is True
    print("  [PASS] test_extract_resume_text_convenience_function")


if __name__ == "__main__":
    print("Running Phase 3 Resume Text Extraction Tests:")
    test_extract_valid_pdf()
    test_extract_valid_docx()
    test_scanned_pdf_detection()
    test_unsupported_file_extension()
    test_empty_file_validation()
    test_max_file_size_validation()
    test_corrupted_pdf_handling()
    test_corrupted_docx_handling()
    test_extract_resume_text_convenience_function()
    print("\nAll 9 Phase 3 Resume Extractor Unit Tests Passed Successfully!")
