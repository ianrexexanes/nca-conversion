# Golden files from 0.4.1

These files were made from the `nca-conversion--v0.4.1` tag (commit `3721656`, checked out
read-only as a baseline worktree) and are never regenerated from a newer tree. They pin what 0.4.1
produced, so a 0.5.0 change that moves any of them shows up as a failing comparison.

| File | How it was made |
| --- | --- |
| `planted.page_facts.json` | From the 0.4.1 root: `python3 -I skills/conversion-page-audit/scripts/page_facts.py evals/manual/fixtures/planted.html --out a.json`, then the same command again to `b.json`, then `cmp a.json b.json` (no difference in any byte); `a.json` is the copy kept. The script is deterministic on a saved file, and no key is ignored when comparing. |
| `score-audit-after.json`, `score-audit-before.json`, `score-audit-old-a.json`, `score-audit-old-b.json`, `score-audit-search.json` | From the 0.4.1 root: `python3 -I skills/cro/scripts/score.py skills/cro/scripts/fixtures/<dir>/score.json --json`, standard output saved unchanged, one file per `<dir>` in `audit-after`, `audit-before`, `audit-old-a`, `audit-old-b`, `audit-search`. |
| `score-anchors-0.4.1.md` | A byte-for-byte copy of `skills/cro/references/score-anchors.md` at the 0.4.1 tag. |

An audit of a page with no business model must still produce these same facts, scores and anchor
lines in 0.5.0.
