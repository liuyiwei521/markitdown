"""
Apple Vision OCR service using macOS Vision framework.
Requires macOS 10.15+ and pyobjc-framework-Vision.
"""

import sys
from typing import BinaryIO

_dependency_exc_info = None
try:
    if sys.platform != "darwin":
        raise ImportError("Apple Vision OCR is only available on macOS")
    import Quartz
    import Vision
    from Foundation import NSData
except ImportError:
    _dependency_exc_info = sys.exc_info()


def ocr_image_stream(image_stream: BinaryIO, language_correction: bool = True) -> str:
    """
    Run Apple Vision OCR on an image stream.

    Args:
        image_stream: Binary stream of a JPEG, PNG, TIFF, or HEIC image
        language_correction: Whether to apply language correction (more accurate but slower)

    Returns:
        Extracted text, observation lines joined with newlines.

    Raises:
        ImportError: If pyobjc-framework-Vision is not installed or not on macOS
        RuntimeError: If the image could not be decoded or OCR failed
    """
    if _dependency_exc_info is not None:
        raise ImportError(
            "Apple Vision OCR requires macOS and pyobjc-framework-Vision. "
            "Install with: pip install pyobjc-framework-Vision pyobjc-framework-Quartz"
        ) from _dependency_exc_info[1]

    image_stream.seek(0)
    image_bytes = image_stream.read()

    ns_data = NSData.dataWithBytes_length_(image_bytes, len(image_bytes))
    source = Quartz.CGImageSourceCreateWithData(ns_data, None)
    if source is None:
        raise RuntimeError("Could not create CGImageSource from image data")

    cg_image = Quartz.CGImageSourceCreateImageAtIndex(source, 0, None)
    if cg_image is None:
        raise RuntimeError("Could not decode image — unsupported format")

    request = Vision.VNRecognizeTextRequest.alloc().init()
    request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
    request.setUsesLanguageCorrection_(language_correction)
    request.setAutomaticallyDetectsLanguage_(True)

    handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(cg_image, {})
    success, error = handler.performRequests_error_([request], None)
    if not success:
        raise RuntimeError(f"Vision OCR request failed: {error}")

    lines: list[str] = []
    for observation in request.results() or []:
        candidates = observation.topCandidates_(1)
        if candidates:
            lines.append(candidates[0].string())

    return "\n".join(lines)
