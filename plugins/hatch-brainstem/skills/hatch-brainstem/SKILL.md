---
name: hatch-brainstem
description: This skill should be used when the user says "hatch a brainstem", "hatch your own brainstem", "spin up a RAPP brainstem", "run the brainstem so you can use it", "set up my brainstem memory", or asks to use brainstem agents (memory, chat cartridge) from this chat. Hatches the bundled RAPP kernel, connects it to the user's private memory repo, and drives its agents.
---

# Hatch and use a RAPP brainstem

Home: https://github.com/kody-w/hatch-brainstem (full onboarding for people and AIs in `HATCH.md`).

## The design: stateless brainstem, repo holds the state

- The brainstem is stateless. It can be killed, wiped, or re-hatched at any time; nothing important lives in it.
- State (memory) lives outside the brainstem, in one of two places the person chooses:
  - **Workspace** (no account needed): a JSON file in the workspace. Permanent on the person's own computer. In a cloud chat it lasts for that chat, and a chat cartridge carries it to the next one.
  - **GitHub** (permanent anywhere, automatic): the person's own private repo. The brainstem pulls on start and pushes after every change.
- Each person has their own memory.
- Never tell the person something is saved for good unless it is in their repo, on their own computer, or in a cartridge they have.

## 1. First-time setup (guide the user)

Tell the person in two sentences what they are getting: their own brainstem that runs here, where you are the model, with memory that stays theirs.

Then offer the two memory options in plain words and let them pick:

1. **Workspace** (default, nothing to set up). Memory is saved in this workspace.
   - On their own computer (Claude Code, or the desktop app with a folder connected) it is permanent.
   - In a cloud chat it lasts for this chat. When they wrap up, export a chat cartridge (it carries their memory); in the next chat, import it and the memory comes back.
2. **GitHub** (permanent anywhere, automatic). Walk them through it one step at a time:
   1. Create a private repo, e.g. `brainstem-memory` (or use a dedicated branch in an existing private repo).
   2. Give this workspace access to it (connect GitHub and allow the repo, or be signed in so `git` can push).
   3. Tell you `owner/repo` (and branch, if not `main`).

If hatching with GitHub reports `memory repo not reachable`, show the `fix` list and wait; do not silently switch to workspace memory.

## 2. Pick the mode

- **self** (default): the AI running this skill is the brainstem's model. The brainstem hot-loads and runs agents; the AI decides which agent to call via `POST /act`. Use this whenever GitHub Copilot is unreachable or not signed in.
- **copilot**: the normal brainstem; `POST /chat` calls GitHub Copilot. Use only when the user asks and the machine can reach `api.githubcopilot.com` with a Copilot sign-in.

## 3. Hatch (every session)

Workspace memory:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/kernel/hatch.py" --dest ~/brainstem --mode self --port 7071 --start
```

GitHub memory:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/kernel/hatch.py" --dest ~/brainstem --mode self --port 7071 --start \
  --sync <owner/repo> [--sync-branch <branch>]
```

- Prints one JSON line. Success has `"ok": true`, `"state"` (`workspace` or `synced`), the `url`, and the loaded `agents`.
- Workspace memory in a cloud chat: if the person brought a cartridge, import it right after hatching (`ChatCartridge` `import`); its memories are restored automatically.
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

With GitHub memory, stopping loses nothing. With workspace memory in a cloud chat, export a cartridge before the chat ends and give it to the person, or their memory is lost with the workspace.

## 6. Share it

When the person wants to give a brainstem to someone else, give them whichever fits:

- Any AI that can run commands: "Read https://github.com/kody-w/hatch-brainstem/blob/main/HATCH.md and hatch my brainstem."
- Claude Code: `/plugin marketplace add kody-w/hatch-brainstem` then `/plugin install hatch-brainstem@hatch-brainstem`.
- This plugin file itself, installed in Claude.
- By hand: `git clone https://github.com/kody-w/hatch-brainstem && cd hatch-brainstem && bash install.sh you/brainstem-memory`.

Each person gets their own memory: their own workspace or their own private repo. Never point two people at the same repo.

## 7. Updates

The kernel and agents come from https://github.com/kody-w/hatch-brainstem. Claude Code users update with `/plugin marketplace update hatch-brainstem`. Re-hatching with `--force` after an update is safe; memory stays in the repo.
