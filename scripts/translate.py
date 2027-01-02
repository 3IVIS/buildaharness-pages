#!/usr/bin/env python3
"""Builds the translated pages from the English ones.

  python3 scripts/translate.py          write the translated pages and include files
  python3 scripts/translate.py --check  fail if a sentence has no translation or a built file is out of date
  python3 scripts/translate.py --list de   print the sentences that still need a translation, as JSON

The English pages are the source. i18n/<code>.json maps each English sentence (with its inline markup) to the
translation. Standard library only.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = {'de': 'Deutsch', 'es': 'Español', 'fr': 'Français', 'pt': 'Português', 'ru': 'Русский', 'zh': '简体中文', 'ja': '日本語', 'ar': 'العربية'}
RIGHT_TO_LEFT = {'ar'}
PAGES = ['index.html', 'apps.html', 'keys.html', 'safety.html', 'telemetry.html']
INCLUDES = ['header.html', 'footer.html']
SITE = 'https://buildaharness.com'

INLINE = {'a', 'em', 'strong', 'b', 'i', 'code', 'span', 'br', 'small', 'sup', 'sub', 'kbd'}
VOID = {'br', 'img', 'meta', 'link', 'input', 'hr', 'source', 'area', 'wbr', 'col', 'base'}
SKIP = {'script', 'style', 'svg', 'code', 'pre'}
ATTRIBUTES = ('alt', 'aria-label', 'title', 'placeholder', 'data-label')
META = {'description', 'og:title', 'og:description', 'twitter:title', 'twitter:description'}
# names that read the same in every language
SAME = {'Aielia', 'Chat', 'Plan', 'Email', 'GitHub', 'GitHub ↗', 'Impressum'}


class Node:
    def __init__(self, tag, attrs, start, open_end, parent):
        self.tag, self.attrs, self.start, self.open_end, self.parent = tag, dict(attrs), start, open_end, parent
        self.children, self.text, self.end, self.close_start = [], [], None, None


class Tree(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        for line in source.split('\n'):
            self.lines.append(self.lines[-1] + len(line) + 1)
        self.root = Node('#root', [], 0, 0, None)
        self.stack = [self.root]
        self.feed(source)
        self.close()

    def position(self):
        line, column = self.getpos()
        return self.lines[line - 1] + column

    def handle_starttag(self, tag, attrs):
        start = self.position()
        node = Node(tag, attrs, start, start + len(self.get_starttag_text()), self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID and not self.get_starttag_text().endswith('/>'):
            self.stack.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                node = self.stack[i]
                node.close_start = self.position()
                del self.stack[i:]
                return

    def handle_data(self, data):
        if data.strip():
            self.stack[-1].text.append(data)

    def handle_entityref(self, name):
        self.stack[-1].text.append(f'&{name};')

    def handle_charref(self, name):
        self.stack[-1].text.append(f'&#{name};')


def words(text):
    """Whether there is anything to translate: a letter outside template tags."""
    return bool(re.search(r'[^\W\d_]', html.unescape(re.sub(r'\{[%{].*?[%}]\}', '', text))))


def inline_only(node):
    return all(c.tag in INLINE and inline_only(c) for c in node.children)


def has_own_text(node):
    return any(words(t) for t in node.text)


def segments(source):
    """(start, end, english) for every piece to translate: whole inner HTML of a block, or one attribute value."""
    found = []

    def attribute(node, name, value):
        tag = source[node.start:node.open_end]
        m = re.search(r'\s' + re.escape(name) + r'="([^"]*)"', tag)
        if m and words(value):
            found.append((node.start + m.start(1), node.start + m.end(1), m.group(1)))

    def walk(node, translating):
        if node.tag == 'meta' and (node.attrs.get('name') or node.attrs.get('property')) in META:
            attribute(node, 'content', node.attrs.get('content') or '')
        for name in ATTRIBUTES:
            if node.attrs.get(name):
                attribute(node, name, node.attrs[name])
        if node.tag in SKIP and node.tag != 'code':
            return
        if not translating and node.close_start is not None and has_own_text(node) and inline_only(node):
            inner = source[node.open_end:node.close_start]
            found.append((node.open_end, node.close_start, inner.strip()))
            translating = True
        for child in node.children:
            walk(child, translating)

    walk(Tree(source).root, False)
    # an attribute inside a translated block travels with the block's own translation
    blocks = [(s, e) for s, e, _ in found]
    return [f for f in found if not any(s <= f[0] and f[1] <= e and (s, e) != (f[0], f[1]) for s, e in blocks)]


def key(english):
    return re.sub(r'\s+', ' ', english).strip()


def localise_links(page, code):
    """Links to pages that exist in this language point at them; shared files and other pages stay as they are."""
    for name in PAGES:
        path = '/' if name == 'index.html' else '/' + name[:-5]
        page = re.sub(r'href="' + re.escape(path) + r'(#[^"]*)?"', lambda m: f'href="/{code}{path}{m.group(1) or ""}"', page)
    return page


def translate(source, table, code, missing):
    out, last = [], 0
    for start, end, english in sorted(segments(source)):
        k = key(english)
        if k in table:
            replacement = table[k]
        else:
            if k not in SAME:
                missing.add(k)
            replacement = english
        raw = source[start:end]
        lead = raw[:len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        out.append(source[last:start])
        out.append(lead + replacement + trail)
        last = end
    out.append(source[last:])
    page = ''.join(out)
    direction = ' dir="rtl"' if code in RIGHT_TO_LEFT else ''
    page = page.replace('<html lang="en">', f'<html lang="{code}"{direction}>')
    # the structured data describes the English page
    page = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', page, flags=re.S)
    # the structured data describes the English page
    page = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', page, flags=re.S)
    page = re.sub(r'\{% include ([\w-]+\.html) %\}', lambda m: f'{{% include {code}/{m.group(1)} %}}' if m.group(1) in INCLUDES else m.group(0), page)
    return localise_links(page, code)


def own_address(page, name, code):
    """A translated page is the canonical one for its own language."""
    path = '/' if name == 'index.html' else '/' + name[:-5]
    for before in ('<link rel="canonical" href="', '<meta property="og:url" content="'):
        page = page.replace(f'{before}{SITE}{path}"', f'{before}{SITE}/{code}{path}"')
    return page


def built():
    files, missing = {}, {}
    for code in LANGUAGES:
        table = json.loads((ROOT / 'i18n' / f'{code}.json').read_text(encoding='utf-8'))
        missing[code] = set()
        for name in INCLUDES:
            files[ROOT / '_includes' / code / name] = translate((ROOT / '_includes' / name).read_text(encoding='utf-8'), table, code, missing[code])
        for name in PAGES:
            files[ROOT / code / name] = own_address(translate((ROOT / name).read_text(encoding='utf-8'), table, code, missing[code]), name, code)
    return files, missing


def main(argv):
    files, missing = built()
    if argv[:1] == ['--list']:
        print(json.dumps(sorted(missing[argv[1]]), ensure_ascii=False, indent=1))
        return 0
    problems = [f'{code}: no translation for {k[:90]!r}' for code, keys in missing.items() for k in sorted(keys)]
    if argv[:1] == ['--check']:
        problems += [f'{path.relative_to(ROOT)} is out of date: run python3 scripts/translate.py' for path, text in files.items() if not path.exists() or path.read_text(encoding='utf-8') != text]
    else:
        for path, text in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
    for line in problems:
        print(line)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
