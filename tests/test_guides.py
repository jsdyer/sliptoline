import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build import build
from guides import read, key


class GuideTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        shutil.copytree(ROOT / "web", self.root / "web")
        for filename in ("tool.json", "README.md"):
            shutil.copyfile(ROOT / filename, self.root / filename)
        self.path = self.root / "web/guide.json"
        self.data = read(self.path)

    def test_static_paths(self):
        build(self.root)
        out = self.root / "dist"
        base = 'https://coolcode.ca/sliptoline/'
        sitemap = ET.parse(out / "sitemap.xml")
        urls = [e.text for e in sitemap.findall('.//{*}loc')]
        self.assertEqual(len(set(urls)), len(self.data['forms']) + 3)
        for url in urls:
            self.assertTrue(url.startswith(base))
            page = (out / url[len(base):] / 'index.html').read_text()
            self.assertIn('rel="canonical" href="' + url + '"', page)
            self.assertNotIn('{{', page)
            self.assertIn('application/ld+json', page)
            for value in re.findall('<script type="application/ld\\+json">(.*?)</script>', page, re.S):
                self.assertTrue(json.loads(value))
        for form in self.data['forms']:
            page = (out / 'slips' / form['id'] / 'index.html').read_text()
            for box in form['boxes']:
                self.assertIn('href="../../#'+key(form,box)+'"', page)
                self.assertIn('id="'+key(form,box)+'"', page)
                self.assertIn(self.data['reviewed'],page)
                for source in box['sources']:
                    self.assertIn(self.data['sources'][source]['url'],page)
        page = (out / 'line-43700/index.html').read_text()
        self.assertIn('id="t4fhsa-30"', page)
        self.assertNotIn('id="t4fhsa-22"', page)
        self.assertIn('data-withholding', page)

    def test_invalid_data_blocked(self):
        for kind in ('duplicate', 'external', 'unknown', 'missing-form', 'year'):
            with self.subTest(kind=kind):
                copy = json.loads(json.dumps(self.data))
                boxes = copy['forms'][0]['boxes']
                if kind == 'duplicate':
                    boxes.append(boxes[0])
                if kind == 'external':
                    copy['sources']['t4']['url'] = 'https://www.canada.ca.example.com/'
                if kind == 'unknown':
                    boxes[0]['lines'] = ['99999']
                if kind == 'missing-form':
                    boxes[0]['sources'] = ['t5']
                if kind == 'year':
                    copy['year'] = 2026
                self.path.write_text(json.dumps(copy))
                with self.assertRaises(ValueError):
                    read(self.path)
