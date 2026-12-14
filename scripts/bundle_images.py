"""Archive Pages CMS uploads in Hugo leaf bundles before building the site."""
from pathlib import Path
import re
import shutil
from urllib.parse import unquote

PREFIX = "/cms-uploads/"
IMAGE = re.compile(
    r"""(?P<before>!\[(?:\\.|[^\]\n])*\]\(\s*<?)(?P<url>/cms-uploads/[^>\s)]+)"""
)
COVER = re.compile(r"""^(image:[ \t]*['"]?)(/cms-uploads/[^'"\r\n#]+?)(?=['"]?[ \t]*(?:#.*)?\r?$)""", re.M)
FENCE = re.compile(r"^ {0,3}(~{3,}|`{3,})")


def archive(root):
    inbox = root / "cms-uploads"
    if not inbox.exists():
        return
    if inbox.is_symlink():
        raise ValueError("Invalid upload directory")
    used = set()
    for post in (root / "content/post").rglob("index.md"):
        original = post.read_bytes().decode("utf-8")
        if PREFIX not in original:
            continue
        if post.resolve() != post.absolute():
            raise ValueError(f"Unexpected symlink: {post}")

        def replace(match):
            relative = Path(unquote(match[2][len(PREFIX):]))
            src = inbox / relative
            if (relative.is_absolute() or ".." in relative.parts
                    or src.resolve() != src.absolute()
                    or src.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
                    or not re.fullmatch(r"[\w.-]+", src.name)):
                raise ValueError(f"Invalid upload in {post}: {relative}")
            dest = post.parent / src.name
            if dest.is_symlink():
                raise ValueError(f"Unexpected link: {dest}")
            if src.is_file():
                if dest.exists() and dest.read_bytes() != src.read_bytes():
                    raise FileExistsError(f"Refusing to overwrite {dest}")
                if not dest.exists():
                    shutil.copyfile(src, dest)
                used.add(src)
            elif not dest.is_file():
                raise FileNotFoundError(f"Missing upload in {post}: {relative}")
            return match[1] + src.name

        parts = re.split(r"(?m)^---[ \t]*\r?$", original, maxsplit=2)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError(f"Expected YAML front matter in {post}")
        header = original[:-len(parts[2])] if parts[2] else original
        result = [COVER.sub(replace, header, count=1)]
        fence = None
        for line in parts[2].splitlines(keepends=True):
            marker = FENCE.match(line)
            if fence:
                if line.strip().rstrip(fence[0]) == "" and len(line.strip()) >= len(fence):
                    fence = None
            elif marker:
                fence = marker[1]
            elif not line.startswith(("    ", "\t")):
                spans = re.split(r"(`+[^`]*`+)", line)
                line = "".join(s if i % 2 else IMAGE.sub(replace, s)
                               for i, s in enumerate(spans))
            result.append(line)
        updated = "".join(result)
        if updated != original:
            post.write_bytes(updated.encode("utf-8"))
            print(f"Bundled images in {post}")

    # Copy first so one upload can be used by multiple posts in the same save.
    if used:
        for doc in (root / "content").rglob("*.md"):
            text = unquote(doc.read_bytes().decode("utf-8"))
            if PREFIX in text:
                used = {src for src in used if PREFIX + src.relative_to(inbox).as_posix() not in text}
    for src in used:
        src.unlink()


if __name__ == "__main__":
    archive(Path.cwd())
