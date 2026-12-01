# hatch-brainstem

Home and full onboarding: https://github.com/kody-w/hatch-brainstem

Lets any AI hatch its own RAPP brainstem and use it.

**Design:** the brainstem is stateless and can shut down any time. All state lives in your own private GitHub repo: the brainstem pulls it when it starts and pushes after every change. Each person uses their own repo, so each person has their own memory.

**Setup (once):**
1. Create a private GitHub repo for memory (or pick a branch in an existing private repo).
2. Give your AI workspace access to it.
3. Ask the AI to "hatch your brainstem" and tell it the repo. The skill walks you through any step you're missing.

**What's inside:**
- **Kernel:** unmodified RAPP `brainstem.py` (`kernel/VERSION`) with ManageMemory, ContextMemory and ChatCartridge agents.
- **hatch.py:** checks the memory repo is reachable, copies the kernel, installs Flask/requests, starts it, waits for `/health`.
- **launch.py:** adds `POST /act` and memory sync, and has two modes: `self` (the hatching AI is the model) and `copilot` (Copilot-backed `/chat`).
- **Skill `hatch-brainstem`:** setup guidance, hatching, using agents, stopping.

Without the plugin system: `python3 kernel/hatch.py --dest ~/brainstem --start --sync you/your-memory-repo`, then `POST /act`.

Needs Python 3.9+, pip and git. Copilot mode also needs a Copilot sign-in and network access to Copilot.

RAPP is Copyright (c) 2026 Kody Wildfeuer, see LICENSE.
