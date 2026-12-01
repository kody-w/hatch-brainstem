# hatch-brainstem

Home and full onboarding: https://github.com/kody-w/hatch-brainstem

Lets any AI hatch its own RAPP brainstem and use it.

**Design:** the brainstem is stateless and can shut down any time; your AI is its model. Memory saves automatically to a home that outlives the chat: a private **Brainstem Memory** page in your Claude account (no other account needed), your own computer's disk, or your own private GitHub repo. You never have to wrap up or export anything.

**Setup:** ask your AI to "hatch your brainstem". It picks where your memory lives and tells you.

**What's inside:**
- **Kernel:** unmodified RAPP `brainstem.py` (`kernel/VERSION`) with ManageMemory, ContextMemory and ChatCartridge agents.
- **hatch.py:** checks the memory repo is reachable, copies the kernel, installs Flask/requests, starts it, waits for `/health`.
- **launch.py:** adds `POST /act` and memory sync, and has two modes: `self` (the hatching AI is the model) and `copilot` (Copilot-backed `/chat`).
- **Skill `hatch-brainstem`:** setup guidance, hatching, using agents, stopping.

Without the plugin system: `python3 kernel/hatch.py --dest ~/brainstem --start --sync you/your-memory-repo`, then `POST /act`.

Needs Python 3.9+ and pip (plus git for GitHub memory). Copilot mode also needs a Copilot sign-in and network access to Copilot.

RAPP is Copyright (c) 2026 Kody Wildfeuer, see LICENSE.
