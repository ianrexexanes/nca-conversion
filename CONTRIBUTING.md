# Contributing

nca-conversion is a Claude Code plugin: Markdown skills and reference files, plus Python scripts. The scripts use the standard library, and the four browser scripts also need Playwright. Everything here is public, so what you write will be read by strangers.

## Report a problem or suggest something

Use GitHub Issues. There are three forms: a bug report, a feature idea, and "niche not covered" for a kind of business or page the plugin handles badly. Check [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) first, because many reports turn out to be a setup step.

Never paste a client's page text, a private address, an API key or a token into an issue.

## Send a change

1. Fork the repository and make a branch.
2. Make one change per pull request, and say in the description what it does and why.
3. Run the three checks below.
4. Open the pull request.

Clone with the HTTPS address: `git clone https://github.com/ianrexexanes/nca-conversion`.

## The three checks

Run them from the repository root. Python 3.10 or later is enough; the checks need no packages.

```
python3 -m unittest -v scripts.test_repo
python3 scripts/check_privacy.py
python3 scripts/check_frontmatter.py
```

- `scripts.test_repo` runs the repo's own tests. Some tests skip when PyYAML is not installed; the others still check the same files by a plain line scan.
- `scripts/check_privacy.py` scans every tracked file and its file names for home-directory paths, private notes-folder names and email addresses, and exits 0 when it finds none. It reads only files Git tracks, so run `git add` on a new file first. If it flags something, fix the file. Do not add an entry to `scripts/privacy_allowlist.txt` to get past a hit.
- `scripts/check_frontmatter.py` checks that each skill's front matter carries only the keys the Agent Skills spec allows.

The script folders next to each skill hold their own tests, for example `skills/cro/scripts/test_score.py`. Run the ones for the script you changed from the repository root, for example `python3 -m unittest discover -s skills/cro/scripts -p test_score.py`.

## The own-words check

`scripts/check_overlap.py` compares the published text with the videos, saved answers and checklist the playbook was written from. It fails when 8 or more words in a row are the same. Those sources sit in the maintainer's private `.study` folder, which is not in the repository, so contributors cannot run the check and do not need to. If the maintainer's run reports a hit on your change, rewrite that passage in your own words.

## Rules for the text

- Write for a reader who has never met you. Name no client, no colleague, no private folder and no one's home directory. Write home paths as `~/...`.
- Give no email address. Use GitHub Issues.
- Keep claims evidence-bounded. A skill says what a script found, not what the script could not see. When a rule comes from someone else's work, add a row for it in [ATTRIBUTION.md](ATTRIBUTION.md).
- Say what a thing is and what it does. Skip filler and inflated praise.
- A new skill file or reference needs a derivation row in `ATTRIBUTION.md`; the tests fail without it.

## Code of conduct

By taking part you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Licence

Your contribution is licensed under the MIT licence, as in [LICENSE](LICENSE).
