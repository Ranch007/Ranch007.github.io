"""Compare two static Hugo builds without loading third-party resources."""
from collections import Counter
from difflib import unified_diff
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote, urlsplit

from bs4 import BeautifulSoup
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


def normalize(text):
    text = re.sub(r"\.[0-9a-f]{32,128}(?=\.(?:css|js)\b)", ".HASH", text)
    return re.sub(r"<lastBuildDate>[^<]*</lastBuildDate>", "<lastBuildDate/>", text)


def file_report(old, new, output):
    def inventory(root):
        result = {}
        for path in sorted(root.rglob("*")):
            if path.is_file():
                name = path.relative_to(root).as_posix()
                key = normalize(name)
                result[key if key not in result else name] = path
        return result

    before, after = inventory(old), inventory(new)
    counts = Counter()
    with (output / "files.diff").open("w", encoding="utf-8") as log:
        for name in sorted(before.keys() | after.keys()):
            a, b = before.get(name), after.get(name)
            ext = Path(name).suffix.lower() or "other"
            if not a or not b:
                status = "新增" if b else "删除"
                print(status, name, file=log)
            else:
                x, y = a.read_bytes(), b.read_bytes()
                if x == y:
                    continue
                if ext in (".html", ".js", ".css", ".json", ".xml", ".txt", ".svg"):
                    left, right = [normalize(data.decode("utf-8", errors="replace")).splitlines(True)
                                   for data in (x, y)]
                    if left == right:
                        continue
                    log.writelines(unified_diff(left, right, name, name, n=2))
                    print(file=log)
                else:
                    print(name, sha256(x).hexdigest(), sha256(y).hexdigest(), file=log)
                status = "修改"
            counts[ext, status] += 1
    report = ["类型 | 升级前 | 升级后 | 新增 | 删除 | 修改", "---|---|---|---|---|---"]
    totals = [Counter(Path(k).suffix.lower() or "other" for k in files) for files in (before, after)]
    for ext in sorted(totals[0].keys() | totals[1].keys()):
        row = [ext, totals[0][ext], totals[1][ext], *(counts[ext, s] for s in ("新增", "删除", "修改"))]
        report.append(" | ".join(map(str, row)))
    (output / "files.md").write_text("\n".join(report), encoding="utf-8")
    return sum(counts.values())


def local(root, url):
    path = (root / unquote(urlsplit(url).path).lstrip("/")).resolve()
    if not path.is_relative_to(root):
        raise ValueError(url)
    return path / "index.html" if path.is_dir() else path


def links(node, selector):
    return {unquote(a["href"]) for a in node.select(selector)}


def inspect(root):
    def html(url):
        return BeautifulSoup(local(root, url).read_text(encoding="utf-8"), "html.parser")

    index = json.loads(local(root, "/search/index.json").read_text(encoding="utf-8"))
    posts = {unquote(item["permalink"]): item["title"] for item in index}
    assert posts and len(posts) == len(index), "搜索索引为空或链接重复"
    archives = html("/archives/")
    assert links(archives, '.archives-group a[href^="/p/"]') == posts.keys(), "归档和搜索索引不一致"
    categories = links(archives, 'main a[href^="/categories/"]')
    assert categories and all(local(root, url).is_file() for url in categories), "分类链接失效"
    visible, tags, toc_posts = set(), Counter(), []
    for url in posts:
        page = html(url)
        assert page.select_one("main .article-content"), url
        cats = links(page, ".article-category a")
        assert all(local(root, cat).is_file() for cat in cats), url
        if "/categories/旧文归档/" not in cats:
            visible.add(url)
            tags.update(links(page, ".article-tags a"))
        toc = page.select("#TableOfContents a[href^='#']")
        if toc:
            toc_posts.append(url)
        for link in toc:
            heading = page.find(id=unquote(link["href"][1:]))
            assert heading and heading.name in ("h2", "h3"), (url, link["href"])
    home = html("/")
    shown = links(home, "main .article-list .article-title a")
    for path in root.glob("page/[0-9]*/index.html"):
        shown.update(links(html("/" + path.relative_to(root).as_posix()), "main .article-list .article-title a"))
    assert shown and shown == visible, "首页分页与非归档文章集合不符"
    cloud = home.select('.tagCloud-tags a[href^="/tags/"]')
    ranks = [tags[unquote(a["href"])] for a in cloud]
    assert ranks == sorted(tags.values(), reverse=True)[:10], "标签云包含旧文标签或排序异常"
    assert toc_posts, "没有找到可验证的文章目录"
    return posts, next((p for p in toc_posts if p in visible), toc_posts[0])


