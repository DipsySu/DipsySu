"""Publish all four images together, never partially or on the source branch."""

import json
import os
import subprocess
from pathlib import Path

BRANCH = "garden-art"
FILES = (
    "window-dark.svg",
    "window-light.svg",
    "window-dark-still.svg",
    "window-light-still.svg",
)


def github(endpoint, method="GET", **payload):
    repo = os.environ["GITHUB_REPOSITORY"]
    cmd = ["gh", "api", f"repos/{repo}/git/{endpoint}", "--method", method]
    if payload:
        cmd += ["--input", "-"]
    return json.loads(subprocess.check_output(cmd, input=json.dumps(payload).encode()))


def publish(directory):
    refs = github(f"matching-refs/heads/{BRANCH}")
    head = next(
        (r["object"]["sha"] for r in refs if r["ref"] == f"refs/heads/{BRANCH}"), None
    )
    previous = github(f"commits/{head}")["tree"]["sha"] if head else None
    entries = [
        {
            "path": name,
            "mode": "100644",
            "type": "blob",
            "content": (directory / name).read_text(encoding="utf-8"),
        }
        for name in FILES
    ]
    base = {"base_tree": previous} if previous else {}
    tree = github("trees", "POST", tree=entries, **base)["sha"]
    if tree == previous:
        print("Garden is current.")
        return
    commit = github(
        "commits",
        "POST",
        message="Refresh the contribution garden",
        tree=tree,
        parents=[head] if head else [],
    )
    if head:
        github(f"refs/heads/{BRANCH}", "PATCH", sha=commit["sha"], force=False)
    else:
        github("refs", "POST", ref=f"refs/heads/{BRANCH}", sha=commit["sha"])
    print(f"Published {BRANCH} at {commit['sha']}")


if __name__ == "__main__":
    publish(Path("dist"))
