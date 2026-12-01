"""The extension runner must check the seal and must never overwrite results. Uses throwaway package copies."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "scripts"))

import run_extension  # noqa: E402
from common import integrity  # noqa: E402


def make_pkg(tmp_path, sealed=True):
    (tmp_path / "PROTOCOL.md").write_text("# Protocol\n")
    (tmp_path / "results").mkdir()
    if sealed:
        integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_refuses_without_seal(tmp_path):
    pkg = make_pkg(tmp_path, sealed=False)
    rc, msg = run_extension.preflight(str(pkg))
    assert rc == 2 and "no seal" in msg


def test_refuses_when_a_sealed_file_changed(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("# Protocol, edited after the seal\n")
    rc, msg = run_extension.preflight(str(pkg))
    assert rc == 2 and "changed: PROTOCOL.md" in msg


def test_refuses_to_overwrite_results(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "results" / "extension").mkdir()
    rc, msg = run_extension.preflight(str(pkg))
    assert rc == 3 and "never overwritten" in msg


def test_refuses_when_run_record_exists(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "results" / "extension-run.json").write_text(json.dumps({"ran": True}))
    assert run_extension.preflight(str(pkg))[0] == 3


def test_passes_on_intact_seal_and_fresh_tree(tmp_path):
    pkg = make_pkg(tmp_path)
    assert run_extension.preflight(str(pkg)) == (0, "ok")


def test_seal_cannot_be_replaced(tmp_path):
    pkg = make_pkg(tmp_path)
    try:
        integrity.seal(str(pkg), ["PROTOCOL.md"])
    except FileExistsError:
        return
    raise AssertionError("a second seal replaced the first")