def capture(browser, root, output, pages, errors):
    origin = "https://ranch007.github.io"

    def serve(route):
        url = route.request.url
        if not url.startswith(origin + "/"):
            return route.abort()
        path = local(root, url)
        if path.is_file():
            return route.fulfill(path=path)
        if route.request.resource_type in ("stylesheet", "script", "document"):
            errors.append("404 " + url)
        route.fulfill(status=404)

    for mode, width, scheme in [("desktop", 1440, "light"), ("mobile", 390, "light"), ("dark", 1440, "dark")]:
        context = browser.new_context(viewport={"width": width, "height": 960}, color_scheme=scheme,
                                      timezone_id="Asia/Shanghai", locale="zh-CN", service_workers="block")
        context.route("**/*", serve)
        page = context.new_page()
        page.set_default_timeout(10000)
        page.on("pageerror", lambda exc: errors.append(f"{page.url}: {exc}"))
        for name, url in pages.items():
            page.goto(origin + url)
            if name == "search":
                page.locator(".search-result--list article").first.wait_for()
                page.locator(".search-result--title").evaluate(
                    r"el => el.textContent = el.textContent.replace(/\d+\.\d+(?:e-\d+)?/g, '0.0')")
            page.add_style_tag(content="#timeDate, #times {visibility:hidden!important}")
            page.wait_for_function("s => document.documentElement.dataset.scheme === s", arg=scheme)
            page.evaluate("document.fonts.ready")
            page.evaluate("""async () => {
              const images = [...document.images].filter(i => i.getBoundingClientRect().top < innerHeight)
              await Promise.allSettled(images.map(i => { i.loading = 'eager'; return i.decode() }))
            }""")
            page.screenshot(path=output / f"{mode}-{name}.png", animations="disabled", caret="hide")
        context.close()


def compare(old, new, output):
    output.mkdir(parents=True, exist_ok=True)
    changes = file_report(old, new, output)
    posts, article = inspect(old)
    updated, _ = inspect(new)
    assert posts == updated, "升级前后文章链接或标题变化"
    keyword = re.search(r"[\u4e00-\u9fffA-Za-z0-9]+", posts[article]).group()[:6]
    pages = {"home": "/", "article": article, "archives": "/archives/",
             "categories": "/categories/", "search": "/search/?keyword=" + quote(keyword)}
    errors = {"before": [], "after": []}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv("QA_BROWSER"))
        for label, root in [("before", old), ("after", new)]:
            (output / label).mkdir(exist_ok=True)
            capture(browser, root, output / label, pages, errors[label])
        browser.close()
    (output / "diff").mkdir(exist_ok=True)
    changed = 0
    rows = ["截图 | 差异像素比例", "---|---"]
    for path in sorted((output / "before").glob("*.png")):
        a, b = [Image.open(output / label / path.name).convert("RGB") for label in ("before", "after")]
        mask = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 12 else 0)
        pixels = mask.histogram()[255]
        changed += bool(pixels)
        rows.append(f"{path.stem} | {pixels / (a.width * a.height):.3%}")
        b.paste("magenta", mask=mask)
        b.save(output / "diff" / path.name)
    (output / "screenshots.md").write_text("\n".join(rows), encoding="utf-8")
    (output / "errors.json").write_text(json.dumps(errors, indent=2), encoding="utf-8")
    if Counter(errors["after"]) - Counter(errors["before"]):
        raise RuntimeError("新增页面脚本异常或资源缺失，详见 errors.json")
    print(f"文章 {len(posts)} 篇，文件差异 {changes} 个，截图差异 {changed}/{len(rows)-2} 组。"
          f"离线浏览器错误 {len(errors['before'])} → {len(errors['after'])} 次，无新增。")


if __name__ == "__main__":
    compare(*(Path(arg).resolve() for arg in sys.argv[1:]))
