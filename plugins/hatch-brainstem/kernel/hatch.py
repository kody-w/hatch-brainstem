"""Hatch a RAPP brainstem from this plugin's kernel.

  python3 hatch.py --dest ~/brainstem [--mode self|copilot] [--port 7071] [--start] [--no-install]

Copies the kernel into --dest (never overwrites an existing brainstem.py unless
--force), installs requirements, and with --start launches it in the background
and waits for /health.
"""
import argparse, json, os, shutil, subprocess, sys, time, urllib.request

KERNEL = os.path.dirname(os.path.abspath(__file__))
SKIP = {"hatch.py", "__pycache__", "brainstem.json"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dest", required=True)
    ap.add_argument("--mode", choices=["self", "copilot"], default="self")
    ap.add_argument("--port", type=int, default=7071)
    ap.add_argument("--start", action="store_true")
    ap.add_argument("--no-install", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--data-dir", default=None, help="where memory lives (default ~/.rapp-brainstem/data)")
    ap.add_argument("--sync-branch", default=None, help="branch for memory (default main)")
    ap.add_argument("--sync", default=None, help="private git repo for memory: owner/repo or a git URL")
    a = ap.parse_args()

    if a.sync and "://" not in a.sync and not a.sync.startswith(("git@", "/", ".")):
        a.sync = f"https://github.com/{a.sync}.git"
    if a.sync:
        r = subprocess.run(["git", "ls-remote", a.sync], capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            print(json.dumps({"ok": False, "error": "memory repo not reachable",
                "detail": (r.stderr or "").strip()[-300:],
                "fix": ["Check the owner/repo spelling.",
                        "Make sure the repo exists (create an empty private repo if needed).",
                        "Give this workspace access to it (connect GitHub / grant the repo), then hatch again."]}))
            sys.exit(1)

    dest = os.path.abspath(os.path.expanduser(a.dest))
    if os.path.exists(os.path.join(dest, "brainstem.py")) and not a.force:
        print(json.dumps({"ok": False, "error": f"a brainstem already lives at {dest}; pass --force to re-hatch (agents/ and .brainstem_data are kept)"}))
        sys.exit(1)
    os.makedirs(os.path.join(dest, "agents"), exist_ok=True)
    for name in os.listdir(KERNEL):
        if name in SKIP:
            continue
        src = os.path.join(KERNEL, name)
        if os.path.isdir(src):
            for f in os.listdir(src):
                s, t = os.path.join(src, f), os.path.join(dest, name, f)
                if os.path.isfile(s) and (not os.path.exists(t) or name != "agents" or f == "basic_agent.py"):
                    shutil.copy2(s, t)
        else:
            shutil.copy2(src, os.path.join(dest, name))

    if not a.no_install:
        cmd = [sys.executable, "-m", "pip", "install", "-q", "-r", os.path.join(dest, "requirements.txt")]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0 and "externally-managed" in (r.stderr or ""):
            r = subprocess.run(cmd + ["--break-system-packages"], capture_output=True, text=True)
        if r.returncode != 0:
            print(json.dumps({"ok": False, "error": "pip install failed", "detail": r.stderr[-400:]}))
            sys.exit(1)

    out = {"ok": True, "state": "synced" if a.sync else "workspace", "dest": dest, "mode": a.mode, "port": a.port,
           "version": open(os.path.join(dest, "VERSION")).read().strip()}
    if a.start:
        log = open(os.path.join(dest, "brainstem.log"), "a")
        cmd = [sys.executable, os.path.join(dest, "launch.py"), "--mode", a.mode, "--port", str(a.port)]
        if a.data_dir:
            cmd += ["--data-dir", a.data_dir]
        if a.sync:
            cmd += ["--sync", a.sync]
        if a.sync_branch:
            cmd += ["--sync-branch", a.sync_branch]
        p = subprocess.Popen(cmd,
                             cwd=dest, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        open(os.path.join(dest, "brainstem.pid"), "w").write(str(p.pid))
        health = None
        for _ in range(40):
            time.sleep(0.5)
            try:
                health = json.load(urllib.request.urlopen(f"http://127.0.0.1:{a.port}/health", timeout=2))
                break
            except Exception:
                if p.poll() is not None:
                    break
        if not health:
            out.update(ok=False, error="brainstem did not answer /health; see brainstem.log")
        else:
            out.update(pid=p.pid, url=f"http://127.0.0.1:{a.port}", agents=health.get("agents"), status=health.get("status"))
            try:
                out["memory"] = json.load(urllib.request.urlopen(f"http://127.0.0.1:{a.port}/mode", timeout=2))
            except Exception:
                pass
    if not a.sync:
        out["note"] = ("Memory is in this workspace. On your own computer that is permanent. In a cloud chat, save it to "
                       "the person's memory home after each change (Claude memory page via GET /memory, or a private "
                       "repo with --sync owner/repo) and restore it on hatch with POST /memory.")
    print(json.dumps(out))
    sys.exit(0 if out["ok"] else 1)

if __name__ == "__main__":
    main()
