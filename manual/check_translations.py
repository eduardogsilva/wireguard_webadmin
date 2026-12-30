#!/usr/bin/env python3
"""
List manual pages whose translation is missing, outdated or orphaned.

English is the source. Every translated page stores in source_hash the hash of
the English page it was translated from, so a different hash means that the
English page changed afterwards.

Usage: python3 manual/check_translations.py [language ...]
"""
import hashlib
import re
import sys
from pathlib import Path

MANUAL = Path(__file__).resolve().parent
SOURCE = MANUAL / 'en'


def page_hash(path):
    return hashlib.sha256(path.read_text(encoding='utf-8').encode()).hexdigest()[:12]


def stored_hash(path):
    match = re.search(r'^source_hash: (\w+)$', path.read_text(encoding='utf-8'), re.M)
    return match.group(1) if match else None


def check_language(folder, hashes):
    pages = {path.relative_to(folder) for path in folder.rglob('*.md')}
    problems = [('missing', page) for page in hashes if page not in pages]
    problems += [('orphan', page) for page in pages if page not in hashes]
    problems += [
        ('outdated', page) for page in pages
        if page in hashes and stored_hash(folder / page) != hashes[page]
    ]
    return sorted(problems)


def main():
    hashes = {path.relative_to(SOURCE): page_hash(path) for path in SOURCE.rglob('*.md')}
    available = sorted(path.name for path in MANUAL.iterdir() if path.is_dir() and path != SOURCE)
    languages = sys.argv[1:] or available
    failed = False
    for language in languages:
        if language not in available:
            print(f'{language}: folder not found')
            failed = True
            continue
        problems = check_language(MANUAL / language, hashes)
        failed = failed or bool(problems)
        summary = f'{len(problems)} of {len(hashes)} pages need attention' if problems else 'up to date'
        print(f'{language}: {summary}')
        for status, page in problems:
            print(f'  {status:<9} {page}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
