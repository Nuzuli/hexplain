"""hexplain: explain hexadecimal strings in plain language."""

from .core import HexReport, describe, detect_file_type, encode_text, explain, render

__version__ = "0.1.0"

__all__ = [
    "HexReport",
    "__version__",
    "describe",
    "detect_file_type",
    "encode_text",
    "explain",
    "render",
]
