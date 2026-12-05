"""Offline training and evaluation of FQL or ReBRAC on one OGBench single-task environment, on a CPU.

Imports the agents from the authors' repository (MIT, commit e8cd16e) without copying them.
The environment wrapper follows envs/env_utils.py of that repository, with the dataset read from the shared cache
instead of ~/.ogbench/data. wandb is not used.
"""
import argparse
import json
import os
import random
import sys
import time

ROOT = "../.."
PKG = os.path.join(ROOT, "projects", "study-103")
REPO = os.path.join(ROOT, "cache", "fql", "repo")
DATA_DIR = os.path.join(ROOT, "cache", "fql", "ogbench-data")
REPO_COMMIT = "e8cd16eb490332924dfa2492097219f181765933"

sys.path.insert(0, os.path.join(ROOT, "toolkit"))
sys.path.insert(0, REPO)

# Table 6 of the paper, puzzle-3x3 row: FQL alpha 1000; ReBRAC (alpha_actor, alpha_critic) = (0.3, 0.01).
AGENT_OVERRIDES = {
    "fql": {"alpha": 1000.0},
    "rebrac": {"alpha_actor": 0.3, "alpha_critic": 0.01},
}


def parse(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--agent", choices=sorted(AGENT_OVERRIDES), required=True)
    p.add_argument("--env", default="puzzle-3x3-play-singletask-task4-v0")
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--steps", type=int, required=True)
    p.add_argument("--eval-episodes", type=int, default=50)
    p.add_argument("--eval-every", type=int, default=0, help="0 evaluates only at the end")
    p.add_argument("--phase", choices=["dev", "eval"], required=True)
    p.add_argument("--out", required=True, help="new run directory; must not exist")
    return p.parse_args(argv)


def require_seal(phase, pkg=PKG):
    """The eval phase runs only against an intact protocol seal."""
    if phase != "eval":
        return
    from prt import integrity
    seal = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal):
        raise SystemExit("refusing eval phase: results/freeze.json missing")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit(f"refusing eval phase: seal broken: {changed}")


def make_env_and_datasets(env_name, action_clip_eps=1e-5):
    import numpy as np
    import ogbench
    from envs.env_utils import EpisodeMonitor
    from utils.datasets import Dataset

    env, train, val = ogbench.make_env_and_datasets(env_name, dataset_dir=DATA_DIR)
    eval_env = ogbench.make_env_and_datasets(env_name, env_only=True)
    eval_env = EpisodeMonitor(eval_env, filter_regexes=[".*privileged.*", ".*proprio.*"])
    train, val = Dataset.create(**train), Dataset.create(**val)
    eval_env.reset()
    lo, hi = -1 + action_clip_eps, 1 - action_clip_eps
    train = train.copy(add_or_replace=dict(actions=np.clip(train["actions"], lo, hi)))
    val = val.copy(add_or_replace=dict(actions=np.clip(val["actions"], lo, hi)))
    return eval_env, train, val


def val_action_mse(agent, val, seed, n=10000, chunk=1000):
    """Mean squared distance between the agent's evaluation action and the dataset action, first n validation rows."""
    import jax
    import numpy as np

    n = min(n, val.size)
    key = jax.random.PRNGKey(seed)
    total = 0.0
    for start in range(0, n, chunk):
        obs = val["observations"][start:start + chunk]
        act = val["actions"][start:start + chunk]
        key, sub = jax.random.split(key)
        pred = np.asarray(agent.sample_actions(observations=obs, seed=sub, temperature=0.0))
        total += float(((pred - act) ** 2).sum(axis=-1).sum())
    return total / n


def fql_distill_mse(agent, val, seed, n=10000, chunk=1000):
    """FQL only: mean squared distance between the one-step action and the BC flow action for the same noise (Eq. 9)."""
    import jax
    import numpy as np

    n = min(n, val.size)
    key = jax.random.PRNGKey(seed + 7919)
    total = 0.0
    for start in range(0, n, chunk):
        obs = val["observations"][start:start + chunk]
        key, sub = jax.random.split(key)
        z = jax.random.normal(sub, (obs.shape[0], agent.config["action_dim"]))
        onestep = np.clip(np.asarray(agent.network.select("actor_onestep_flow")(obs, z)), -1, 1)
        flow = np.asarray(agent.compute_flow_actions(obs, z))
        total += float(((onestep - flow) ** 2).sum(axis=-1).sum())
    return total / n


def main(argv=None):
    args = parse(argv)
    require_seal(args.phase)
    from prt import integrity

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    os.mkdir(args.out)  # raises if the run directory exists: results are never overwritten

    import jax
    import numpy as np
    from agents import agents
    from utils.datasets import ReplayBuffer
    from utils.evaluation import evaluate
    import importlib

    config = importlib.import_module(f"agents.{args.agent}").get_config()
    config.update(AGENT_OVERRIDES[args.agent])

    eval_env, train, val = make_env_and_datasets(args.env)
    random.seed(args.seed)
    np.random.seed(args.seed)
    train = ReplayBuffer.create_from_initial_dataset(dict(train), size=train.size + 1)
    if args.agent == "rebrac":
        train.return_next_actions = True
    example = train.sample(1)
    agent = agents[args.agent].create(args.seed, example["observations"], example["actions"], config)

    meta = {"agent": args.agent, "env": args.env, "seed": args.seed, "steps": args.steps,
            "eval_episodes": args.eval_episodes, "phase": args.phase, "repo_commit": REPO_COMMIT,
            "config": config.to_dict(), "jax": jax.__version__, "devices": [str(d) for d in jax.devices()]}
    with integrity.open_new(os.path.join(args.out, "meta.json")) as f:
        json.dump(meta, f, indent=1, default=str)

    progress = os.path.join(args.out, "progress.jsonl")
    t0 = time.time()
    checkpoints = sorted({args.steps} | (set(range(args.eval_every, args.steps + 1, args.eval_every)) if args.eval_every else set()))
    for i in range(1, args.steps + 1):
        batch = train.sample(config["batch_size"])
        if args.agent == "rebrac":
            agent, info = agent.update(batch, full_update=(i % config["actor_freq"] == 0))
        else:
            agent, info = agent.update(batch)
        if i % 1000 == 0:
            integrity.append_progress(progress, {"step": i, "seconds": round(time.time() - t0, 2)})
        if i in checkpoints:
            te = time.time()
            stats, _, _ = evaluate(agent=agent, env=eval_env, config=config, num_eval_episodes=args.eval_episodes)
            rec = {"step": i, "success": float(stats["success"]), "episodes": args.eval_episodes,
                   "train_seconds": round(te - t0, 2), "eval_seconds": round(time.time() - te, 2)}
            integrity.append_progress(progress, {"eval": rec})
    final = {"step": args.steps, "success": rec["success"], "episodes": args.eval_episodes,
             "val_action_mse": val_action_mse(agent, val, args.seed),
             "fql_distill_mse": fql_distill_mse(agent, val, args.seed) if args.agent == "fql" else None,
             "total_seconds": round(time.time() - t0, 2)}
    with integrity.open_new(os.path.join(args.out, "result.json")) as f:
        json.dump(final, f, indent=1)
    print(json.dumps(final))


if __name__ == "__main__":
    main()
