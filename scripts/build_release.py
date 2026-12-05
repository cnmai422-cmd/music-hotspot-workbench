#!/usr/bin/env python3
"""Build portable Codex and WorkBuddy skill archives from the maintained source."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.0.0'
WORKBUDDY_FRONTMATTER = '''---
name: cnmai422-music-radar-dabingdexiaowu
display_name: 音乐热点日报工作台 · 大冰的小屋
display_name_en: Music Hotspot Workbench · Dabingdexiaowu
description: 为音乐创作者更新歌曲、音乐话题与可复拍视频的三栏日报，核对来源、试听和互动，生成按日期归档的可交互工作台。
description_zh: "我把歌曲、音乐话题和可复拍视频放进同一个工作台，按日期积累，能查榜单、看依据、预览原视频。#大冰的小屋#"
description_en: "A music creator's daily workspace for song charts, music topics and reproducible videos, with dated archives and source verification. #大冰的小屋#"
examples_zh:
  - "更新今天的音乐热点日报，歌曲、话题、视频都要覆盖，话题和视频只看音乐相关。"
  - "打开本期更多音乐榜单，查看飙升歌和它们的来源依据。"
  - "把工作台改为统一冷灰色，保留历史日报和三栏内容。"
examples_en:
  - "Update today's music dashboard with songs, music topics and reproducible music videos."
  - "Show more captured song charts and their source evidence."
  - "Restyle the dashboard while preserving the archived reports."
version: 1.0.0
author: 大冰的小屋
---
'''

def build():
    release = ROOT / 'release'
    release.mkdir(exist_ok=True)
    body = re.sub(r'\A---\n.*?\n---\n', '', (ROOT / 'SKILL.md').read_text(), count=1, flags=re.S)
    intro = (ROOT / 'docs/WorkBuddy-市场简介.txt').read_text()
    wb_frontmatter = re.sub(r'^description_zh:.*$', lambda _: 'description_zh: |\n' + '\n'.join('  ' + line for line in intro.splitlines()), WORKBUDDY_FRONTMATTER, flags=re.M)
    files = [ROOT / 'SKILL.md']
    for folder in ('scripts', 'references', 'templates'):
        files += sorted(p for p in (ROOT / folder).rglob('*') if p.is_file() and p.suffix != '.pyc' and '__pycache__' not in p.parts and p.name != 'build_release.py')
    for target in ('codex', 'workbuddy'):
        archive = release / f'music-hotspot-workbench-{target}-v{VERSION}.zip'
        chosen = files + ([ROOT / 'agents/openai.yaml'] if target == 'codex' else [])
        with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=9) as z:
            for file in chosen:
                rel = file.relative_to(ROOT)
                content = wb_frontmatter + body if target == 'workbuddy' and rel.as_posix() == 'SKILL.md' else file.read_bytes()
                z.writestr(('cnmai422-music-radar-dabingdexiaowu/' if target == 'workbuddy' else 'music-hotspot-workbench/') + rel.as_posix(), content)
        with ZipFile(archive) as z:
            assert z.testzip() is None
            assert len(z.namelist()) == len(set(z.namelist()))
        print(f'{archive.name}: {archive.stat().st_size:,} bytes, {len(chosen)} files')

if __name__ == '__main__':
    build()
