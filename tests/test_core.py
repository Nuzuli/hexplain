from hexplain import describe, detect_file_type, encode_text, explain, render


def test_plain_text_hex():
    report = explain("48656c6c6f")
    assert report.valid
    assert report.data == b"Hello"
    assert report.byte_count == 5


def test_uppercase_and_mixed_case():
    assert explain("DEADBEEF").valid
    report = explain("DeAdBeEf")
    assert report.valid
    assert any("case-insensitive" in note for note in report.notes)


def test_0x_prefix():
    report = explain("0xff")
    assert report.valid and report.data == b"\xff"
    assert any("0x" in note for note in report.notes)


def test_color_code():
    report = explain("#ff8800")
    assert report.valid
    info = describe(report.data)
    assert info["as_color"]["css"] == "#ff8800"
    assert info["as_color"]["rgb"] == [255, 136, 0]


def test_separators_spaces_colons_dashes():
    assert explain("48 65 6c").data == b"Hel"
    assert explain("48:65:6c").data == b"Hel"
    assert explain("48-65-6c").data == b"Hel"


def test_backslash_x_escapes():
    assert explain(r"\x48\x69").data == b"Hi"


def test_odd_length_diagnosed():
    report = explain("abc")
    assert not report.valid
    assert any("odd" in p for p in report.problems)
    assert any("0abc" in f for f in report.fixes)


def test_non_hex_character_diagnosed_with_position():
    report = explain("48zz")
    assert not report.valid
    assert any("'z'" in p and "position 3" in p for p in report.problems)


def test_empty_input():
    report = explain("   ")
    assert not report.valid
    assert report.problems


def test_png_magic_bytes():
    assert detect_file_type(b"\x89PNG\r\n\x1a\nrest") == "PNG image"


def test_pdf_magic_bytes():
    assert detect_file_type(b"%PDF-1.7") == "PDF document"


def test_zip_magic_bytes():
    assert "ZIP" in detect_file_type(b"PK\x03\x04rest")


def test_mp4_ftyp():
    assert "MP4" in detect_file_type(b"\x00\x00\x00\x18ftypmp42")


def test_wav_vs_webp_riff():
    assert detect_file_type(b"RIFF\x24\x00\x00\x00WAVEfmt ") == "WAV audio"
    assert detect_file_type(b"RIFF\x24\x00\x00\x00WEBPVP8 ") == "WebP image"


def test_unknown_magic_is_none():
    assert detect_file_type(b"hello world") is None


def test_utf8_text_detected():
    info = describe(b"Halo Bogor")
    assert info["utf8_text"] == "Halo Bogor"
    assert info["printable_percent"] == 100


def test_binary_is_not_text():
    info = describe(b"\x00\x01\x02\xff")
    assert "utf8_text" not in info
    assert info["printable_percent"] == 0


def test_mac_address_for_six_bytes():
    info = describe(bytes.fromhex("aabbccddeeff"))
    assert info["as_mac_address"] == "aa:bb:cc:dd:ee:ff"


def test_integer_interpretations():
    info = describe(b"\x01\x00")
    assert info["as_integer_big_endian"] == 256
    assert info["as_integer_little_endian"] == 1


def test_all_zero():
    info = describe(b"\x00\x00\x00")
    assert info["all_zero"] is True
    assert info["unique_bytes"] == 1


def test_encode_text_round_trip():
    encoded = encode_text("Bogor")
    assert explain(encoded).data == b"Bogor"


def test_encode_text_utf8():
    assert encode_text("é") == "c3a9"


def test_render_english():
    text = render(explain("48656c6c6f"))
    assert "Valid hex: 5 bytes" in text
    assert "'Hello'" in text


def test_render_indonesian():
    text = render(explain("48656c6c6f"), lang="id")
    assert "Hex valid: 5 byte" in text
    assert "Sebagai teks UTF-8" in text


def test_render_invalid_shows_fix():
    text = render(explain("abc"))
    assert "Not valid hex" in text
    assert "How to fix" in text


def test_as_dict_shape():
    payload = explain("#ff8800").as_dict()
    assert payload["valid"] is True
    assert payload["normalized_hex"] == "ff8800"
    assert payload["byte_count"] == 3
    assert payload["as_color"]["css"] == "#ff8800"


def test_as_dict_invalid():
    payload = explain("xyz").as_dict()
    assert payload["valid"] is False
    assert payload["normalized_hex"] is None
    assert payload["problems"]
