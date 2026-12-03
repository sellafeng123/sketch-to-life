#!/usr/bin/env python3
"""Build the Codex install archive and repository snapshot; never publish."""
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills' / 'stella-doodle-transform'
OUT = ROOT / 'artifacts'
VERSION = '1.0.1'
STAMP = (2026, 12, 3, 0, 0, 0)


def public_files(directory):
    return sorted(p for p in directory.rglob('*') if p.is_file()
                  and '__pycache__' not in p.parts
                  and p.suffix != '.pyc' and p.name != '.DS_Store')


def archive(target, files, relative_to, prefix):
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(files):
            entry = zipfile.ZipInfo(prefix + path.relative_to(relative_to).as_posix(), STAMP)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            bundle.writestr(entry, path.read_bytes())
    with zipfile.ZipFile(target) as bundle:
        assert bundle.testzip() is None
    return dict(file=target.name, bytes=target.stat().st_size,
                sha256=hashlib.sha256(target.read_bytes()).hexdigest())


def build():
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(ROOT / 'LICENSE', SKILL / 'LICENSE')
    results = [archive(OUT / f'sketch-to-life-codex-v{VERSION}.zip',
                       public_files(SKILL), SKILL, 'stella-doodle-transform/')]
    sources = [ROOT / name for name in ('README.md', 'LICENSE', '.gitignore', 'requirements-dev.txt')]
    for name in ('.github', 'skills', 'docs', 'examples', 'scripts', 'tests'):
        sources.extend(public_files(ROOT / name))
    results.append(archive(OUT / f'sketch-to-life-source-v{VERSION}.zip', sources, ROOT, 'sketch-to-life/'))
    (OUT / 'packages.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (OUT / 'SHA256SUMS.txt').write_text(''.join(f"{p['sha256']}  {p['file']}\n" for p in results), encoding='utf-8')
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return results


if __name__ == '__main__':
    build()
