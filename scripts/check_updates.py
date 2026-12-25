"""Compare pinned blog dependencies with GitHub releases. Read-only unless run by Actions."""
import json
import os
from pathlib import Path
import re
import subprocess

MARKER = "<!-- ranch-blog-update-reminder -->"
TITLE = "博客依赖更新提醒"


def run(*args):
    return subprocess.check_output(args, encoding="utf-8").strip()


def version(tag):
    if not re.fullmatch(r"v?\d+\.\d+\.\d+", tag):
        raise ValueError(f"Expected stable version, got {tag!r}")
    return tuple(map(int, tag.removeprefix("v").split(".")))


PINS = Path(".github/blog-versions.env")
REPOS = {"Hugo": "gohugoio/hugo", "Stack": "CaiJimmy/hugo-theme-stack", "Dart Sass": "sass/dart-sass"}


def installed():
    pins = dict(line.split("=", 1) for line in PINS.read_text().splitlines())
    stack = run("git", "-C", "themes/hugo-theme-stack", "describe", "--tags", "--exact-match")
    return {"Hugo": pins["HUGO_VERSION"], "Stack": stack, "Dart Sass": pins["SASS_VERSION"]}


def latest_tag(repo):
    return json.loads(run("gh", "api", f"repos/{repo}/releases/latest"))["tag_name"]


def report():
    rows = []
    pending = False
    for name, current in installed().items():
        repo = REPOS[name]
        tag = latest_tag(repo)
        newer = version(tag) > version(current)
        pending |= newer
        status = "有更新" if newer else "无需升级"
        rows.append(f"| {name} | {current} | [{tag}](https://github.com/{repo}/releases/tag/{tag}) | {status} |")
    header = "组件 | 当前版本 | 最新稳定版 | 状态\n--- | --- | --- | ---"
    return pending, "\n".join([MARKER, "", header, *rows, "", "点击版本查看发布说明。此检查不会自动升级或部署。"])


def sync(repo, pending, body):
    endpoint = f"repos/{repo}/issues"
    pages = json.loads(run("gh", "api", endpoint + "?state=open&creator=github-actions%5Bbot%5D&per_page=100",
                           "--paginate", "--slurp"))
    issue = next((i for page in pages for i in page if "pull_request" not in i
                  and i["user"]["login"] == "github-actions[bot]"
                  and (i["body"] or "").startswith(MARKER)), None)
    if issue is None:
        if pending:
            run("gh", "api", endpoint, "-X", "POST", "-f", f"title={TITLE}", "-f", f"body={body}")
    elif not pending or issue["body"] != body:
        state = "open" if pending else "closed"
        run("gh", "api", f"{endpoint}/{issue['number']}", "-X", "PATCH",
            "-f", f"body={body}", "-f", f"state={state}")


if __name__ == "__main__":
    pending, body = report()
    print(body)
    if os.getenv("GITHUB_ACTIONS") == "true":
        sync(os.environ["GITHUB_REPOSITORY"], pending, body)
