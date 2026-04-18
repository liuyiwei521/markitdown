"""
PDF converter that renders each page and runs Apple Vision OCR.
Best for scanned PDFs where text extraction returns nothing.
"""

import io
import sys
from typing import Any, BinaryIO

from markitdown import DocumentConverter, DocumentConverterResult, StreamInfo
from markitdown._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

from ._apple_vision_ocr import _dependency_exc_info, ocr_image_stream

_pdf_dependency_exc_info = None
try:
    import pdfplumber
except ImportError:
    _pdf_dependency_exc_info = sys.exc_info()


class PdfConverterWithAppleOCR(DocumentConverter):
    """
    Converts PDFs to markdown using Apple Vision OCR.

    Strategy:
    1. Try text extraction with pdfplumber first (fast, for digital PDFs).
    2. If a page returns no text, render it as an image and OCR with Apple Vision.
    """

    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        mimetype = (stream_info.mimetype or "").lower()
        extension = (stream_info.extension or "").lower()
        return extension == ".pdf" or "pdf" in mimetype

    def convert(
        self,
        file_stream: BinaryIO,
        stream_info: StreamInfo,
        **kwargs: Any,
    ) -> DocumentConverterResult:
        if _dependency_exc_info is not None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter=type(self).__name__,
                    extension=".pdf",
                    feature="apple-ocr",
                )
            ) from _dependency_exc_info[1].with_traceback(_dependency_exc_info[2])  # type: ignore[union-attr]

        if _pdf_dependency_exc_info is not None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter=type(self).__name__,
                    extension=".pdf",
                    feature="pdf",
                )
            ) from _pdf_dependency_exc_info[1].with_traceback(_pdf_dependency_exc_info[2])  # type: ignore[union-attr]

        file_stream.seek(0)
        pdf_bytes = io.BytesIO(file_stream.read())

        pages_md: list[str] = []
        with pdfplumber.open(pdf_bytes) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                heading = f"## Page {page_num}"
                text = page.extract_text() or ""
                if text.strip():
                    pages_md.append(f"{heading}\n\n{text.strip()}")
                else:
                    # Scanned page — render and OCR
                    img_stream = io.BytesIO()
                    page.to_image(resolution=300).original.save(img_stream, format="PNG")
                    img_stream.seek(0)
                    ocr_text = ocr_image_stream(img_stream)
                    if ocr_text.strip():
                        pages_md.append(f"{heading}\n\n{ocr_text.strip()}")
                    else:
                        pages_md.append(f"{heading}\n\n*[No text found on this page]*")

        return DocumentConverterResult(markdown="\n\n".join(pages_md))
