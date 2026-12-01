# HATCH.md: instructions for an AI

You are reading this because a person wants their own RAPP brainstem. Follow these steps in order. Talk to the person in plain language; do not show them file paths unless they ask.

## What you are building

- A **brainstem**: a small local server (the RAPP kernel) that hot-loads agents and runs them.
- It is **stateless**. It can shut down or be wiped at any time.
- Its **memory lives where the person chooses**: in the **workspace** (no account; permanent on their own computer, carried between cloud chats by a chat cartridge) or in their own **private GitHub repo** (permanent anywhere; pulled on start, pushed after every change). One person, one memory.
- **You are its model** (self mode): you decide which agent to call and call it with `POST /act`. If the person has GitHub Copilot and wants it, copilot mode lets `POST /chat` use Copilot instead.

## Step 1: Check what you have

You need a shell, `python3` (3.9+) and `pip` (plus `git` to fetch this repo or use GitHub memory). If you have no shell (a plain chat app), tell the person this needs an AI that can run commands, such as Claude with code execution, Claude Code, or a terminal, and stop.

## Step 2: Get this repo

```bash
git clone --depth 1 https://github.com/kody-w/hatch-brainstem ~/hatch-brainstem
```

If you are Claude Code, you can instead run `/plugin marketplace add kody-w/hatch-brainstem` and `/plugin install hatch-brainstem@hatch-brainstem`, then use the `hatch-brainstem` skill.

## Step 3: Choose where memory lives

Offer both in plain words and let the person pick:

- **Workspace** (default, nothing to set up). Permanent on their own computer. In a cloud chat it lasts for that chat: before it ends, export a chat cartridge (it carries the memory) and give it to them; next time they paste it and you import it.
- **GitHub** (permanent anywhere, automatic). Guide them one step at a time: create a private repo (e.g. `brainstem-memory`; if `gh` is signed in you may offer `gh repo create brainstem-memory --private` after they say yes), give this workspace access, and get `owner/repo`.

## Step 4: Hatch (every session)

```bash
bash ~/hatch-brainstem/install.sh                     # workspace memory
bash ~/hatch-brainstem/install.sh <owner/repo> [branch]  # GitHub memory
```

- It prints one JSON line. Success has `"ok": true` and `"state"` of `workspace` or `synced`.
- If they brought a chat cartridge, import it now: its memories are restored.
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
- New agents: a single-file `*_agent.py` that subclasses `BasicAgent`, dropped into `~/brainstem/agents/`, loads on the next call.

## Step 6: Stop

`kill "$(cat ~/brainstem/brainstem.pid)"`. With GitHub memory nothing is lost. With workspace memory in a cloud chat, export a cartridge first and give it to the person.
