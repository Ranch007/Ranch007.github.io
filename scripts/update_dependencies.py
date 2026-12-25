"""Resolve stable releases once, then reproduce the tested pins in a clean checkout."""
import json
import os
from pathlib import Path
import re

from check_updates import PINS, REPOS, installed, latest_tag, run, version

THEME = "themes/hugo-theme-stack"


def resolve(current, selection):
    changes = {}
    for name, old in current.items():
        if selection not in ("all", name):
            continue
        tag = latest_tag(REPOS[name])
        if version(tag) > version(old):
            changes[name] = tag
    if "Stack" in changes:
        tag = changes["Stack"]
        run("git", "-C", THEME, "fetch", "origin", f"refs/tags/{tag}:refs/tags/{tag}")
        changes["commit"] = run("git", "-C", THEME, "rev-parse", f"refs/tags/{tag}^{{commit}}")
    return changes


def apply(current, changes):
    lines = ["| 组件 | 当前版本 | 目标版本 |", "|---|---|---|"]
    pins = PINS.read_text()
    for name, old in current.items():
        if name not in changes:
            continue
        tag = changes[name]
        if version(tag) <= version(old):
            raise ValueError(f"Invalid upgrade for {name}")
        if name == "Stack":
            sha = changes["commit"]
            if not re.fullmatch("[0-9a-f]{40}", sha):
                raise ValueError("Invalid Stack commit")
            run("git", "-C", THEME, "checkout", "--detach", sha)
        else:
            key = "HUGO_VERSION" if name == "Hugo" else "SASS_VERSION"
            pins = pins.replace(f"{key}={old}", f"{key}={tag.removeprefix('v')}")
        lines.append(f"| {name} | {old} | [{tag}](https://github.com/{REPOS[name]}/releases/tag/{tag}) |")
    PINS.write_text(pins)
    return "\n".join(lines)


if __name__ == "__main__":
    current = installed()
    if "TESTED_PLAN" in os.environ:
        plan = json.loads(os.environ["TESTED_PLAN"])
        body = apply(current, plan)
        Path(os.environ["RUNNER_TEMP"], "updates.md").write_text(body + "\n", encoding="utf-8")
    else:
        plan = resolve(current, os.environ["COMPONENT"])
        summary = apply(current, plan) if plan else "所选组件无需升级。"
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            print(summary, file=f)
        if plan:
            with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                print("plan=" + json.dumps(plan), file=f)
