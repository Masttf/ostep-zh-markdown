"""Generate a Quarto site from the canonical OSTEP Markdown without editing it."""
import hashlib
import html
import json
import os
import re
import shutil
import struct
import subprocess
import unicodedata
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    from PIL import Image
except ImportError:
    Image = None

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
OUT = HERE / 'build'
DEFAULT_SITE_URL = 'http://localhost/'
FENCE = re.compile(r'^\s*(`{3,}|~{3,})')
LINK = re.compile(r'(!?\[[^\]\n]*\]\()(<[^>]+>|[^)\n]+)(\))')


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
        raise ValueError('unclosed code fence')
    return ''.join(result)


def heading_slug(text):
    text = re.sub(r'<[^>]+>', '', text)
    text = re.sub(r'[`*_~]', '', text).strip().lower()
    chars = []
    for char in text:
        category = unicodedata.category(char)
        if char in (' ', '-') or category[0] in ('L', 'N') or char == '_':
            chars.append(char)
    return ''.join(chars).replace(' ', '-')


def shift_headings(text, amount):
    if amount == 0:
        return text

    def transform(line):
        match = re.match(r'^(#{1,6})(\s+)', line)
        if not match:
            return line
        level = min(6, max(1, len(match.group(1)) + amount))
        return '#' * level + line[len(match.group(1)):]

    return outside_fences(text, transform)


def resolve_site_url(raw=None):
    candidate = (os.environ.get('SITE_URL', '') if raw is None else raw).strip() or DEFAULT_SITE_URL
    parsed = urlsplit(candidate)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc:
        raise ValueError(f'Invalid SITE_URL: {candidate}')
    path = parsed.path if parsed.path.endswith('/') else parsed.path + '/'
    return f'{parsed.scheme}://{parsed.netloc}{path}'


def site_path(site_url):
    path = urlsplit(site_url).path or '/'
    return path if path.endswith('/') else path + '/'


