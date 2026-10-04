"""Pushes each agent's README.md to its Agentverse profile, and checks the Innovation Lab badges.

    python update_readmes.py            # all five
    python update_readmes.py arcade     # or sprout / tutor / curriculum / garden
    python update_readmes.py --check    # only report what's on Agentverse

Every agent must be categorised under Innovation Lab, which Agentverse reads from the badges in the
profile README. A README missing either badge is refused here, before anything is uploaded.
Needs AGENTVERSE_API_KEY in uagents-python/.env.
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

import deploy_hosted as d

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")

BADGES = [
    "![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)",
    "![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)",
]
FOLDER = {"sprout": "orchestrator", "tutor": "tutor", "curriculum": "curriculum", "arcade": "arcade", "garden": "garden"}


def local_readme(target: str) -> str:
    return (HERE / FOLDER[target] / "README.md").read_text(encoding="utf-8")


def badges_in(text: str) -> bool:
    return all(b in text for b in BADGES)


def remote_readme(key: str, target: str) -> str:
    r = d.request("GET", f"/v1/hosting/agents/{d.ADDRESSES[target]}", key)
    r.raise_for_status()
    return r.json().get("readme") or ""


if __name__ == "__main__":
    key = os.getenv("AGENTVERSE_API_KEY") or sys.exit("Set AGENTVERSE_API_KEY in uagents-python/.env")
    targets = [a for a in sys.argv[1:] if not a.startswith("--")] or list(FOLDER)
    for t in targets:
        text = local_readme(t)
        if not badges_in(text):
            sys.exit(f"{t}: {FOLDER[t]}/README.md is missing the Innovation Lab or hackathon badge")
        if "--check" not in sys.argv:
            r = d.request("PUT", f"/v1/hosting/agents/{d.ADDRESSES[t]}", key, json={"readme": text})
            r.raise_for_status()
        live = remote_readme(key, t)
        print(f"{t:10} {len(live):5} chars on Agentverse, badges {'present' if badges_in(live) else 'MISSING'}, "
              f"{'matches' if live.strip() == text.strip() else 'differs from'} the repo README")
