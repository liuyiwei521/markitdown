"""
Image converter using Apple Vision OCR.
Replaces the built-in ImageConverter to add local OCR without an LLM.
"""

import sys
from typing import Any, BinaryIO

from markitdown import DocumentConverter, DocumentConverterResult, StreamInfo
from markitdown._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

from ._apple_vision_ocr import _dependency_exc_info, ocr_image_stream

ACCEPTED_MIME_PREFIXES = ["image/jpeg", "image/png", "image/tiff", "image/heic"]
ACCEPTED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".tiff", ".tif", ".heic", ".heif"]


class ImageConverterWithAppleOCR(DocumentConverter):
    """
    Converts images to markdown using Apple Vision OCR (macOS only).
    Runs entirely on-device — no LLM or network required.
    Falls back to the built-in ImageConverter behavior when OCR is unavailable.
    """

    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        mimetype = (stream_info.mimetype or "").lower()
        extension = (stream_info.extension or "").lower()

        if extension in ACCEPTED_EXTENSIONS:
            return True
        for prefix in ACCEPTED_MIME_PREFIXES:
            if mimetype.startswith(prefix):
                return True
        return False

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
                    extension=stream_info.extension or ".jpg",
                    feature="apple-ocr",
                )
            ) from _dependency_exc_info[1].with_traceback(_dependency_exc_info[2])  # type: ignore[union-attr]

        text = ocr_image_stream(file_stream)
        return DocumentConverterResult(markdown=text.strip())
