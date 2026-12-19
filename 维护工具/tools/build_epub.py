"""Build a clean EPUB 3 edition of OSTEP from the canonical Markdown chapters."""

import argparse
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUTPUT = ROOT / "work" / "ostep-zh.epub"
CSS_PATH = Path(__file__).resolve().parent / "epub.css"

FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
LINK = re.compile(r"(!?\[[^\]\n]*\]\()(<[^>]+>|[^)\n]+)(\))")
FOOTNOTE_DEF = re.compile(r"^\[\^([^\]]+)\]:")
FOOTNOTE_REF = re.compile(r"\[\^([^\]]+)\](?!:)")


def outside_fences(text, transform):
    result = []
    fence = None
    for line in text.splitlines(keepends=True):
        marker = FENCE.match(line)
        if marker:
            if fence is None:
                fence = marker.group(1)
            elif marker.group(1)[0] == fence[0] and len(marker.group(1)) >= len(fence):
                fence = None
            result.append(line)
        else:
            result.append(line if fence else transform(line))
    if fence is not None:
        raise ValueError("Unclosed code fence")
    return "".join(result)


def chapter_slug(directory):
    name = directory.name
    if name == "前言":
        return "preface"
    m = re.match(r"^第(\d+)章-", name)
    if m:
        return f"ch{int(m.group(1)):02d}"
    m = re.match(r"^附录([A-Za-z])-", name)
    if m:
        return f"app{m.group(1).lower()}"
    raise ValueError(f"Unrecognized chapter directory: {name}")


def parse_catalog(readme_path):
    text = readme_path.read_text(encoding="utf-8-sig")
    catalog = re.search(r"^## 全书阅读目录\s*$\n(?P<body>.*?)(?=^##\s|\Z)", text, flags=re.M | re.S)
    if not catalog:
        raise ValueError(f"Missing catalog section in {readme_path}")
    sections = []
    current = None
    seen = set()
    for line in catalog.group("body").splitlines():
        heading = re.match(r"^###\s+(.+?)\s*$", line)
        if heading:
            current = {"title": heading.group(1), "chapters": []}
            sections.append(current)
            continue
        if current is None or not line.lstrip().startswith("|"):
            continue
        for match in LINK.finditer(line):
            raw = match.group(2).strip("<>")
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = (readme_path.parent / unquote(parsed.path)).resolve()
            if target.suffix == ".md" and target.is_file() and target not in seen:
                seen.add(target)
                current["chapters"].append(target)
    return [s for s in sections if s["chapters"]]


def prepare_chapter(path, image_tracker):
    slug = chapter_slug(path.parent)
    text = path.read_text(encoding="utf-8-sig")

    # Strip top and bottom Markdown-only navigation bars.
    lines = text.splitlines(keepends=True)
    while lines and not lines[-1].strip():
        lines.pop()
    if lines and "返回总目录" in lines[-1]:
        lines.pop()
        while lines and not lines[-1].strip():
            lines.pop()
        if lines and lines[-1].strip() == "---":
            lines.pop()
    text = "".join(lines) + "\n"

    text = re.sub(r"^\[返回总目录\]\([^\n]+\n+", "", text, count=1, flags=re.M)
    # Strip per-chapter TOC list (EPUB provides its own native TOC).
    text = re.sub(
        r"^## 本章目录\s*\n+(?:(?:\s*-\s+\[[^\n]+\]\(#[^\n]+\)\s*\n)+)\n*",
        "",
        text,
        count=1,
        flags=re.M,
    )

    def transform(line):
        # Shift heading levels by +1 so Part=H1, Chapter=H2, Section=H3.
        h = re.match(r"^(#{1,6})(\s+)", line)
        if h:
            level = min(6, len(h.group(1)) + 1)
            line = "#" * level + line[len(h.group(1)):]

        # Namespace footnotes per chapter to avoid collisions across the book.
        line = FOOTNOTE_DEF.sub(rf"[^{slug}-\1]:", line)
        line = FOOTNOTE_REF.sub(rf"[^{slug}-\1]", line)

        # Rewrite relative image paths to repo-root-relative paths.
        def rewrite_link(match):
            if not match.group(1).startswith("!"):
                return match.group(0)
            raw = match.group(2).strip("<>")
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or not parsed.path:
                return match.group(0)
            resolved = (path.parent / unquote(parsed.path)).resolve()
            if not resolved.is_file():
                raise ValueError(f"Missing image in {path}: {raw}")
            rel = resolved.relative_to(ROOT).as_posix()
            image_tracker.add(resolved)
            return match.group(1) + rel + match.group(3)

        line = LINK.sub(rewrite_link, line)
        return line

    return outside_fences(text, transform).strip() + "\n"


def verify_epub(epub_path, expected_images):
    with zipfile.ZipFile(epub_path, "r") as zf:
        names = zf.namelist()
        if "mimetype" not in names:
            raise ValueError("Invalid EPUB: missing mimetype")
        pdfs = [n for n in names if n.lower().endswith(".pdf")]
        if pdfs:
            raise ValueError(f"Unexpected PDF inside EPUB: {pdfs}")
        media = [n for n in names if n.startswith("EPUB/media/") and n.lower().endswith(".png")]
        chapters = [n for n in names if n.startswith("EPUB/text/ch") and n.endswith(".xhtml")]
        if len(media) != len(expected_images):
            raise ValueError(f"Image count mismatch in EPUB: expected {len(expected_images)}, found {len(media)}")
        return len(chapters), len(media)


def build(output_path):
    if shutil.which("pandoc") is None:
        raise SystemExit("Error: pandoc is required to build the EPUB (install via `brew install pandoc`).")

    sections = parse_catalog(ROOT / "README.md")
    expected_chapters = [
        p.resolve()
        for d in [ROOT / "前言", *sorted(ROOT.glob("第*章-*")), *sorted(ROOT.glob("附录*"))]
        for p in [d / "chapter.md"]
    ]
    listed = [p for sec in sections for p in sec["chapters"]]
    if set(listed) != set(expected_chapters):
        raise ValueError("Catalog chapter set does not match repository chapters")

    images = set()
    parts = []
    for sec in sections:
        parts.append(f"# {sec['title']}\n")
        for chapter in sec["chapters"]:
            parts.append(prepare_chapter(chapter, images))

    combined = "\n\n".join(parts)
    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        src = Path(tmpdir) / "ostep-zh.md"
        src.write_text(combined, encoding="utf-8")
        cmd = [
            "pandoc",
            str(src),
            "--from=markdown+tex_math_dollars+footnotes+pipe_tables+fenced_code_blocks+strikeout-implicit_figures",
            "--to=epub3",
            f"--output={output_path}",
            "--toc",
            "--toc-depth=3",
            "--split-level=2",
            "--mathml",
            f"--css={CSS_PATH}",
            f"--resource-path={ROOT}",
            "--metadata", "title=操作系统导论（OSTEP 中文版）",
            "--metadata", "subtitle=Operating Systems: Three Easy Pieces",
            "--metadata", "author=Remzi H. Arpaci-Dusseau, Andrea C. Arpaci-Dusseau",
            "--metadata", "lang=zh-CN",
            "--metadata", "rights=原书版权归原作者与人民邮电出版社所有，本电子书仅用于个人学习与阅读",
        ]
        subprocess.run(cmd, check=True)

    xhtml_count, media_count = verify_epub(output_path, images)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(
        f"Built {output_path} ({size_mb:.2f} MB): "
        f"{len(listed)} chapters across {len(sections)} parts, "
        f"{xhtml_count} EPUB sections, {media_count} embedded PNG images, 0 PDFs."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    build(args.output)
