> **This plugin now lives at [airaptr/owner-keeper](https://github.com/airaptr/owner-keeper).**
> New installs should start there: it is this plugin plus a Keeper for everything you ask, every chat saved, and a shelf it grows from.
> This repository stays up so existing installs keep working. It gets no new versions.

# Hatch your own brainstem

A **brainstem** is a small local AI agent server from [RAPP](https://github.com/kody-w/RAPP). This repo lets anyone hatch their own, from scratch, and have the AI they already use run it.

- **Stateless brainstem.** It can shut down anytime and nothing is lost.
- **It remembers you automatically.** Memory saves after every change to a home that outlives the chat: a private *Brainstem Memory* page in your Claude account (no other account needed), your own computer, or your own private GitHub repo. Nothing to wrap up or export.
- **Your AI is the model.** It decides which agents to call (or use GitHub Copilot if you prefer).

## Start here

**Easiest: tell your AI.** Paste this into Claude (with code execution), Claude Code, or any AI that can run commands:

> Read https://github.com/kody-w/hatch-brainstem/blob/main/HATCH.md and hatch my brainstem.

It sets up where your memory lives and tells you.

**Claude Code plugin:**

```
/plugin marketplace add kody-w/hatch-brainstem
/plugin install hatch-brainstem@hatch-brainstem
```

Then say "hatch my brainstem."

**By hand:**

```bash
git clone https://github.com/kody-w/hatch-brainstem && cd hatch-brainstem
bash install.sh                        # memory on this computer
bash install.sh you/brainstem-memory   # or: memory in your own private GitHub repo
```

Your brainstem is at `http://127.0.0.1:7071`. Try `curl -s localhost:7071/health`.

## What you get

| Agent | Does |
|---|---|
| ManageMemory | Saves things to remember |
| ContextMemory | Recalls them |
| ChatCartridge | Exports a chat (and its memory) as a portable JSON file and resumes it in any AI |

Add your own: drop a single-file `*_agent.py` into `~/brainstem/agents/`. With a private repo, keep them in the repo's `agents/` folder (and your `soul.md` at its root): every hatch pulls them in.

## Needs

Python 3.9+ and pip. Git for GitHub memory. Copilot mode also needs a GitHub Copilot sign-in.

## License

RAPP is Copyright (c) 2026 Kody Wildfeuer. See [LICENSE](LICENSE).
