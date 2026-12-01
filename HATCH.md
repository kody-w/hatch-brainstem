# HATCH.md: instructions for an AI

You are reading this because a person wants their own RAPP brainstem. Follow these steps in order. Talk to the person in plain language; do not show them file paths unless they ask.

## What you are building

- A **brainstem**: a small local server (the RAPP kernel) that hot-loads agents and runs them.
- It is **stateless**. It can shut down or be wiped at any time.
- All of its **state (memory) lives in the person's own private GitHub repo**. The brainstem pulls it on start and pushes after every change. One person, one repo, one memory.
- **You are its model** (self mode): you decide which agent to call and call it with `POST /act`. If the person has GitHub Copilot and wants it, copilot mode lets `POST /chat` use Copilot instead.

## Step 1: Check what you have

You need a shell, `python3` (3.9+), `pip` and `git`. If you have no shell (a plain chat app), tell the person this needs an AI that can run commands, such as Claude with code execution, Claude Code, or a terminal, and stop.

## Step 2: Get this repo

```bash
git clone --depth 1 https://github.com/kody-w/hatch-brainstem ~/hatch-brainstem
```

If you are Claude Code, you can instead run `/plugin marketplace add kody-w/hatch-brainstem` and `/plugin install hatch-brainstem@hatch-brainstem`, then use the `hatch-brainstem` skill.

## Step 3: Set up the memory repo (once per person)

Ask whether they already have a private repo for brainstem memory. If not, guide them, one step at a time:

1. **Create a private repo** on GitHub, for example `brainstem-memory`. If `gh` is signed in, you may offer to run `gh repo create brainstem-memory --private` after they say yes. An existing private repo works too; then use a dedicated branch such as `brainstem-memory` so it never mixes with other content.
2. **Give your workspace access** so `git` can push to it (signed in to GitHub, or the repo connected and allowed for this session).
3. Get the name as `owner/repo` (and the branch, if not `main`).

If they decline a repo, you can still hatch local-only, but tell them once that memory will be lost when the workspace goes away.

## Step 4: Hatch (every session)

```bash
bash ~/hatch-brainstem/install.sh <owner/repo> [branch]
```

- It prints one JSON line. Success has `"ok": true` and `"state": "synced"`.
- `memory repo not reachable` means step 3 is incomplete: show the person the `fix` list and wait. Never fall back to local-only without telling them.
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
- New agents: a single-file `*_agent.py` that subclasses `BasicAgent`, dropped into `~/brainstem/agents/`, loads on the next call.

## Step 6: Stop

`kill "$(cat ~/brainstem/brainstem.pid)"`. Nothing is lost.
