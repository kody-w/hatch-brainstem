# HATCH.md: instructions for an AI

You are reading this because a person wants their own RAPP brainstem. Follow these steps in order. Talk to the person in plain language; do not show them file paths unless they ask.

## What you are building

- A **brainstem**: a small local server (the RAPP kernel) that hot-loads agents and runs them.
- It is **stateless**. It can shut down or be wiped at any time.
- Its **memory saves automatically** to a home that outlives the chat, so the person never wraps up or exports anything. One person, one memory.
- **You are its model** (self mode): you decide which agent to call and call it with `POST /act`. If the person has GitHub Copilot and wants it, copilot mode lets `POST /chat` use Copilot instead.

## Step 1: Check what you have

You need a shell, `python3` (3.9+) and `pip` (plus `git` to fetch this repo or use GitHub memory). If you have no shell (a plain chat app), tell the person this needs an AI that can run commands, such as Claude with code execution, Claude Code, or a terminal, and stop.

## Step 2: Get this repo

```bash
git clone --depth 1 https://github.com/kody-w/hatch-brainstem ~/hatch-brainstem
```

If you are Claude Code, you can instead run `/plugin marketplace add kody-w/hatch-brainstem` and `/plugin install hatch-brainstem@hatch-brainstem`, then use the `hatch-brainstem` skill.

## Step 3: Pick the memory home

Choose for the person, in this order, and tell them in one line:

1. **You are Claude with Artifact tools** (`list_artifacts`, `db_get`, `db_write`): a private *Brainstem Memory* page in their Claude account. Follow "Claude memory page" in `plugins/hatch-brainstem/skills/hatch-brainstem/SKILL.md` (the page is `plugins/hatch-brainstem/kernel/memory-page.html`).
2. **You run on their own computer**: the memory file on disk is already permanent.
3. **Otherwise, or if they ask**: their own private GitHub repo. Guide them one step at a time: create a private repo (e.g. `brainstem-memory`; if `gh` is signed in you may offer `gh repo create brainstem-memory --private` after they say yes), give this workspace access, and get `owner/repo`.

Restore on hatch with `POST /memory {"entries": ...}`; save after every memory change by reading `GET /memory` and writing it to the home. GitHub memory does both by itself.

## Step 4: Hatch (every session)

```bash
bash ~/hatch-brainstem/install.sh                     # memory page or own computer
bash ~/hatch-brainstem/install.sh <owner/repo> [memory-branch] [agents-branch]  # GitHub memory
```

- It prints one JSON line. Success has `"ok": true` and `"state"` of `workspace` or `synced`.
- With a repo, it also pulls the person's own `agents/*_agent.py` and `soul.md` from it (see `pulled` in the output). If `pulled.error` is set, tell them their agents did not load.
- Restore their memory from its home now (Step 3). If they pasted a chat cartridge, import it too.
- `memory repo not reachable` means step 3 is incomplete: show the person the `fix` list and wait. Never switch to workspace memory without telling them.
- Re-running is always safe: the brainstem is stateless and memory is in the repo.

Then recall memory before answering anything that depends on it:

```bash
curl -s -X POST http://127.0.0.1:7071/act -H 'Content-Type: application/json' \
  -d '{"agent":"ContextMemory","args":{"full_recall":true}}'
```

Tell the person in one line: hatched, synced to which repo, how many memories came back.

## Step 5: Use it

- Save a memory: `{"agent":"ManageMemory","args":{"memory_type":"fact","content":"..."}}`
- Recall: `{"agent":"ContextMemory","args":{"keywords":["..."]}}`
- Carry a chat between AIs: `{"agent":"ChatCartridge","args":{"action":"import","cartridge":"<json>"}}` (see `plugins/hatch-brainstem/skills/hatch-brainstem/references/agents.md`).
- `GET /mode` shows sync status. If `sync.error` is set after a save, tell the person the memory is not in their repo yet. Never claim it was saved when it wasn't.
- New agents: a single-file `*_agent.py` that subclasses `BasicAgent`, dropped into `~/brainstem/agents/`, loads on the next call. With GitHub memory, commit it to the repo's `agents/` folder too so the next hatch brings it back.

## Step 6: Stop

`kill "$(cat ~/brainstem/brainstem.pid)"`. Nothing is lost: every change was already saved to its home.
