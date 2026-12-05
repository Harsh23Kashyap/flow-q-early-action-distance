import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import run_offline  # noqa: E402

sys.path.insert(0, run_offline.ROOT + "/toolkit")
from prt import integrity  # noqa: E402


def test_dev_phase_needs_no_seal(tmp_path):
    run_offline.require_seal("dev", pkg=str(tmp_path))


def test_eval_phase_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="freeze.json missing"):
        run_offline.require_seal("eval", pkg=str(tmp_path))


def test_eval_phase_refuses_broken_seal(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("a")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    run_offline.require_seal("eval", pkg=str(tmp_path))
    (tmp_path / "PROTOCOL.md").write_text("b")
    with pytest.raises(SystemExit, match="seal broken"):
        run_offline.require_seal("eval", pkg=str(tmp_path))


def test_existing_run_directory_is_refused(tmp_path):
    out = tmp_path / "run"
    out.mkdir()
    with pytest.raises(FileExistsError):
        run_offline.main(["--agent", "fql", "--seed", "1", "--steps", "1", "--phase", "dev", "--out", str(out)])


def test_open_new_refuses_overwrite(tmp_path):
    p = tmp_path / "result.json"
    with integrity.open_new(str(p)) as f:
        json.dump({}, f)
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))


def test_alphas_match_table6():
    assert run_offline.AGENT_OVERRIDES["fql"] == {"alpha": 1000.0}
    assert run_offline.AGENT_OVERRIDES["rebrac"] == {"alpha_actor": 0.3, "alpha_critic": 0.01}
