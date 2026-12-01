"""Launch a hatched brainstem. brainstem.py is the unmodified RAPP kernel.

Modes:
  self    - the AI that hatched this brainstem is the model; use POST /act.
  copilot - normal brainstem: /chat calls GitHub Copilot.

Memory: kept in --data-dir (default ~/.rapp-brainstem/data), outside the hatched
folder, so re-hatching or updating the plugin never touches it. With --sync <git
remote>, the data dir is a git checkout: pulled on start, committed and pushed after
every request that changed it. One person, one data dir, one repo.
Settings are saved to brainstem.json next to this file and reused on restart.
"""
import argparse, json, os, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__))
CONF = os.path.join(HERE, "brainstem.json")
sys.path.insert(0, HERE)
os.chdir(HERE)

saved = json.load(open(CONF)) if os.path.exists(CONF) else {}
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["self", "copilot"], default=saved.get("mode", os.getenv("BRAINSTEM_MODE", "self")))
ap.add_argument("--port", type=int, default=int(saved.get("port", os.getenv("PORT", "7071"))))
ap.add_argument("--host", default="127.0.0.1")
ap.add_argument("--data-dir", default=saved.get("data_dir") or os.getenv("BRAINSTEM_DATA") or "~/.rapp-brainstem/data")
ap.add_argument("--sync", default=saved.get("sync") or os.getenv("BRAINSTEM_SYNC"),
                help="git remote for memory, e.g. https://github.com/you/brainstem-memory.git or you/brainstem-memory")
ap.add_argument("--sync-branch", default=saved.get("sync_branch") or os.getenv("BRAINSTEM_SYNC_BRANCH") or "main",
                help="branch that holds the memory (use a dedicated one if the repo has other content)")
args = ap.parse_args()
B = args.sync_branch
args.data_dir = os.path.abspath(os.path.expanduser(args.data_dir))
if args.sync and "://" not in args.sync and not args.sync.startswith(("git@", "/", ".")):
    args.sync = f"https://github.com/{args.sync}.git"
json.dump({"mode": args.mode, "port": args.port, "data_dir": args.data_dir, "sync": args.sync, "sync_branch": args.sync_branch}, open(CONF, "w"), indent=2)

# ── memory sync ──────────────────────────────────────────────────────────────
sync_state = {"enabled": bool(args.sync), "remote": args.sync, "branch": args.sync_branch, "last": None, "error": None}
_lock = threading.Lock()

def _git(*a, check=True):
    r = subprocess.run(["git", "-C", args.data_dir, *a], capture_output=True, text=True, timeout=60)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(a)}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r

def sync_pull():
    os.makedirs(args.data_dir, exist_ok=True)
    if not args.sync:
        return
    try:
        if not os.path.isdir(os.path.join(args.data_dir, ".git")):
            _git("init", "-q")
            _git("remote", "add", "origin", args.sync)
        _git("config", "user.name", os.getenv("GIT_AUTHOR_NAME", "brainstem"), check=False)
        _git("config", "user.email", os.getenv("GIT_AUTHOR_EMAIL", "brainstem@localhost"), check=False)
        if _git("ls-remote", "--heads", "origin", B, check=False).stdout.strip():
            _git("fetch", "-q", "origin", B)
            if _git("rev-parse", "--verify", "-q", "HEAD", check=False).returncode != 0:
                _git("checkout", "-q", "-B", B, f"origin/{B}")
            else:
                _git("pull", "-q", "--rebase", "origin", B)
        else:
            _git("checkout", "-q", "--orphan", B, check=False)
        sync_state.update(last=f"pulled {time.strftime('%H:%M:%S')}", error=None)
    except Exception as e:
        sync_state["error"] = str(e)
        print(f"[brainstem] memory pull failed: {e}")

def sync_push():
    if not args.sync:
        return
    with _lock:
        try:
            if not _git("status", "--porcelain").stdout.strip():
                return
            _git("add", "-A")
            _git("commit", "-q", "-m", f"memory: {time.strftime('%Y-%m-%d %H:%M:%S')}")
            r = _git("-c", "push.negotiate=true", "push", "-q", "-u", "origin", B, check=False)
            if r.returncode != 0:  # someone else pushed first: rebase and retry once
                _git("pull", "-q", "--rebase", "origin", B)
                _git("push", "-q", "origin", B)
            sync_state.update(last=f"pushed {time.strftime('%H:%M:%S')}", error=None)
        except Exception as e:
            sync_state["error"] = str(e)
            print(f"[brainstem] memory push failed: {e}")

sync_pull()

# ── brainstem ────────────────────────────────────────────────────────────────
import local_storage
local_storage._DATA_DIR = args.data_dir   # memory lives in the data dir, not the hatched folder
import brainstem
from flask import request, jsonify

if args.mode == "self":
    def _self_model(messages, tools=None):
        raise RuntimeError("Self-model mode: the AI that hatched this brainstem is its model. Use POST /act.")
    brainstem.call_copilot = _self_model

@brainstem.app.route("/act", methods=["POST"])
def act():
    d = request.get_json(force=True, silent=True) or {}
    name = d.get("agent")
    if not isinstance(name, str) or not name:
        return jsonify({"error": "agent is required"}), 400
    call_args = d.get("args") or {}
    if not isinstance(call_args, dict):
        return jsonify({"error": "args must be an object"}), 400
    agents = brainstem.load_agents()
    call = {"id": "act-1", "type": "function", "function": {"name": name, "arguments": json.dumps(call_args)}}
    results, logs = brainstem.run_tool_calls([call], agents, session_id=d.get("session_id"))
    return jsonify({"session_id": d.get("session_id"), "agent": name,
                    "result": results[0]["content"] if results else None, "agent_logs": logs})

@brainstem.app.after_request
def _after(resp):
    if request.path in ("/act", "/chat") and request.method == "POST":
        sync_push()   # synchronous so the memory is saved before the caller moves on
    return resp

def _mem_store():
    return local_storage.AzureFileStorageManager()

@brainstem.app.route("/memory", methods=["GET"])
def memory_get():
    """The whole memory, for the AI to save wherever this person's state lives."""
    data = _mem_store().read_json() or {}
    return jsonify({"entries": data if isinstance(data, dict) else {}})

@brainstem.app.route("/memory", methods=["POST"])
def memory_load():
    """Merge saved memory back in on hatch. Never overwrites an existing entry."""
    d = request.get_json(force=True, silent=True) or {}
    entries = d.get("entries")
    if not isinstance(entries, dict):
        return jsonify({"error": "entries must be an object"}), 400
    store = _mem_store()
    current = store.read_json() or {}
    if not isinstance(current, dict):
        current = {}
    added = 0
    for k, v in entries.items():
        if k not in current and isinstance(v, dict):
            current[k] = v
            added += 1
    if added:
        store.write_json(current)
    return jsonify({"restored": added, "total": len(current)})

@brainstem.app.route("/mode", methods=["GET"])
def mode():
    return jsonify({"mode": args.mode, "port": args.port, "data_dir": args.data_dir, "sync": sync_state})

@brainstem.app.route("/sync", methods=["POST"])
def sync_now():
    sync_pull(); sync_push()
    return jsonify(sync_state)

if __name__ == "__main__":
    brainstem.app.run(host=args.host, port=args.port, threaded=True, use_reloader=False)
