"""Regression tests for tui.network._write_conf."""
import ast
import os
import stat
from pathlib import Path

import pytest

SRC = (Path(__file__).resolve().parents[1] / "device/lib/tui/network.py").read_text()


def _load():
    fn = next(n for n in ast.parse(SRC).body if getattr(n, "name", "") == "_write_conf")
    ns = {"os": os}
    exec(ast.get_source_segment(SRC, fn), ns)
    return ns["_write_conf"]


def test_new_and_existing_files_are_owner_only(tmp_path):
    existing = tmp_path / "old.conf"
    existing.write_text("SSID=a-much-longer-old-value\n")
    existing.chmod(0o644)
    for path in (tmp_path / "new.conf", existing):
        _load()(str(path), {"SSID": "new"})
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
        assert path.read_text() == "SSID=new\n"


def test_contents_survive_when_permissions_cannot_be_set(tmp_path, monkeypatch):
    path = tmp_path / "hotspot.conf"
    path.write_text("SSID=keepme\n")

    def deny(*_):
        raise PermissionError("not the owner")

    monkeypatch.setattr(os, "fchmod", deny)
    with pytest.raises(PermissionError):
        _load()(str(path), {"SSID": "new"})
    assert path.read_text() == "SSID=keepme\n"
