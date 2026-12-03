import argparse

import pytest

from mabox_persistence_usb import cli, constants, isoinspect


def test_foreign_iso_is_refused_before_hashing(tmp_path, monkeypatch, capsys):
    iso = tmp_path / "other.iso"
    iso.write_bytes(b"x")
    monkeypatch.setattr(isoinspect, "read_iso9660_volume_id", lambda _p: "NOT_MABOX")

    def fail(*_a, **_k):
        raise AssertionError("inspect_iso must not run for a foreign ISO")

    monkeypatch.setattr(isoinspect, "inspect_iso", fail)

    rc = cli._cmd_write(argparse.Namespace(iso=iso, force=False))

    assert rc == 1
    assert "does not look like a mabox-snapshot ISO" in capsys.readouterr().err


def test_matching_or_forced_iso_reaches_inspection(tmp_path, monkeypatch):
    iso = tmp_path / "a.iso"
    iso.write_bytes(b"x")

    class Reached(Exception):
        pass

    def reached(*_a, **_k):
        raise Reached

    monkeypatch.setattr(isoinspect, "inspect_iso", reached)

    for volume_id, force in ((constants.ISO_VOLID, False), ("NOT_MABOX", True)):
        monkeypatch.setattr(isoinspect, "read_iso9660_volume_id", lambda _p, v=volume_id: v)
        with pytest.raises(Reached):
            cli._cmd_write(argparse.Namespace(iso=iso, force=force))
