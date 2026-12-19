import importlib.util
import os
import struct
import tempfile
import unittest
import zlib
from html.parser import HTMLParser
from pathlib import Path
from unittest import mock

SPEC = importlib.util.spec_from_file_location('site_build', Path(__file__).resolve().parents[1] / 'scripts/build.py')
build = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build)


def write_minimal_png(path, width, height):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    raw = b''.join(b'\x00' + b'\x00' * (width * 3) for _ in range(height))
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')
    path.write_bytes(data)


class Elements(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.elements = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class ImageTests(unittest.TestCase):
    def test_image_keeps_path_alt_and_intrinsic_size(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'figure.png'
            write_minimal_png(path, 200, 80)
            markup = build.image_html(path, 'assets/chapter-04/a&b.png', 'A "quoted" <figure>', eager=True)
        img = dict(Elements(markup).elements)['img']
        self.assertEqual(img['src'], 'assets/chapter-04/a&b.png')
        self.assertEqual(img['alt'], 'A "quoted" <figure>')
        self.assertEqual((img['width'], img['height']), ('200', '80'))
        self.assertEqual(img['loading'], 'eager')

    def test_later_images_are_deferred(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'figure.png'
            write_minimal_png(path, 300, 100)
            img = dict(Elements(build.image_html(path, 'figure.png', '')).elements)['img']
        self.assertEqual(img['loading'], 'lazy')
        self.assertEqual(img['decoding'], 'async')


class CatalogTests(unittest.TestCase):
    def test_sidebar_covers_all_58_chapters_in_book_order(self):
        sections = build.sidebar_sections(build.ROOT / 'README.md')
        self.assertEqual(len(sections), 7)
        all_paths = [p for sec in sections for p in sec['paths']]
        self.assertEqual(len(all_paths), 58)
        self.assertEqual(all_paths[0], (build.ROOT / '前言/chapter.md').resolve())
        self.assertEqual(all_paths[-1], (build.ROOT / '附录G-实验室xv6项目/chapter.md').resolve())

    def test_strip_pdf_from_guide_removes_pdf_column_and_toc_row(self):
        sample = (
            '| 章节 | Markdown 正文 | 原版 PDF |\n'
            '| --- | --- | :---: |\n'
            '| 前言 | [前言](前言/chapter.md) | [preface.pdf](pdf/preface.pdf) |\n'
            '| 目录 | — | [toc.pdf](pdf/toc.pdf) |\n'
            '| 第 1 章 | [关于本书的对话](第01章-关于本书的对话/chapter.md) | [01.pdf](pdf/01.pdf) |\n'
        )
        cleaned = build.strip_pdf_from_guide(sample)
        self.assertNotIn('pdf/', cleaned)
        self.assertNotIn('原版 PDF', cleaned)
        self.assertNotIn('toc.pdf', cleaned)
        self.assertIn('[前言](前言/chapter.md)', cleaned)
        self.assertIn('[关于本书的对话](第01章-关于本书的对话/chapter.md)', cleaned)


class SiteUrlTests(unittest.TestCase):
    def test_defaults_to_localhost_when_env_absent(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('SITE_URL', None)
            self.assertEqual(build.resolve_site_url(), 'http://localhost/')
            self.assertEqual(build.site_path(build.resolve_site_url()), '/')

    def test_normalizes_root_and_subpath_site_urls(self):
        sub = build.resolve_site_url('https://masttf.github.io/ostep-zh-markdown')
        self.assertEqual(sub, 'https://masttf.github.io/ostep-zh-markdown/')
        self.assertEqual(build.site_path(sub), '/ostep-zh-markdown/')
        custom = build.resolve_site_url('https://ostep.example.com')
        self.assertEqual(custom, 'https://ostep.example.com/')
        self.assertEqual(build.site_path(custom), '/')

    def test_rejects_invalid_site_url(self):
        with self.assertRaises(ValueError):
            build.resolve_site_url('javascript:alert(1)')
        with self.assertRaises(ValueError):
            build.resolve_site_url('/relative-only')

    def test_normalizes_repo_urls(self):
        self.assertEqual(build.normalize_repo_url('Masttf/ostep-zh-markdown'), 'https://github.com/Masttf/ostep-zh-markdown')
        self.assertEqual(build.normalize_repo_url('git@github.com:Masttf/ostep-zh-markdown.git'), 'https://github.com/Masttf/ostep-zh-markdown')
        self.assertEqual(build.normalize_repo_url('https://github.com/Masttf/ostep-zh-markdown.git'), 'https://github.com/Masttf/ostep-zh-markdown')


if __name__ == '__main__':
    unittest.main()
