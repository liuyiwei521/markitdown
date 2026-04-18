"""
Plugin registration for markitdown-apple-ocr.
Registers Apple Vision OCR converters with priority -1.0 so they run
before the built-in converters (priority 0.0).
"""

from typing import Any
from markitdown import MarkItDown

from ._image_converter_with_ocr import ImageConverterWithAppleOCR
from ._pdf_converter_with_apple_ocr import PdfConverterWithAppleOCR

__plugin_interface_version__ = 1

# Run before built-in converters (priority 0.0)
_PRIORITY = -1.0


def register_converters(markitdown: MarkItDown, **kwargs: Any) -> None:
    markitdown.register_converter(ImageConverterWithAppleOCR(), priority=_PRIORITY)
    markitdown.register_converter(PdfConverterWithAppleOCR(), priority=_PRIORITY)
