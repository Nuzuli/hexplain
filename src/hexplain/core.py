"""Explain hexadecimal strings in plain language. Zero dependencies."""

from __future__ import annotations

import colorsys
import re
from dataclasses import dataclass, field

_HEX_DIGITS = set("0123456789abcdefABCDEF")

# Magic-byte signatures: (prefix, name). Checked longest-first at runtime.
MAGIC: list[tuple[bytes, str]] = [
    (b"\x89PNG\r\n\x1a\n", "PNG image"),
    (b"\xff\xd8\xff", "JPEG image"),
    (b"GIF87a", "GIF image"),
    (b"GIF89a", "GIF image"),
    (b"%PDF-", "PDF document"),
    (b"PK\x03\x04", "ZIP archive (also .docx/.xlsx/.apk/.jar)"),
    (b"\x1f\x8b", "gzip compressed data"),
    (b"ID3", "MP3 audio (ID3 tag)"),
    (b"\xff\xfb", "MP3 audio"),
    (b"OggS", "Ogg media (audio/video)"),
    (b"RIFF", "RIFF container (WAV audio or WebP image)"),
    (b"\x7fELF", "ELF executable (Linux)"),
    (b"MZ", "Windows executable (.exe/.dll)"),
    (b"SQLite format 3\x00", "SQLite database"),
    (b"Rar!\x1a\x07", "RAR archive"),
    (b"7z\xbc\xaf\x27\x1c", "7-Zip archive"),
    (b"\xca\xfe\xba\xbe", "Java class file"),
    (b"\xfe\xed\xfa\xce", "Mach-O executable (macOS)"),
    (b"BM", "BMP image"),
]


@dataclass
class HexReport:
    """Result of explaining one hex string."""

    original: str
    valid: bool
    data: bytes = b""
    notes: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    fixes: list[str] = field(default_factory=list)

    @property
    def byte_count(self) -> int:
        return len(self.data)

    @property
    def normalized(self) -> str:
        return self.data.hex()

    def as_dict(self) -> dict:
        info = describe(self.data) if self.valid else {}
        return {
            "input": self.original,
            "valid": self.valid,
            "normalized_hex": self.normalized if self.valid else None,
            "byte_count": self.byte_count if self.valid else None,
            "notes": self.notes,
            "problems": self.problems,
            "fixes": self.fixes,
            **info,
        }


def parse_hex(text: str) -> HexReport:
    """Parse a hex string, tolerating common decorations, diagnosing the rest."""
    report = HexReport(original=text, valid=False)
    s = text.strip()
    if not s:
        report.problems.append("empty input: there is no hex to explain")
        report.fixes.append('pass a hex string, e.g. hexplain "48656c6c6f"')
        return report

    if s.startswith("#"):
        report.notes.append("leading '#': looks like a CSS color code")
        s = s[1:]
    if s.lower().startswith("0x"):
        report.notes.append("leading '0x': the usual prefix for a hex number")
        s = s[2:]
    if "\\x" in s:
        report.notes.append(r"'\x' escapes: the way Python/C write raw bytes")
        s = s.replace("\\x", "")

    separators = [c for c in " :-_" if c in s]
    if separators:
        shown = ", ".join(repr(c) for c in separators)
        report.notes.append(f"separators ({shown}) ignored; bytes are read in pairs")
        for c in separators:
            s = s.replace(c, "")

    bad = [(i, c) for i, c in enumerate(s) if c not in _HEX_DIGITS]
    if bad:
        for i, c in bad[:5]:
            report.problems.append(
                f"character {c!r} at position {i + 1} is not a hex digit (0-9, a-f)"
            )
        report.fixes.append(
            "remove or replace those characters; hex only uses 0-9 and a-f"
        )
        return report

    if len(s) % 2 == 1:
        report.problems.append(
            f"odd number of hex digits ({len(s)}): every byte needs exactly 2 digits"
        )
        report.fixes.append(
            f"a digit is probably missing; padding the front gives 0{s.lower()}"
        )
        return report

    report.data = bytes.fromhex(s)
    report.valid = True
    if s != s.lower() and s != s.upper():
        report.notes.append("mixed upper/lowercase is fine; hex is case-insensitive")
    return report


def detect_file_type(data: bytes) -> str | None:
    """Recognize common file types from their first bytes (magic bytes)."""
    if len(data) >= 8 and data[4:8] == b"ftyp":
        return "MP4/MOV video (ftyp box)"
    if data[:4] == b"RIFF" and len(data) >= 12:
        if data[8:12] == b"WAVE":
            return "WAV audio"
        if data[8:12] == b"WEBP":
            return "WebP image"
    for prefix, name in sorted(MAGIC, key=lambda item: -len(item[0])):
        if data.startswith(prefix):
            return name
    return None


