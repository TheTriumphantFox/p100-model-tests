"""A/B arm driver (2026-12-03, copy of phase0/run_arm.py with --root/--base-config, port 8091)
Phase 0 arm driver: one Strata start with the live config plus test env/args, the 23-turn agent workload from
tools/agent_turns_bench.py, optionally one 128k request (community benchmark.py), then a clean stop.

    ~/AI/Strata/.venv/bin/python run_arm.py NAME [--env K=V ...] [--xarg ARG ...] [--bench128k]

The config is the live strata-iq3_s.json with two changes, so the live learned profile is neither read mid-change
nor overwritten: no "expert_profile_save", and --expert-profile points at this folder's frozen snapshot.
"""
import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

OLD = Path.home() / "AI/Strata"          # the workload client (agent_turns_bench, ab_engine) is the old install's, for both arms
P0 = Path.home() / "Projects/Tests/llm-performance/2026-11-09/strata-optimize/phase0"   # crawl_turns, ram_watchdog
HERE = Path(__file__).resolve().parent / "ab"
sys.path.insert(0, str(OLD / "tools"))
from agent_turns_bench import turns, post  # noqa: E402
from ab_engine import wait_ready  # noqa: E402
sys.path.insert(0, str(P0))
import crawl_turns  # noqa: E402

PORT = 8091


