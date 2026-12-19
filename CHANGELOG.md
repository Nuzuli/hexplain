# Changelog

## 0.1.0

First release: explain hex strings in plain language (valid/invalid with
the reason, decoded UTF-8 text, printable percentage, magic-byte file
type for PNG/JPEG/GIF/PDF/ZIP/gzip/MP3/Ogg/WAV/WebP/MP4/ELF/EXE/SQLite/
RAR/7z/Java class/Mach-O/BMP, CSS color with RGB/HSL, MAC address,
big/little-endian integers, byte spread), diagnose common mistakes
(odd digit count, non-hex characters with position, empty input) with
fixes, tolerate `0x`/`#`/separators/`\x` escapes, encode text to hex
with `--text`, inspect a file's first bytes with `--file`, English and
Indonesian reports, `--json` and `--check` for CI. Zero dependencies.