def describe(data: bytes) -> dict:
    """Plain facts about raw bytes: text, file type, color, number, spread."""
    info: dict = {}
    if not data:
        return info

    printable = sum(1 for b in data if 32 <= b <= 126 or b in (9, 10, 13))
    info["printable_percent"] = round(100 * printable / len(data))
    try:
        text = data.decode("utf-8")
        if all(c.isprintable() or c in "\t\n\r" for c in text):
            info["utf8_text"] = text
    except UnicodeDecodeError:
        pass

    file_type = detect_file_type(data)
    if file_type:
        info["file_type"] = file_type

    if len(data) in (3, 4):
        r, g, b = data[0], data[1], data[2]
        h, lightness, sat = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        color: dict = {
            "css": "#" + data[:3].hex(),
            "rgb": [r, g, b],
            "hsl": [round(h * 360), round(sat * 100), round(lightness * 100)],
        }
        if len(data) == 4:
            color["alpha"] = data[3]
        info["as_color"] = color

    if len(data) == 6:
        info["as_mac_address"] = ":".join(f"{b:02x}" for b in data)

    if len(data) <= 8:
        info["as_integer_big_endian"] = int.from_bytes(data, "big")
        info["as_integer_little_endian"] = int.from_bytes(data, "little")

    info["unique_bytes"] = len(set(data))
    info["all_zero"] = all(b == 0 for b in data)
    return info


def encode_text(text: str) -> str:
    """Encode text as hex (UTF-8 bytes)."""
    return text.encode("utf-8").hex()


def explain(text: str) -> HexReport:
    """Parse and explain one hex string."""
    return parse_hex(text)


_WORDS = {
    "en": {
        "valid": "Valid hex",
        "invalid": "Not valid hex",
        "bytes": "bytes",
        "byte": "byte",
        "normalized": "Normalized",
        "text": "As UTF-8 text",
        "printable": "printable characters",
        "file_type": "Starts like a",
        "color": "As a color",
        "mac": "As a MAC address",
        "int_be": "As a big-endian integer",
        "int_le": "As a little-endian integer",
        "unique": "different byte values",
        "all_zero": "all bytes are zero",
        "notes": "Notes",
        "problems": "Problems",
        "fixes": "How to fix",
    },
    "id": {
        "valid": "Hex valid",
        "invalid": "Bukan hex valid",
        "bytes": "byte",
        "byte": "byte",
        "normalized": "Bentuk bersih",
        "text": "Sebagai teks UTF-8",
        "printable": "karakter tercetak",
        "file_type": "Awalannya seperti",
        "color": "Sebagai warna",
        "mac": "Sebagai alamat MAC",
        "int_be": "Sebagai bilangan big-endian",
        "int_le": "Sebagai bilangan little-endian",
        "unique": "nilai byte berbeda",
        "all_zero": "semua byte nol",
        "notes": "Catatan",
        "problems": "Masalah",
        "fixes": "Cara memperbaiki",
    },
}


def render(report: HexReport, lang: str = "en") -> str:
    """Render a report as plain-language text (English or Indonesian)."""
    w = _WORDS.get(lang, _WORDS["en"])
    lines: list[str] = []
    if report.valid:
        unit = w["byte"] if report.byte_count == 1 else w["bytes"]
        lines.append(f"{w['valid']}: {report.byte_count} {unit}")
        lines.append(f"{w['normalized']}: {report.normalized}")
        info = describe(report.data)
        if "utf8_text" in info:
            lines.append(f"{w['text']}: {info['utf8_text']!r}")
        lines.append(f"{info['printable_percent']}% {w['printable']}")
        if "file_type" in info:
            lines.append(f"{w['file_type']}: {info['file_type']}")
        if "as_color" in info:
            c = info["as_color"]
            lines.append(
                f"{w['color']}: {c['css']}  rgb{tuple(c['rgb'])}  "
                f"hsl({c['hsl'][0]}, {c['hsl'][1]}%, {c['hsl'][2]}%)"
            )
        if "as_mac_address" in info:
            lines.append(f"{w['mac']}: {info['as_mac_address']}")
        if "as_integer_big_endian" in info:
            lines.append(f"{w['int_be']}: {info['as_integer_big_endian']}")
            if info["as_integer_little_endian"] != info["as_integer_big_endian"]:
                lines.append(f"{w['int_le']}: {info['as_integer_little_endian']}")
        spread = f"{info['unique_bytes']} {w['unique']}"
        if info["all_zero"]:
            spread += f" ({w['all_zero']})"
        lines.append(spread)
    else:
        lines.append(w["invalid"])
    for key, items in (
        ("notes", report.notes),
        ("problems", report.problems),
        ("fixes", report.fixes),
    ):
        for item in items:
            lines.append(f"{w[key]}: {item}")
    return "\n".join(lines)


# Kept for callers that prefer a regex check before parsing.
HEX_RE = re.compile(r"^[0-9a-fA-F]+$")
