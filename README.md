# Hatch your own brainstem

A **brainstem** is a small local AI agent server from [RAPP](https://github.com/kody-w/RAPP). This repo lets anyone hatch their own, from scratch, and have the AI they already use run it.

- **Stateless brainstem.** It can shut down anytime and nothing is lost.
- **Your memory lives in your own private GitHub repo.** The brainstem pulls it on start and pushes after every change. Nobody else sees it.
- **Your AI is the model.** It decides which agents to call (or use GitHub Copilot if you prefer).

## Start here

**Easiest: tell your AI.** Paste this into Claude (with code execution), Claude Code, or any AI that can run commands:

> Read https://github.com/kody-w/hatch-brainstem/blob/main/HATCH.md and hatch my brainstem.

It walks you through everything, including setting up your private memory repo.

**Claude Code plugin:**

```
/plugin marketplace add kody-w/hatch-brainstem
/plugin install hatch-brainstem@hatch-brainstem
```

Then say "hatch my brainstem."

**By hand:**

1. Create a private GitHub repo for your memory, e.g. `you/brainstem-memory`.
2. Run:
   ```bash
   git clone https://github.com/kody-w/hatch-brainstem && cd hatch-brainstem
   bash install.sh you/brainstem-memory
   ```
3. Your brainstem is at `http://127.0.0.1:7071`. Try `curl -s localhost:7071/health`.

## What you get

| Agent | Does |
|---|---|
| ManageMemory | Saves things to remember |
| ContextMemory | Recalls them |
| ChatCartridge | Exports a chat as a portable JSON file and resumes it in any AI |

Add your own: drop a single-file `*_agent.py` into `~/brainstem/agents/`.

## Needs

Python 3.9+, pip, git. Copilot mode also needs a GitHub Copilot sign-in.

## License

RAPP is Copyright (c) 2026 Kody Wildfeuer. See [LICENSE](LICENSE).
