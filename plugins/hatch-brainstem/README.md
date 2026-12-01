# hatch-brainstem

Home and full onboarding: https://github.com/kody-w/hatch-brainstem

Lets any AI hatch its own RAPP brainstem and use it.

**Design:** the brainstem is stateless and can shut down any time; your AI is its model. Memory lives where you choose: in your **workspace** (no account; permanent on your own computer, carried between cloud chats by a chat cartridge) or in your own **private GitHub repo** (permanent anywhere, automatic).

**Setup:** ask your AI to "hatch your brainstem". It asks where your memory should live and walks you through it.

**What's inside:**
- **Kernel:** unmodified RAPP `brainstem.py` (`kernel/VERSION`) with ManageMemory, ContextMemory and ChatCartridge agents.
- **hatch.py:** checks the memory repo is reachable, copies the kernel, installs Flask/requests, starts it, waits for `/health`.
- **launch.py:** adds `POST /act` and memory sync, and has two modes: `self` (the hatching AI is the model) and `copilot` (Copilot-backed `/chat`).
- **Skill `hatch-brainstem`:** setup guidance, hatching, using agents, stopping.

Without the plugin system: `python3 kernel/hatch.py --dest ~/brainstem --start --sync you/your-memory-repo`, then `POST /act`.

Needs Python 3.9+ and pip (plus git for GitHub memory). Copilot mode also needs a Copilot sign-in and network access to Copilot.

RAPP is Copyright (c) 2026 Kody Wildfeuer, see LICENSE.
