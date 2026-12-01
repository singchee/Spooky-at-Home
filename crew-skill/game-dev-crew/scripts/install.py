#!/usr/bin/env python3
"""Install the game dev crew into a game repository.

Copies assets/crew/ into the repo, fills {{PLACEHOLDERS}} from an answers file,
never overwrites an existing file, and lists what is left to adapt by hand.

  python3 install.py --repo PATH --answers answers.json [--skip-role ROLE ...] [--dry-run]

answers.json keys (all strings; PILLARS and HARD_RULES may be lists of strings):
  GAME           the game's name
  PITCH          one or two sentences: what the game is
  REPO           owner/name on GitHub
  MAIN_BRANCH    default "main"
  TYPECHECK_CMD  e.g. "npm run typecheck"
  TEST_CMD       e.g. "npm test"
  BUILD_CMD      e.g. "npm run build"
  TONE           e.g. "darkly comic, never cruel"
  PILLARS        3-5 pillars (list -> numbered list)
  HARD_RULES     the rules code must always keep (list -> numbered list)

Optional roles (skip with --skip-role): balance-analyst, content-checker, scout,
audio-director, art-director, story-writer.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CREW = HERE.parent / 'assets' / 'crew'

OPTIONAL = {
    'balance-analyst': ['.claude/agents/balance-analyst.md', '.claude/skills/balance/SKILL.md.tmpl'],
    'content-checker': ['.claude/agents/content-checker.md', '.claude/skills/content-check/SKILL.md.tmpl'],
    'scout': ['.claude/agents/scout.md', '.claude/skills/scout/SKILL.md.tmpl'],
    'audio-director': ['.claude/agents/audio-director.md', '.claude/skills/sound/SKILL.md.tmpl'],
    'art-director': ['.claude/agents/art-director.md', '.claude/skills/visuals/SKILL.md.tmpl'],
    'story-writer': ['.claude/agents/story-writer.md', '.claude/skills/story/SKILL.md.tmpl'],
}
DEFAULTS = {'MAIN_BRANCH': 'main'}
REQUIRED = ['GAME', 'PITCH', 'REPO', 'TYPECHECK_CMD', 'TEST_CMD', 'BUILD_CMD', 'TONE', 'PILLARS', 'HARD_RULES']
# What each optional role is called elsewhere, so leftovers can be listed after a skip.
ROLE_WORDS = {
    'balance-analyst': ['/balance', 'balance-analyst', 'Balance Analyst', 'G10'],
    'content-checker': ['/content-check', 'content-checker', 'Content Checker', 'G5'],
    'scout': ['/scout', 'Scout'],
    'audio-director': ['/sound', 'audio-director', 'Audio Director'],
    'art-director': ['/visuals', 'art-director', 'Art Director'],
    'story-writer': ['/story', 'story-writer', 'Story Writer'],
}
LISTS = {'PILLARS', 'HARD_RULES'}


def render(value):
    if isinstance(value, list):
        return '\n'.join(f'{i}. {v}' for i, v in enumerate(value, 1))
    return str(value)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--repo', required=True, type=Path)
    ap.add_argument('--answers', required=True, type=Path)
    ap.add_argument('--skip-role', action='append', default=[], choices=sorted(OPTIONAL))
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    repo = a.repo.resolve()
    if not (repo / '.git').exists():
        print(f'{repo} is not a git repository', file=sys.stderr)
        return 2
    answers = {**DEFAULTS, **json.loads(a.answers.read_text())}
    missing_keys = [k for k in REQUIRED if not answers.get(k)]
    if missing_keys:
        print('answers file is missing: ' + ', '.join(missing_keys), file=sys.stderr)
        return 2
    values = {k: render(v) for k, v in answers.items()}

    skip = {p for r in a.skip_role for p in OPTIONAL[r]}
    written, kept, left = [], [], {}
    for src in sorted(CREW.rglob('*')):
        if not src.is_file():
            continue
        rel = src.relative_to(CREW).as_posix()
        if rel in skip:
            continue
        dest_rel = rel[:-len('.tmpl')] if rel.endswith('.tmpl') else rel  # templates can't be named SKILL.md inside a skill
        if rel == 'CLAUDE-crew.md' and not (repo / 'CLAUDE.md').exists():
            dest_rel = 'CLAUDE.md'
        dest = repo / dest_rel
        text = src.read_text()
        if rel == 'CLAUDE-crew.md' and dest_rel == 'CLAUDE.md':
            text = text.split('\n', 2)[2]  # drop the "add this to CLAUDE.md" note
        text = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: values.get(m.group(1), m.group(0)), text)
        if dest.exists():
            kept.append(dest_rel)
            continue
        missing = sorted(set(re.findall(r'\{\{([A-Z_]+)\}\}', text)))
        adapt = text.count('ADAPT')
        if missing or adapt:
            left[dest_rel] = (missing, adapt)
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)
        written.append((dest_rel, text))

    verb = 'Would write' if a.dry_run else 'Wrote'
    print(f'{verb} {len(written)} files.')
    if kept:
        print('\nAlready there, NOT overwritten (merge by hand):')
        for p in kept:
            print(f'  {p}')
    if left:
        print('\nStill to adapt:')
        for p, (missing, adapt) in left.items():
            bits = []
            if missing:
                bits.append('missing answers: ' + ', '.join(missing))
            if adapt:
                bits.append(f'{adapt} ADAPT marker(s)')
            print(f'  {p}: ' + '; '.join(bits))
    if a.skip_role:
        print('\nSkipped roles: ' + ', '.join(a.skip_role) + '. Remove or mark n/a these mentions:')
        for role in a.skip_role:
            for path, text in written:
                for n, line in enumerate(text.splitlines(), 1):
                    if any(w in line for w in ROLE_WORDS[role]):
                        print(f'  {path}:{n}: {line.strip()[:90]}')
    print('\nNext: adapt the markers, add "classify": "node tools/classify-change.ts" to package.json scripts,'
          ' create the GitHub labels needs-you, crew-paused, bug, and open the PR for the owner.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
