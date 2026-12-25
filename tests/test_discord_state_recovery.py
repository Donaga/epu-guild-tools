"""Regression coverage for startup recovery of the Discord companion."""
import json
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "epu-discord"))
import epu_core as core

with tempfile.TemporaryDirectory() as directory:
    state = Path(directory) / "state.json"
    backup = state.with_suffix(".json.bak")
    assert not core.State(str(state)).data["primed"]
    print("PASS a fresh install starts with default state")

    original = {"links_version": 2, "links": {"7": ["Test Member"]}, "inbox": [{"id": "test"}]}
    backup.write_text(json.dumps(original), encoding="utf-8")
    saved_backup = backup.read_bytes()
    for payload in (b"", b"{", b"[]", b"\xff"):
        state.write_bytes(payload)
        recovered = core.State(str(state))
        assert recovered.data["links"] == original["links"]
        assert recovered.data["inbox"] == original["inbox"]
        assert state.read_bytes() == payload
    print("PASS corrupt, empty and non-object primary state loads the readable backup")

    state.unlink()
    recovered = core.State(str(state))
    assert recovered.data["links"] == original["links"]
    state.write_text("invalid", encoding="utf-8")
    with patch.object(core, "safe_replace", side_effect=OSError("simulated write failure")):
        try:
            recovered.save()
        except OSError:
            pass
        else:
            raise AssertionError("Failed save should propagate")
    assert backup.read_bytes() == saved_backup
    assert state.read_text(encoding="utf-8") == "invalid"
    recovered.save()
    assert backup.read_bytes() == saved_backup
    assert core.State(str(state)).data["links"] == original["links"]
    print("PASS recovery preserves the last good backup even if a save fails")

    state.write_text("", encoding="utf-8")
    backup.write_text("null", encoding="utf-8")
    try:
        core.State(str(state))
    except ValueError as error:
        assert "unusable" in str(error)
    else:
        raise AssertionError("Unreadable state and backup should not silently reset")
    assert not state.read_bytes()
    assert backup.read_bytes() == b"null"
    print("PASS two invalid copies stop startup and preserve the files")
