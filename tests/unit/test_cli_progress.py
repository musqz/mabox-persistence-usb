import sys

from mabox_persistence_usb import cli, isoinspect


def _run(monkeypatch, capsys, tty, steps):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: tty)
    report = cli.checksum_progress()
    for done in steps:
        report(done, 100)
    return capsys.readouterr()


def test_progress_goes_to_stderr_not_stdout(monkeypatch, capsys):
    out = _run(monkeypatch, capsys, False, [10, 100])
    assert out.out == ""
    assert "100%" in out.err


def test_non_tty_prints_once_per_decile(monkeypatch, capsys):
    out = _run(monkeypatch, capsys, False, [1, 5, 9, 12, 45, 100])
    assert out.err.splitlines() == [
        "Checking ISO checksum... 1%",
        "Checking ISO checksum... 12%",
        "Checking ISO checksum... 45%",
        "Checking ISO checksum... 100%",
    ]


def test_tty_ends_line_at_100(monkeypatch, capsys):
    out = _run(monkeypatch, capsys, True, [50, 100])
    assert out.err.endswith("\n")


def test_empty_file_does_not_divide_by_zero(monkeypatch, capsys):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: False)
    cli.checksum_progress()(0, 0)
    assert "100%" in capsys.readouterr().err


def test_verify_source_checksum_forwards_progress(tmp_path):
    iso = tmp_path / "a.iso"
    iso.write_bytes(b"abc")
    sidecar = tmp_path / "a.iso.sha256"
    sidecar.write_text("ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad  a.iso\n")
    calls = []
    assert isoinspect.verify_source_checksum(iso, sidecar, lambda d, t: calls.append((d, t)))
    assert calls == [(3, 3)]