def normalize_repo_url(raw):
    value = (raw or '').strip()
    if not value:
        return None
    ssh = re.match(r'^git@github\.com:([^/]+/[^/]+?)(?:\.git)?$', value)
    if ssh:
        return f'https://github.com/{ssh.group(1)}'
    parsed = urlsplit(value)
    if parsed.scheme in ('http', 'https') and parsed.netloc:
        path = re.sub(r'\.git$', '', parsed.path).rstrip('/')
        return f'{parsed.scheme}://{parsed.netloc}{path}'
    if re.match(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$', value):
        return f'https://github.com/{value}'
    return None


def resolve_repo_url(raw=None):
    if raw is not None:
        return normalize_repo_url(raw)
    for key in ('REPO_URL', 'GITHUB_REPOSITORY'):
        url = normalize_repo_url(os.environ.get(key, ''))
        if url:
            return url
    try:
        proc = subprocess.run(
            ['git', '-C', str(ROOT), 'remote', 'get-url', 'origin'],
            capture_output=True, text=True, check=False, timeout=3,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode == 0:
        return normalize_repo_url(proc.stdout)
    return None


def title(path):
    match = re.search(r'^#{1,6}\s+(.+)$', path.read_text(encoding='utf-8-sig'), re.M)
    if not match:
        raise ValueError(f'Missing title: {path}')
    return match[1].strip()


def image_size(path):
    if Image is not None:
        with Image.open(path) as image:
            return image.size
    data = path.read_bytes()
    if data[:8] == b'\x89PNG\r\n\x1a\n' and len(data) >= 24:
        return struct.unpack('>II', data[16:24])
    if data[:6] in (b'GIF87a', b'GIF89a') and len(data) >= 10:
        return struct.unpack('<HH', data[6:10])
    if data[:2] == b'\xff\xd8':
        idx = 2
        while idx < len(data) - 9:
            if data[idx] != 0xff:
                idx += 1
                continue
            marker = data[idx + 1]
            if marker in (0xc0, 0xc1, 0xc2):
                height, width = struct.unpack('>HH', data[idx + 5:idx + 9])
                return width, height
            if marker in (0xd8, 0xd9, 0x01) or 0xd0 <= marker <= 0xd7:
                idx += 2
            else:
                length = struct.unpack('>H', data[idx + 2:idx + 4])[0]
                idx += 2 + length
    raise ValueError(f'Unable to determine image size without Pillow: {path}')


def image_html(path, url, alt, eager=False):
    width, height = image_size(path)
    return (
        f'<img class="reader-figure" src="{html.escape(url, quote=True)}" '
        f'alt="{html.escape(alt, quote=True)}" width="{width}" height="{height}" '
        f'loading="{"eager" if eager else "lazy"}" decoding="async">'
    )


def chapter_slug(directory):
    name = directory.name
    if name == '前言':
        return 'preface'
    chapter_match = re.match(r'^第(\d+)章-', name)
    if chapter_match:
        return f'chapter-{int(chapter_match.group(1)):02d}'
    appendix_match = re.match(r'^附录([A-Za-z])-', name)
    if appendix_match:
        return f'appendix-{appendix_match.group(1).lower()}'
    raise ValueError(f'Unrecognized chapter directory: {name}')


def sidebar_sections(readme_path):
    text = readme_path.read_text(encoding='utf-8-sig')
    catalog = re.search(r'^## 全书阅读目录\s*$\n(?P<body>.*?)(?=^##\s|\Z)', text, flags=re.M | re.S)
    if not catalog:
        raise ValueError(f'Missing book catalog section in {readme_path}')
    sections = []
    current = None
    seen = set()
    for line in catalog.group('body').splitlines():
        heading = re.match(r'^###\s+(.+?)\s*$', line)
        if heading:
            current = {'section': heading.group(1), 'paths': []}
            sections.append(current)
            continue
        if current is None or not line.lstrip().startswith('|'):
            continue
        for match in LINK.finditer(line):
            raw = match.group(2).strip('<>')
            parsed = urlsplit(raw)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = (readme_path.parent / unquote(parsed.path)).resolve()
            if target.suffix == '.md' and target.is_file() and target not in seen:
                seen.add(target)
                current['paths'].append(target)
    return [sec for sec in sections if sec['paths']]


def strip_pdf_from_guide(text):
    """Remove PDF columns and PDF-only rows from the generated guide page."""
    output = []
    in_pdf_table = False
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith('|') and stripped.endswith('|'):
            cells = [c.strip() for c in stripped.strip('|').split('|')]
            if len(cells) == 3 and cells[2] == '原版 PDF':
                in_pdf_table = True
            if in_pdf_table and len(cells) == 3:
                if cells[1] == '—' and '.pdf)' in cells[2]:
                    continue
                newline = '\n' if line.endswith('\n') else ''
                output.append(f'| {cells[0]} | {cells[1]} |{newline}')
                continue
        else:
            in_pdf_table = False
        output.append(line)
    return ''.join(output)


def generate():
    dirs = [ROOT / '前言', *sorted(ROOT.glob('第*章-*')), *sorted(ROOT.glob('附录*'))]
    chapter_files = [d / 'chapter.md' for d in dirs]
    readme_path = ROOT / 'README.md'
    sources = [readme_path, *chapter_files]
    pdf_root = (ROOT / 'pdf').resolve()

    mapping = {}
    slug_by_dir = {}
    for p in sources:
        resolved = p.resolve()
        if p == readme_path:
            mapping[resolved] = Path('guide.qmd')
        else:
            slug = chapter_slug(p.parent)
            slug_by_dir[p.parent.resolve()] = slug
            mapping[resolved] = Path('index.qmd') if slug == 'preface' else Path(f'{slug}.qmd')

    if OUT.exists():
        if OUT.resolve().parent != HERE:
            raise ValueError('Unexpected output directory')
        shutil.rmtree(OUT)
    OUT.mkdir()

    assets = {}
    manifest = []
    for source, dest in mapping.items():
        text = source.read_text(encoding='utf-8-sig')
        if source == readme_path.resolve():
            text = strip_pdf_from_guide(text)
        seen = {}
        image_count = 0

        def transform(line):
            def link(match):
                nonlocal image_count
                raw = match[2].strip('<>')
                u = urlsplit(raw)
                if u.scheme or u.netloc or not u.path:
                    return match[0]
                resolved = (source.parent / unquote(u.path)).resolve()
                resolved.relative_to(ROOT)
                is_image = match[1].startswith('!')
                if resolved.is_relative_to(pdf_root) or resolved.suffix.lower() == '.pdf':
                    if is_image:
                        raise ValueError(f'PDF image reference not allowed: {source}: {raw}')
                    return match[1][1:-2]
                if resolved in mapping:
                    target = mapping[resolved]
                elif resolved.is_file():
                    if resolved.suffix.lower() == '.md':
                        return match[1][1:-2]
                    parent_slug = slug_by_dir.get(resolved.parent.parent)
                    if parent_slug and resolved.parent.name == 'assets':
                        target = Path('assets') / parent_slug / resolved.name
                    else:
                        target = Path('assets') / resolved.relative_to(ROOT)
                    assets[resolved] = target
                else:
                    raise ValueError(f'Unresolved link {source}: {raw}')
                url = Path(os.path.relpath(target, dest.parent)).as_posix()
                if u.fragment:
                    url += '#' + unquote(u.fragment)
                if is_image:
                    # Raw images preserve alt text without Quarto inventing captions.
                    alt = match[1][2:-2]
                    markup = image_html(resolved, url, alt, eager=image_count == 0)
                    image_count += 1
                    return markup
                return match[1] + '<' + url + '>' + match[3]

            line = LINK.sub(link, line)
            h = re.match(r'^(#{1,6})\s+(.+?)\s*$', line)
            if h:
                slug = heading_slug(h[2])
                count = seen.get(slug, 0)
                seen[slug] = count + 1
                ident = slug if count == 0 else f'{slug}-{count}'
                line = f'{h[1]} {h[2]} {{#{ident}}}\n'
            return line

        first_heading = re.search(r'^(#{1,6})\s+', text, re.M)
        if not first_heading:
            raise ValueError(f'Missing heading: {source}')
        text = shift_headings(text, 1 - len(first_heading[1]))
        body = outside_fences(text, transform)
        meta = {'title': title(source), 'execute': {'enabled': False}}
        if source == readme_path.resolve():
            meta['search'] = False
            meta['page-navigation'] = False
        page = OUT / dest
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text('---\n' + json.dumps(meta, ensure_ascii=False) + '\n---\n\n' + body, encoding='utf-8')
        manifest.append({
            'source': source.relative_to(ROOT).as_posix(),
            'page': dest.as_posix(),
            'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        })

    for source, dest in assets.items():
        (OUT / dest).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, OUT / dest)

    sections = sidebar_sections(readme_path)
    listed = {p for sec in sections for p in sec['paths']}
    expected = {p.resolve() for p in chapter_files}
    if listed != expected:
        missing = sorted(p.relative_to(ROOT).as_posix() for p in expected - listed)
        extra = sorted(p.relative_to(ROOT).as_posix() for p in listed - expected)
        raise ValueError(f'Sidebar catalog mismatch: missing={missing}, extra={extra}')

    contents = [
        {
            'section': sec['section'],
            'contents': [{'href': mapping[p].as_posix(), 'text': title(p)} for p in sec['paths']],
        }
        for sec in sections
    ]

    site_url = resolve_site_url()
    repo_url = resolve_repo_url()
    navbar = {
        'title': 'OSTEP 中文阅读',
        'left': [
            {'text': '正文', 'href': 'index.qmd'},
            {'text': '目录与说明', 'href': 'guide.qmd'},
        ],
    }
    footer = {'left': '操作系统导论 · Operating Systems: Three Easy Pieces'}
    if repo_url:
        navbar['right'] = [{'icon': 'github', 'href': repo_url, 'aria-label': 'GitHub 仓库'}]
        footer['right'] = [{'text': 'GitHub', 'href': repo_url}]

    config = {
        'project': {'type': 'website', 'output-dir': '_site', 'resources': ['assets/**', 'reader.js']},
        'lang': 'zh',
        'from': 'markdown-smart-implicit_figures',
        'execute': {'enabled': False},
        'website': {
            'title': 'OSTEP 中文阅读',
            'site-url': site_url,
            'page-navigation': True,
            'search': {'location': 'navbar', 'type': 'overlay'},
            'navbar': navbar,
            'sidebar': {'style': 'docked', 'collapse-level': 1, 'contents': contents},
            'page-footer': footer,
        },
        'format': {
            'html': {
                'theme': {'light': ['cosmo', 'local-fonts.scss'], 'dark': ['darkly', 'local-fonts.scss']},
                'grid': {'sidebar-width': '260px', 'body-width': '860px', 'margin-width': '200px', 'gutter-width': '1.5rem'},
                'css': 'styles.css',
                'include-after-body': 'reader.html',
                'toc': True,
                'toc-title': '本页目录',
                'toc-depth': 3,
                'number-sections': False,
                'code-copy': True,
                'code-overflow': 'scroll',
                'anchor-sections': True,
                'smooth-scroll': False,
                'link-external-newwindow': False,
            }
        },
    }
    (OUT / '_quarto.yml').write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    shutil.copy2(HERE / 'styles/reader.css', OUT / 'styles.css')
    shutil.copy2(HERE / 'styles/local-fonts.scss', OUT / 'local-fonts.scss')
    shutil.copy2(HERE / 'scripts/reader.js', OUT / 'reader.js')
    # Quarto rewrites root-relative /reader.js to a page-relative ./reader.js path,
    # which works on both custom root domains and GitHub Pages subpaths.
    (OUT / 'reader.html').write_text('<script src="/reader.js" defer></script>\n', encoding='utf-8')
    (OUT / 'manifest.json').write_text(
        json.dumps(
            {
                'pages': manifest,
                'assets': {p.relative_to(ROOT).as_posix(): v.as_posix() for p, v in assets.items()},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding='utf-8',
    )
    print(f'Generated {len(mapping)} pages and copied {len(assets)} assets (PDF excluded); book sources unchanged.')


if __name__ == '__main__':
    generate()