def post_tools(messages, tools):
    if tools is None:
        return post(PORT, messages, 256, 1234)
    import urllib.request
    body = {"messages": messages, **({"tools": tools} if tools else {}), "max_tokens": 256, "temperature": 1.0, "top_p": 0.95, "top_k": 20,
            "seed": 1234, "reasoning_effort": "high"}
    req = urllib.request.Request(f"http://127.0.0.1:{PORT}/v1/chat/completions", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        return json.loads(r.read())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--root", required=True, help="install whose server runs: ~/AI/Strata or ~/AI/Strata-0.2.24/terminal")
    ap.add_argument("--base-config", required=True)
    ap.add_argument("--env", action="append", default=[])
    ap.add_argument("--xarg", action="append", default=[])
    ap.add_argument("--bench128k", action="store_true")
    ap.add_argument("--workload", default="agent", choices=["agent", "crawl", "both", "none", "smoke"])
    ap.add_argument("--profile", default=str(OLD / "expert-profile-mix-2026-11-09.bin"))
    ap.add_argument("--vision", default="", help="JSON merged into the config's vision section")
    ap.add_argument("--set-arg", action="append", default=[], help="FLAG=VALUE replaces (or adds) an engine flag's value")
    ap.add_argument("--image", default="", help="an image file: one image request after the turns")
    ap.add_argument("--cfg-del", action="append", default=[], help="a top-level config key to remove (e.g. gpu)")
    ap.add_argument("--drop-arg", action="append", default=[], help="an engine flag to remove; FLAG=1 also removes its value")
    a = ap.parse_args()
    STRATA = Path(a.root).expanduser()
    out = HERE / a.name
    out.mkdir(parents=True, exist_ok=True)

    cfg = json.loads(Path(a.base_config).expanduser().read_text())
    cfg.pop("expert_profile_save", None)
    args = list(cfg["args"])
    args[args.index("--expert-profile") + 1] = a.profile
    for sa in a.set_arg:
        flag, val = sa.split("=", 1)
        if flag in args:
            args[args.index(flag) + 1] = val
        else:
            args += [flag, val]
    for d in a.drop_arg:
        flag, _, with_value = d.partition("=")
        if flag in args:
            i = args.index(flag)
            del args[i:i + (2 if with_value else 1)]
    for k in a.cfg_del:
        cfg.pop(k, None)
    if a.vision:
        cfg["vision"] = dict(cfg["vision"], **json.loads(a.vision))
    cfg["args"] = args + a.xarg
    cfg["log"] = str(out / "engine.log")
    cfg["port"] = PORT
    cpath = out / "config.json"
    cpath.write_text(json.dumps(cfg, indent=1) + "\n")
    env = dict(os.environ, **dict(e.split("=", 1) for e in a.env))

    srv_log = open(out / "server.log", "w")
    proc = subprocess.Popen([str(STRATA / ".venv/bin/python"), str(STRATA / "serve/server.py"), "--engine", "strata",
                             "--config", str(cpath), "--port", str(PORT)], cwd=str(STRATA), env=env,
                            stdout=srv_log, stderr=subprocess.STDOUT)
    # the watchdog kills THIS server and its children by PID (never by command-line match)
    wd = subprocess.Popen([str(P0 / "ram_watchdog.sh"), "3", str(out / "memory-samples.csv"), str(proc.pid)],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    rows = open(out / "turns.jsonl", "w")
    try:
        t0 = time.time()
        wait_ready(PORT, proc)
        print(f"{a.name}: ready in {time.time() - t0:.0f} s", flush=True)
        work = []
        if a.workload in ("crawl", "both"):
            work += [(t, m, crawl_turns.TOOLS) for t, m in crawl_turns.crawl_turns()]
        if a.workload in ("agent", "both"):
            work += [(t, m, None) for t, m in turns()]
        if a.workload == "smoke":   # one short request: does the engine answer, and how fast
            work += [("smoke", [{"role": "user", "content": "Explain in a few sentences why mixture-of-experts models route each token to only some experts."}], [])]
        for tag, msgs, tools in work:
            t1 = time.time()
            r = post_tools(msgs, tools)
            t = r.get("timings", {})
            row = {"turn": tag, "wall_s": round(time.time() - t1, 2), "decode": t.get("predicted_per_second"),
                   "prompt_n": t.get("prompt_n"), "prompt": t.get("prompt_per_second"),
                   "n": r.get("usage", {}).get("completion_tokens"), "timings": t,
                   "finish": (r.get("choices") or [{}])[0].get("finish_reason"),
                   "content": ((r.get("choices") or [{}])[0].get("message") or {}).get("content"),
                   "reasoning": ((r.get("choices") or [{}])[0].get("message") or {}).get("reasoning_content"),
                   "tool_calls": ((r.get("choices") or [{}])[0].get("message") or {}).get("tool_calls")}
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            print(f"  {tag:16s} {row['wall_s']:7.1f} s  decode {row['decode']}  prompt_n {row['prompt_n']}", flush=True)
        if a.image:
            import base64
            url = "data:image/png;base64," + base64.b64encode(Path(a.image).read_bytes()).decode()
            msgs = [{"role": "user", "content": [{"type": "text", "text": "Read every line of text in this image."},
                                                 {"type": "image_url", "image_url": {"url": url}}]}]
            t1 = time.time()
            r = post_tools(msgs, [])
            row = {"turn": "image", "wall_s": round(time.time() - t1, 2), "timings": r.get("timings", {}),
                   "answer": r["choices"][0]["message"].get("content")}
            rows.write(json.dumps(row) + "\n")
            rows.flush()
            print(f"  image {row['wall_s']} s: {str(row['answer'])[:200]!r}", flush=True)
        if a.bench128k:
            subprocess.run([str(STRATA / ".venv/bin/python"),
                            str(STRATA / "bench/results/2026-10-06-community-2x-p100/benchmark.py"),
                            "--root", str(STRATA), "--pack", str(Path.home() / "models/strata-data/packs/iq3_s"),
                            "--url", f"http://127.0.0.1:{PORT}", "--out", str(out / "bench"),
                            "--targets", "128000", "--runs", "1"], check=False)
    finally:
        proc.send_signal(signal.SIGTERM)
        try:
            proc.wait(180)
        except subprocess.TimeoutExpired:
            proc.kill()
        wd.terminate()
        print(f"{a.name}: stopped (server exit {proc.returncode}) after {time.time() - t0:.0f} s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
