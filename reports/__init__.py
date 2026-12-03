"""
SmartHire AI – Reports Package (Phase 10)
Exposes decoupled Markdown and PDF report generators with timestamping.
"""

from reports.report_generator import (
    generate_markdown_report,
    generate_pdf_report,
    SmartHirePDFReport,
    sanitize_text_for_pdf,
)

__all__ = [
    "generate_markdown_report",
    "generate_pdf_report",
    "SmartHirePDFReport",
    "sanitize_text_for_pdf",
]
