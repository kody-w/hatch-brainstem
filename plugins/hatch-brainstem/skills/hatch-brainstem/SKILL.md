---
name: hatch-brainstem
description: This skill should be used when the user says "hatch a brainstem", "hatch your own brainstem", "spin up a RAPP brainstem", "run the brainstem so you can use it", "set up my brainstem memory", or asks to use brainstem agents (memory, chat cartridge) from this chat. Hatches the bundled RAPP kernel, connects it to the user's private memory repo, and drives its agents.
---

# Hatch and use a RAPP brainstem

Home: https://github.com/kody-w/hatch-brainstem (full onboarding for people and AIs in `HATCH.md`).

## The design: stateless brainstem, repo holds the state

- The brainstem is stateless. It can be killed, wiped, or re-hatched at any time; nothing important lives in it.
- All state (memory) lives in the user's own private Git repo. The brainstem pulls it on start and pushes after every change.
- Each user has their own repo, so each user has their own memory.
- Never treat anything that exists only in the hatched folder or the local data dir as saved.

## 1. First-time setup (guide the user)

Start by telling the person in two sentences what they are getting: their own brainstem that runs here, with all its memory in their own private GitHub repo, so it remembers them across sessions and nobody else sees it.

Check whether the user already has a memory repo: ask once, or use one they named before. If they do not have one, walk them through it in plain steps, one at a time:

1. **Create a private repo** on GitHub for the brainstem's memory (for example `brainstem-memory`). An existing private brainstem repo also works; then use a dedicated branch such as `claude-memory` so memory never mixes with other content.
2. **Give this workspace access** to that repo. In Claude, that means connecting GitHub and allowing the repo for this session; on their own computer, that means `git` can push to it (they are signed in to GitHub).
3. **Tell you the repo** as `owner/repo` (and branch, if not `main`).

Then hatch with sync (step 3). If hatching reports `memory repo not reachable`, show the user its `fix` list and wait; do not fall back silently to local-only.

If the user explicitly wants no repo, hatch without `--sync` and say once that memory will be lost when the workspace goes away.

## 2. Pick the mode

- **self** (default): the AI running this skill is the brainstem's model. The brainstem hot-loads and runs agents; the AI decides which agent to call via `POST /act`. Use this whenever GitHub Copilot is unreachable or not signed in.
- **copilot**: the normal brainstem; `POST /chat` calls GitHub Copilot. Use only when the user asks and the machine can reach `api.githubcopilot.com` with a Copilot sign-in.

## 3. Hatch (every session)

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/kernel/hatch.py" --dest ~/brainstem --mode self --port 7071 --start \
  --sync <owner/repo> [--sync-branch <branch>]
```

- Prints one JSON line. Success has `"ok": true`, `"state": "synced"`, the `url`, and the loaded `agents`.
- If a brainstem already exists at `--dest`, re-run with `--force`. That is safe: the brainstem is stateless and memory lives in the repo and data dir, which re-hatching never touches.
- If the port is busy, pick another (`--port 7072`).
- Right after hatching, recall memory with `ContextMemory` (`full_recall: true`) before answering anything that depends on it.
- Tell the user in one line: hatched, synced to which repo, how many memories came back.

## 4. Use it

```bash
curl -s -X POST http://127.0.0.1:7071/act -H 'Content-Type: application/json' \
  -d '{"agent":"ManageMemory","args":{"memory_type":"fact","content":"..."}}'
```

- `GET /health` lists agents; `GET /mode` shows mode and sync status (`sync.last`, `sync.error`).
- After saving a memory, check `/mode`. If `sync.error` is set, tell the user the memory is not yet in their repo; never claim it was saved remotely.
- In self mode, act as the model: choose the agent and arguments, call `/act`, read `result`, answer the user yourself. Never claim a Copilot reply was produced in self mode.
- In copilot mode, `POST /chat` with `user_input`, optional `session_id` and `conversation_history`.
- New agents: write a single-file `*_agent.py` subclassing `BasicAgent` into `<dest>/agents/`; it loads on the next call.

See `references/agents.md` for the bundled agents and the chat-cartridge flow.

## 5. Stop

```bash
kill "$(cat ~/brainstem/brainstem.pid)"
```

Stopping loses nothing: every change was already pushed to the repo.

## 6. Share it

When the person wants to give a brainstem to someone else, give them whichever fits:

- Any AI that can run commands: "Read https://github.com/kody-w/hatch-brainstem/blob/main/HATCH.md and hatch my brainstem."
- Claude Code: `/plugin marketplace add kody-w/hatch-brainstem` then `/plugin install hatch-brainstem@hatch-brainstem`.
- This plugin file itself, installed in Claude.
- By hand: `git clone https://github.com/kody-w/hatch-brainstem && cd hatch-brainstem && bash install.sh you/brainstem-memory`.

Each new person sets up their own private memory repo; never point two people at the same one.

## 7. Updates

The kernel and agents come from https://github.com/kody-w/hatch-brainstem. Claude Code users update with `/plugin marketplace update hatch-brainstem`. Re-hatching with `--force` after an update is safe; memory stays in the repo.
