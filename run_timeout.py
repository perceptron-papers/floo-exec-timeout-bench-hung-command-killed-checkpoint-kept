#!/usr/bin/env python3
"""Floo sandbox exec timeouts: kill a hung command, keep the checkpoint.

Creates one small sandbox (keep-warm 0) in floo-org, writes a checkpoint
file, runs a 30-second sleep under a 3-second exec timeout three times,
verifies the checkpoint survives each kill, checks nonzero exit codes
propagate, then terminates the sandbox. No model calls.
"""
import json, os, subprocess, time

FLOO = os.path.expanduser("~/.local/bin/floo")
APP = os.environ.get("FLOO_APP", "burst-bench")
RATE_PER_S = (0.045 + 0.5 * 0.015) / 3600  # small: 1 vCPU, 512 MiB, listed


def run(args):
    t0 = time.perf_counter()
    p = subprocess.run([FLOO, "--json"] + args, capture_output=True, text=True, timeout=180)
    dt = round(time.perf_counter() - t0, 3)
    try:
        data = json.loads(p.stdout)
    except json.JSONDecodeError:
        data = {"raw_stdout": p.stdout[-500:]}
    return dt, p.returncode, data


def exec_cmd(sb, cmd, timeout=None):
    args = ["sandboxes", "exec"]
    if timeout:
        args += ["--timeout", str(timeout)]
    args += [sb, "--"] + cmd
    dt, rc, data = run(args)
    d = data.get("data") or {}
    return {"wall_s": dt, "cli_rc": rc, "stdout": (d.get("stdout") or "")[-300:],
            "stderr": (d.get("stderr") or "")[-300:], "exit_code": d.get("exit_code"),
            "success": data.get("success"), "error": data.get("error")}


def main():
    _, _, org = run(["orgs", "list"])
    current = [o for o in org["data"]["orgs"] if o["current"]][0]
    assert current["slug"] == "floo-org", f"active org is {current['slug']}, refusing"

    out = {"org": "floo-org", "app": APP, "size": "small (1 vCPU, 512 MiB)",
           "keep_warm_s": 0, "rate_per_s_usd": RATE_PER_S}
    dt, rc, data = run(["sandboxes", "create", "--app", APP, "--size", "small",
                        "--timeout", "600", "--keep-warm", "0",
                        "--tag", "task=exec-timeout-guide"])
    sb = data["data"]["id"]
    out["create_wall_s"] = dt
    try:
        out["checkpoint_write"] = exec_cmd(sb, ["python3", "-c",
            "open('/tmp/checkpoint.txt','w').write('step-3-done\\n'); print('checkpoint written')"])
        out["timeout_trials"] = []
        for i in range(3):
            trial = exec_cmd(sb, ["python3", "-c",
                "import time; print('starting sleep', flush=True); time.sleep(30); print('never')"],
                timeout=3)
            trial["checkpoint_after"] = exec_cmd(sb, ["cat", "/tmp/checkpoint.txt"])
            out["timeout_trials"].append(trial)
            print(json.dumps(trial), flush=True)
        out["exit_code_probe"] = exec_cmd(sb, ["python3", "-c",
            "import sys; print('to stdout'); print('to stderr', file=sys.stderr); sys.exit(7)"])
        out["recovery"] = exec_cmd(sb, ["python3", "-c", "print(sum(range(1000)))"])
    finally:
        dt, rc, _ = run(["sandboxes", "terminate", "--yes-i-know-this-destroys-data", sb])
        out["terminate_wall_s"], out["terminate_rc"] = dt, rc
    walls = [t["wall_s"] for t in out["timeout_trials"]]
    out["timeout_walls_s"] = walls
    out["billed_exec_wall_s"] = round(
        out["checkpoint_write"]["wall_s"] + sum(walls)
        + sum(t["checkpoint_after"]["wall_s"] for t in out["timeout_trials"])
        + out["exit_code_probe"]["wall_s"] + out["recovery"]["wall_s"], 3)
    out["modeled_cost_usd"] = round(out["billed_exec_wall_s"] * RATE_PER_S, 6)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    json.dump(out, open(path, "w"), indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
