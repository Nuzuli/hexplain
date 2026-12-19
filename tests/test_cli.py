import json

from hexplain.cli import main


def test_cli_explain(capsys):
    assert main(["48656c6c6f"]) == 0
    assert "Hello" in capsys.readouterr().out


def test_cli_invalid_returns_1(capsys):
    assert main(["abc"]) == 1
    assert "Not valid hex" in capsys.readouterr().out


def test_cli_json(capsys):
    assert main(["--json", "#ff8800"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["as_color"]["rgb"] == [255, 136, 0]


def test_cli_text_encode(capsys):
    assert main(["--text", "Halo"]) == 0
    assert capsys.readouterr().out.strip() == "48616c6f"


def test_cli_lang_id(capsys):
    assert main(["--lang", "id", "48656c6c6f"]) == 0
    assert "Hex valid" in capsys.readouterr().out


def test_cli_check_quiet(capsys):
    assert main(["--check", "ff"]) == 0
    assert main(["--check", "zz"]) == 1
    assert capsys.readouterr().out == ""


def test_cli_file_magic(tmp_path, capsys):
    sample = tmp_path / "gambar.bin"
    sample.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 32)
    assert main(["--file", str(sample)]) == 0
    assert "PNG image" in capsys.readouterr().out


def test_cli_missing_file(tmp_path, capsys):
    assert main(["--file", str(tmp_path / "tidak-ada.bin")]) == 2
    assert "cannot read" in capsys.readouterr().err


def test_cli_no_args_shows_help(capsys):
    assert main([]) == 2
    assert "hexplain" in capsys.readouterr().out
