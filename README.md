# hexplain

Explain a hexadecimal string in plain language: is it valid and why not,
what text it decodes to, what file type its first bytes look like
(magic bytes), what color or MAC address or number it could be, and how
to fix the common mistakes. English and Indonesian reports, zero
dependencies.

## Install

```bash
pip install hexplain
```

## Usage

```bash
hexplain 48656c6c6f
# Valid hex: 5 bytes
# Normalized: 48656c6c6f
# As UTF-8 text: 'Hello'
# 100% printable characters
# ...

hexplain "#ff8800"          # CSS color: rgb(255, 136, 0), hsl(...)
hexplain 89504e470d0a1a0a   # starts like a PNG image
hexplain abc                # odd digit count: diagnosed, with the fix
hexplain 48zz               # 'z' at position 3 is not a hex digit

hexplain --text "Halo Bogor"   # encode text to hex instead
hexplain --file gambar.bin     # magic-byte check on a real file
hexplain --lang id 48656c6c6f  # laporan Bahasa Indonesia
hexplain --json 48656c6c6f     # machine-readable report
hexplain --check ff            # quiet, exit 0/1, for scripts and CI
```

Decorations people actually paste are understood and explained, not
rejected: `0x` prefixes, `#` color codes, spaces/colons/dashes between
bytes, and `\x` escapes.

Recognized file signatures include PNG, JPEG, GIF, PDF, ZIP (also
.docx/.xlsx/.apk), gzip, MP3, Ogg, WAV, WebP, MP4/MOV, ELF, Windows
executables, SQLite, RAR, 7-Zip, Java class files, Mach-O and BMP.

## Library use

```python
from hexplain import explain, render, encode_text

report = explain("48656c6c6f")
report.valid        # True
report.data         # b"Hello"
print(render(report, lang="id"))
encode_text("Bogor")  # "426f676f72"
```

## Bahasa Indonesia

`hexplain` menjelaskan string heksadesimal dengan bahasa sederhana:
valid atau tidak dan kenapa, teks UTF-8 hasil decode-nya, jenis file
dari byte pertamanya (magic bytes), warna CSS / alamat MAC / nilai
bilangannya, plus cara memperbaiki kesalahan umum (jumlah digit ganjil,
karakter bukan hex, dan sebagainya). Laporan bisa Bahasa Inggris atau
Bahasa Indonesia (`--lang id`), tanpa dependensi sama sekali.

## License

MIT
