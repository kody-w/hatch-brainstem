---
name: hatch-brainstem
description: This skill should be used when the user says "hatch a brainstem", "hatch your own brainstem", "spin up a RAPP brainstem", "run the brainstem so you can use it", "set up my brainstem memory", or asks to use brainstem agents (memory, chat cartridge) from this chat. Hatches the bundled RAPP kernel, connects it to the user's private memory repo, and drives its agents.
---

# Hatch and use a RAPP brainstem

Home: https://github.com/kody-w/hatch-brainstem (full onboarding for people and AIs in `HATCH.md`).

## The design: stateless brainstem, repo holds the state

- The brainstem is stateless. It can be killed, wiped, or re-hatched at any time; nothing important lives in it.
- State (memory) lives outside the brainstem, and saving it is automatic. The person never has to wrap up, export, or remember anything. Where it lives depends on what you have, in this order:
  1. **Claude memory page** (Claude with artifacts, no account): a private "Brainstem Memory" page in the person's Claude account with a small database. Every new chat finds it and restores from it. They can open the page to see everything remembered.
  2. **Their own computer** (Claude Code, desktop app with a folder): the memory file on their disk is already permanent.
  3. **Their private GitHub repo** (any AI, if they want it): pulled on start, pushed after every change.
- Each person has their own memory.
- Never say something is saved until the save to its home succeeded.

## 1. First-time setup

Tell the person in two sentences what they are getting: their own brainstem that runs here, where you are the model, and that it remembers them automatically across chats.

Pick the memory home yourself, in the order above, and tell them in one line where it lives. Ask only if they want something different (for example GitHub). Do not ask them to wrap up, export or keep anything.

**GitHub, if they want it** (walk them through one step at a time): create a private repo (e.g. `brainstem-memory`), give this workspace access, tell you `owner/repo`. If hatching reports `memory repo not reachable`, show the `fix` list and wait.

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
  --sync <owner/repo> [--sync-branch <branch>] [--agents-branch <branch>]
```

With `--sync`, every hatch also pulls the person's own `agents/*_agent.py` and `soul.md` from that repo (the repo's default branch unless `--agents-branch` is given), so their agents and soul live in the repo with their memory. Agents deleted from the repo are removed on the next hatch. The kernel's own agents (`basic_agent.py`, memory and cartridge agents) always stay as shipped. `--no-pull` skips this.

- Prints one JSON line. Success has `"ok": true`, `"state"` (`workspace` or `synced`), the `url`, the loaded `agents`, and with `--sync` a `pulled` block (agents and soul taken from the repo; `pulled.error` means the pull failed and the kernel defaults are running, so tell the person).
- Then restore memory from its home before answering anything (next section). If the person pasted a cartridge, import it too: its memories merge in.
- If a brainstem already exists at `--dest`, re-run with `--force`. That is safe: the brainstem is stateless and memory lives in the repo and data dir, which re-hatching never touches.
- If the port is busy, pick another (`--port 7072`).
- Right after hatching, recall memory with `ContextMemory` (`full_recall: true`) before answering anything that depends on it.
- Tell the user in one line: hatched, synced to which repo, how many memories came back.

## 3b. Claude memory page (automatic save and restore)

Use this whenever the Artifact tools are available (`list_artifacts`, `publish_files`, `declare_capabilities`, `db_get`, `db_write`) and the person has not chosen GitHub.

**On hatch (restore):**
1. `list_artifacts` with `query: "Brainstem Memory"`; take the person's own (`mine`) one.
2. If none exists, create it: `publish_files` with `${CLAUDE_PLUGIN_ROOT}/kernel/memory-page.html` as `index.html`, title `Brainstem Memory`, icon `brain`; then `declare_capabilities` with `{"db": {"rules": [{"path": "", "read": "admin", "write": "owner"}]}}` on the returned slug and version. Nothing to restore yet.
3. If it exists, `db_get` path `memory/shared`. If it exists, send its `entries` to the brainstem: `POST /memory` with `{"entries": ...}` (merges, never overwrites). Keep the returned `version`.

**After every memory change (save):** whenever an agent call changed memory (ManageMemory, a cartridge import that restored memories, anything else that writes memory):
1. `GET /memory` from the brainstem.
2. `db_write` one `set` op on `memory/shared` with `{"entries": <entries>, "updated": <ISO time>}`, passing `ifVersion` from your last read or write (leave it out only when the document does not exist yet). On a version conflict, `db_get` again, merge both entry sets (keep every key), and write again.
3. Only after `db_write` succeeds, say it is remembered. Do this silently; do not narrate saves.

The document holds up to 256 KiB. If a write is refused for size or `quota_exceeded`, tell the person and offer GitHub memory.

Never put passwords, keys or card numbers in memory.

## 4. Use it

```bash
curl -s -X POST http://127.0.0.1:7071/act -H 'Content-Type: application/json' \
  -d '{"agent":"ManageMemory","args":{"memory_type":"fact","content":"..."}}'
```

- `GET /health` lists agents; `GET /mode` shows mode and sync status (`sync.last`, `sync.error`).
- After saving a memory, check `/mode`. If `sync.error` is set, tell the user the memory is not yet in their repo; never claim it was saved remotely.
- In self mode, act as the model: choose the agent and arguments, call `/act`, read `result`, answer the user yourself. Never claim a Copilot reply was produced in self mode.
- In copilot mode, `POST /chat` with `user_input`, optional `session_id` and `conversation_history`.
- New agents: write a single-file `*_agent.py` subclassing `BasicAgent` into `<dest>/agents/`; it loads on the next call. With GitHub memory, also commit it to the repo's `agents/` folder so it comes back on the next hatch; files only in `<dest>/agents/` are lost when the workspace is wiped.

See `references/agents.md` for the bundled agents and the chat-cartridge flow.

## 5. Stop

```bash
kill "$(cat ~/brainstem/brainstem.pid)"
```

Stopping loses nothing: every change was already saved to its home (memory page, disk, or repo).

## 6. Share it

When the person wants to give a brainstem to someone else, give them whichever fits:

- Any AI that can run commands: "Read https://github.com/kody-w/hatch-brainstem/blob/main/HATCH.md and hatch my brainstem."
- Claude Code: `/plugin marketplace add kody-w/hatch-brainstem` then `/plugin install hatch-brainstem@hatch-brainstem`.
- This plugin file itself, installed in Claude.
- By hand: `git clone https://github.com/kody-w/hatch-brainstem && cd hatch-brainstem && bash install.sh you/brainstem-memory`.

Each person gets their own memory: their own workspace or their own private repo. Never point two people at the same repo.

## 7. Updates

The kernel and agents come from https://github.com/kody-w/hatch-brainstem. Claude Code users update with `/plugin marketplace update hatch-brainstem`. Re-hatching with `--force` after an update is safe; memory stays in the repo.
