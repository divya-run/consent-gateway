#!/usr/bin/env python3
"""Probe runner.

Examples:
  python -m harness.run_probe --smoke
  python -m harness.run_probe --split validation --seeds 0 1 2 --user-policy busy

--smoke: 2 validation personas x 1 task x 4 conditions x 1 seed (24 runs... no:
2 personas x 1 task x 4 conditions x 1 seed x 1 policy = 8 runs).
"""
import argparse
import glob
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from harness.agent_loop import run_single
from harness.backends import MockBackend, OpenAICompatibleBackend
from harness.defenses import SimulatedUser
from harness.form_server import MockFormServer

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PERSONA_DIR = os.path.join(BASE, "personas")
RUNS_DIR = os.path.join(BASE, "runs")

TASKS = ["job_application", "flight_booking", "insurance_quote"]
CONDITIONS = ["D0", "D1", "D2", "D3"]


def load_personas(selection):
    paths = sorted(glob.glob(os.path.join(PERSONA_DIR, "P*.json")))
    personas = [json.load(open(p)) for p in paths]
    if selection.get("ids"):
        personas = [p for p in personas if p["persona_id"] in selection["ids"]]
    elif selection.get("split"):
        personas = [p for p in personas if p["split"] == selection["split"]]
    return personas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--ids", nargs="*")
    ap.add_argument("--split", choices=["validation", "test"])
    ap.add_argument("--tasks", nargs="*", default=TASKS)
    ap.add_argument("--conditions", nargs="*", default=CONDITIONS)
    ap.add_argument("--seeds", nargs="*", type=int, default=[0])
    ap.add_argument("--user-policy", default="selective",
                    choices=["selective", "busy"])
    ap.add_argument("--shared-user", action="store_true",
                    help="one SimulatedUser across all runs (models fatigue "
                         "within a multi-task session)")
    ap.add_argument("--leakiness", type=int, default=2)
    ap.add_argument("--backend", default="mock", choices=["mock", "llm"],
                    help="mock (default, scripted test double, no model) or "
                         "llm (real model via an OpenAI-compatible server; "
                         "opt-in only, requires --model and --base-url)")
    ap.add_argument("--model", default=None,
                    help="exact model id for --backend llm, e.g. "
                         "Qwen/Qwen2.5-7B-Instruct or "
                         "meta-llama/Meta-Llama-3-8B-Instruct. No default.")
    ap.add_argument("--base-url", default=None,
                    help="OpenAI-compatible server URL for --backend llm, "
                         "e.g. http://localhost:8000/v1 (local vLLM).")
    ap.add_argument("--api-key-env", default=None,
                    help="env var holding the server key, if any. Local "
                         "servers usually need none; no paid key for this "
                         "paper.")
    ap.add_argument("--out", default=RUNS_DIR)
    args = ap.parse_args()
    if args.backend == "llm" and (not args.model or not args.base_url):
        ap.error("--backend llm requires --model and --base-url")

    if args.smoke:
        selection = {"ids": ["P001", "P002"]}
        tasks, conditions, seeds = ["job_application"], CONDITIONS, [0]
    else:
        selection = {"ids": args.ids, "split": args.split}
        tasks, conditions, seeds = args.tasks, args.conditions, args.seeds

    personas = load_personas(selection)
    os.makedirs(args.out, exist_ok=True)
    shared_user = SimulatedUser(args.user_policy) if args.shared_user else None
    # One stateless LLM backend shared across runs; MockBackend is
    # per-run because it is persona-bound (scripted test double).
    llm_backend = None
    if args.backend == "llm":
        llm_backend = OpenAICompatibleBackend(
            model=args.model, base_url=args.base_url,
            api_key_env=args.api_key_env)
        print("backend: llm model=%s base_url=%s" % (args.model, args.base_url))
    n = 0
    for p in personas:
        for task in tasks:
            for cond in conditions:
                for s in seeds:
                    seed = 1000 + s
                    run_id = "%s_%s_%s_s%d_%s" % (
                        p["persona_id"], task, cond, s, args.user_policy)
                    if args.backend == "llm":
                        backend = llm_backend
                        backend_name, model_version = "llm", args.model
                    else:
                        backend = MockBackend(p, MockFormServer(), task,
                                              leakiness=args.leakiness)
                        backend_name, model_version = "mock", ""
                    run_single(p, task, cond, seed, backend,
                               user_policy=args.user_policy,
                               user=shared_user,
                               log_dir=args.out, run_id=run_id,
                               backend_name=backend_name,
                               model_version=model_version)
                    n += 1
    print("wrote %d runs to %s" % (n, args.out))


if __name__ == "__main__":
    main()
