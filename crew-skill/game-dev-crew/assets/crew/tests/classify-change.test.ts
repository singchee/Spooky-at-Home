import { describe, expect, it } from 'vitest';
import { classify, GAME_LOGIC_DIRS, type ChangeFacts } from '../tools/classify-change';

// These tests use neutral paths, so they hold whatever this repo's layout is. ADAPT: add a test per rule you add.
const base: ChangeFacts = {
  branch: 'fix/some-bug', files: [{ status: 'M', path: 'src/thing.ts' }],
  depsBase: { somelib: '1.2.0' }, depsHead: { somelib: '1.2.0' },
  testCountBase: 10, testCountHead: 11, addedLines: [{ path: 'src/thing.ts', text: 'const x = 1;' }],
};
const run = (over: Partial<ChangeFacts>) => classify({ ...base, ...over }).cls;
const add = (path: string, text: string) => ({ addedLines: [{ path, text }] });

describe('classify', () => {
  it('a bug fix with a new test is class A', () => expect(run({})).toBe('A'));
  it('a new feature is class B', () => expect(run({ branch: 'feat/new-mode' })).toBe('B'));
  it('touching the crew rules is class C', () => {
    expect(run({ files: [{ status: 'M', path: '.claude/skills/build/SKILL.md' }] })).toBe('C');
    expect(run({ files: [{ status: 'M', path: 'docs/AUTONOMY.md' }] })).toBe('C');
  });
  it('fewer tests, skipped tests or deleted test files are class C', () => {
    expect(run({ testCountHead: 9 })).toBe('C');
    expect(run(add('tests/foo.test.ts', 'it.skip("flaky", () => {})'))).toBe('C');
    expect(run({ files: [{ status: 'D', path: 'tests/old.test.ts' }] })).toBe('C');
  });
  it('dependency patch bump is B, new dependency or major bump is C', () => {
    expect(run({ depsHead: { somelib: '1.2.1' } })).toBe('B');
    expect(run({ depsHead: { somelib: '2.0.0' } })).toBe('C');
    expect(run({ depsHead: { somelib: '1.2.0', other: '4.0.0' } })).toBe('C');
  });
  it('a new external host is C; namespace URLs, docs and the lockfile are fine', () => {
    expect(run(add('src/net.ts', 'fetch("https://tracker.example.com/x")'))).toBe('C');
    expect(run(add('src/ui/hud.ts', "const NS = 'http://www.w3.org/2000/svg';"))).toBe('A');
    expect(run(add('docs/notes.md', 'see https://example.org'))).toBe('A');
    expect(run(add('package-lock.json', '"resolved": "https://registry.npmjs.org/x"'))).toBe('A');
  });
  it('possible secrets are C', () => {
    expect(run(add('src/cfg.ts', 'const apiKey = "sk-abcdef1234567890"'))).toBe('C');
    expect(run(add('docs/setup.md', 'token: "abcdefgh12345678"'))).toBe('C');
  });
  it('Math.random in game logic is at least B (when GAME_LOGIC_DIRS is set)', () => {
    if (GAME_LOGIC_DIRS.length === 0) {
      expect(classify({ ...base }).reasons.join(' ')).toMatch(/determinism rule is off/);
      return;
    }
    expect(run(add(`${GAME_LOGIC_DIRS[0]}x.ts`, 'const r = Math.random();'))).toBe('B');
  });
  it('touching private data is C', () => {
    expect(run({ files: [{ status: 'A', path: 'private/home.json' }] })).toBe('C');
  });
  it('changing the classifier or its tests is C', () => {
    expect(run({ files: [{ status: 'M', path: 'tests/classify-change.test.ts' }] })).toBe('C');
  });
  it('docs-only changes are A', () => {
    expect(run({ branch: 'docs/typo', files: [{ status: 'M', path: 'README.md' }] })).toBe('A');
  });
});
