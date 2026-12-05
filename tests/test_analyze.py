import json
import math
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import analyze  # noqa: E402


def test_decide_rules():
    big, small = math.log(1.5), math.log(1.05)
    assert analyze.decide([big] * 5) == "FQL closer to data"
    assert analyze.decide([-big] * 5) == "ReBRAC closer to data"
    assert analyze.decide([small, -small, 0, small, 0]) == "tie"
    assert analyze.decide([big, -big, big, big, big]) == "inconclusive"
    assert analyze.decide([big, big, big, big, float("nan")]) == "inconclusive"


def _write(root, agent, seed, mse):
    d = analyze.run_dir(agent, seed, str(root))
    os.makedirs(d)
    with open(os.path.join(d, "result.json"), "w") as f:
        json.dump({"val_action_mse": mse, "success": 0.0}, f)


def test_main_writes_once(tmp_path):
    for s in analyze.SEEDS:
        _write(tmp_path, "fql", s, 0.1)
        _write(tmp_path, "rebrac", s, 0.2)
    analyze.main(str(tmp_path))
    out = json.loads((tmp_path / "results" / "primary.json").read_text())
    assert out["decision"] == "FQL closer to data"
    with pytest.raises(FileExistsError):
        analyze.main(str(tmp_path))
