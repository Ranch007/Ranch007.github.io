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


def report():
    deploy = Path(".github/workflows/deploy.yaml").read_text(encoding="utf-8")

    def pin(key):
        value, = re.findall(rf"""^\s*{key}:\s*["']?([\w.+-]+)""", deploy, re.M)
        return value

    stack = run("git", "-C", "themes/hugo-theme-stack", "describe", "--tags", "--exact-match")
    rows = []
    pending = False
    for name, repo, current in [
        ("Hugo", "gohugoio/hugo", pin("hugo-version")),
        ("Stack", "CaiJimmy/hugo-theme-stack", stack),
        ("Dart Sass", "sass/dart-sass", pin("SASS_VERSION")),
    ]:
        latest = json.loads(run("gh", "api", f"repos/{repo}/releases/latest"))
        tag = latest["tag_name"]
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
