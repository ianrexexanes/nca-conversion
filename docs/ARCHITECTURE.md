# Architecture of nca-conversion

This page describes how the plugin is built, as it stands on the 0.5.0 branch (unreleased; the plugin manifest still reads 0.4.1). For commands see [COMMANDS.md](COMMANDS.md). For install steps see [INSTALLATION.md](INSTALLATION.md).

## The pieces

| Piece | What it is | Where |
| --- | --- | --- |
| Skills | Markdown files with front matter. Claude reads them; nothing in them runs by itself. | `skills/<name>/SKILL.md` |
| References | Markdown files a skill points to for one procedure or one body of rules. | `skills/<name>/references/` |
| Scripts | Python scripts that do the checks a model should not do by feel: counting, scoring, rendering. | `skills/cro/scripts/`, `skills/conversion-page-audit/scripts/` |
| Repo checks | Scripts that guard the repository itself. | `scripts/` |
| Evals | Hand-run checklists and the 0.5.0 eval cases with golden files. | `evals/` |

The plugin manifest is `.claude-plugin/plugin.json`, and `.claude-plugin/marketplace.json` lists it for the plugin marketplace.

## Skills and the front door

There are eight skills. Seven do one job each: `audience-research`, `offer-architect`, `conversion-page-build`, `conversion-page-audit`, `copy-sweeps`, `hook-lab` and `design-handoff`. The eighth, `cro`, is the front door.

The `cro` skill starts no subagents. It only routes. It reads the first word after `/nca-conversion:cro` and looks it up in its route table (`skills/cro/SKILL.md`). A row sends the request one of three ways:

- to a reference file, which Claude reads and follows (for example `references/audit.md`);
- to another skill of this plugin, with the remaining arguments (`offer`, `sweep`);
- to both: the reference file holds the steps, and the steps say when to invoke the skill (for example `research`, `page`, `hero`, `wireframe`).

With no word, `cro` follows `references/kickoff.md`. With a word that is not in the table, it shows the table.

A reference file for a command holds a numbered procedure. Each one names the scripts to run, the files to write and what to do when a step cannot be done. Skill front matter is limited to the six keys the Agent Skills spec allows (`name`, `description`, `license`, `allowed-tools`, `compatibility`, `metadata`); `scripts/check_frontmatter.py` enforces that.

## Layouts and check sets by business model

The Conversion Brief's section `## Business model and buying path` has one row per page. The skills read that row, and its two values decide which files are loaded.

| Read by | What it reads | Chosen by |
| --- | --- | --- |
| `conversion-page-build` | `references/page-types-<model>.md`, then the entry's buying-path variant | business model, then buying path, then page type; the row's page goal is the main button's aim, and temperature sizes the first ask |
| `conversion-page-audit` | `references/checks-<model>.md` | business model |
| `conversion-page-audit` | the ASK-PATH MISMATCH rule in its `SKILL.md` | buying path |
| `offer-architect` | the row itself | buying path sets the end goal of the offer |

`<model>` is `b2b-services`, `ecommerce`, `saas` or `bookings`. With a `pending` model or no row, page planning uses `page-types.md` and the audit runs no model checks. The `saas` and `bookings` files are a beta, and a run that uses them says so.

## The playbook

`docs/playbook/` holds the rules that the layouts and check sets link to, each with a link to its source. No skill opens it during a run: the rules a run needs are already in the reference files, and the Sources links are there for people to check them. It is refreshed once a quarter, by the routine under [Refresh](playbook/sources.md#refresh).

## Scripts

Scripts are Python and fall into two groups.

Standard library only, run by the system Python. These read static markup, files or an API and print findings. Examples: `page_facts.py`, `search_check.py`, `score.py`, `compare.py`, `deck_check.py`, `wire_check.py`, `design_check.py`, `site_check.py`, `redirect_check.py`, `asset_text_check.py`, `client_check.py`, `speed_check.py`, `clarity_export.py`, `setup.py` and `doctor.py`. They need Python 3.10 or later (the `doctor` check enforces this).

Browser steps, run by the plugin's own venv Python. `render_check.py`, `launch_render.py`, `form_check.py` and `form_consent.py` drive a real Chrome through Playwright. Playwright is not part of the system Python; it lives only in the venv that `setup.py` builds.

Most scripts print one line per finding (`FAIL`, `WARN` or `SKIPPED`, then a rule name and detail) and use exit codes: 0 for clean or ran, 1 for a FAIL, 2 for bad input, and 3 where a page or browser could not be started. The exact codes are in each script's module docstring.

### What each script is for

| Script | Used by | Job |
| --- | --- | --- |
| `page_facts.py` | audit, research | Reads static markup into `facts.json`: title, headings, links, buttons, forms. |
| `search_check.py` | audit, check | Looks for a researched keyword in the six placements. Sits outside the score. |
| `render_check.py` | audit, research | Renders a page at desktop and phone widths with analytics blocked. |
| `speed_check.py` | audit, check | PageSpeed Insights with a key, else local Lighthouse, else "could not check". |
| `score.py` | audit | Validates a score sheet and adds the total. The model never adds it by hand. |
| `client_check.py` | audit, compare, diagnose, check | Flags terms that must not reach a client. |
| `compare.py` | compare | Compares two audit data folders of one page, only when mode, method and anchors match. |
| `deck_check.py` | page, hero, wireframe, check | Checks a copy deck against the plugin's rules. |
| `wire_check.py` | wireframe, design | Checks an HTML wireframe frame against its deck. |
| `design_check.py` | design | Checks `tokens.json` against the measured design rules (WCAG 2.2 contrast). |
| `site_check.py` | check | Checks a built site or live pages against the launch rules. |
| `asset_text_check.py` | check | Reads text that images carry in their metadata, never their pixels. |
| `redirect_check.py` | check | Follows each redirect hop by hop and judges the chain. |
| `launch_render.py` | check | Reads each built page at four widths for contrast, target size and the like. |
| `form_check.py` | form | Reads a form and simulates its success and error answers without sending. |
| `form_consent.py` | form | Sends one labelled test submission, only with the owner's yes. The only script that sends. |
| `clarity_export.py` | data | One Microsoft Clarity export call inside a local daily budget. |
| `setup.py`, `doctor.py` | setup, doctor | Build and report on the render runtime. |

## The guarded render runtime

Every rendered check goes through one shared guard in `skills/cro/scripts/cro_runtime.py`. The module imports Playwright only inside `guarded_launch`, so scripts on the system Python can import it.

The guard does these things:

- It blocks a list of common analytics and tag hosts, plus a few path patterns that match on any host. Every request, blocked or not, is written to `network-log.json` beside the script's other output, so you can see what was blocked and what got through. A finite list is not a guarantee; see the README for the limits of the block list.
- It lets only GET, HEAD and OPTIONS leave the browser. Any other method is aborted. The one exception is the single consented request of `form_consent.py`.
- It presents an ordinary Chrome user agent, runs with web workers off and clicks and types nothing during a capture. A map, video or 3D viewer can therefore look blank in a capture.
- Reference files state the rule for the model: rendered evidence comes only from the plugin's guarded routes. No MCP browser tool is used.

### The venv in the plugin data folder

`setup.py` builds the runtime that the browser steps need. It makes `${CLAUDE_PLUGIN_DATA}/venv`, installs one pinned package into it (Playwright 1.62.0), and checks that Chrome launches. Only if Chrome fails to launch does it fetch Playwright's own Chromium. It writes nothing into `~/.claude/skills/` or `~/.claude/agents/`, and a second run changes nothing. `doctor.py` changes nothing and reports one line per check.

Browser scripts are run as `${CLAUDE_PLUGIN_DATA}/venv/bin/python <script>`. When that file does not exist, the audit reports every rendered-only check as "could not check" and names `/nca-conversion:cro setup`; see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

`CLAUDE_PLUGIN_ROOT` and `CLAUDE_PLUGIN_DATA` are names the reference files use for the plugin's folder and its data folder. The shell does not set them; the `cro` skill gives Claude the real paths to put in their place.

## Where data and outputs go

| Item | Location |
| --- | --- |
| Render runtime | `${CLAUDE_PLUGIN_DATA}/venv` |
| PageSpeed key (optional) | `~/.config/nca-conversion/pagespeed.key`, or the `NCA_PAGESPEED_KEY` environment variable |
| Clarity token (optional) | `~/.config/nca-conversion/clarity.token`, or the `NCA_CLARITY_TOKEN` environment variable |
| Conversion Brief | the project folder, named Conversion Brief followed by the client, as `audience-research` saves it |
| Copy deck | the project folder, named Copy Deck with the page name and the date |
| Audit report and client version | the project folder, named Conversion Audit with the page name and the date; the client version ends in `client` |
| Audit evidence | `<project folder>/_audit-data/<page-slug>-<YYYY-MM-DD>/`: `score.json`, `facts.json`, `speed.json`, `render/`, and `search.json` on a Search page |
| Design output | `<project folder>/_design/tokens.json` and a design notes file |

Outside a project, the reference files say to write wherever your project keeps that kind of output. Keys and tokens are never typed into the chat and never printed by a script; the scripts read them from the file or variable and send them only in a request header.

## Repo checks in `scripts/`

| Script | What it guards |
| --- | --- |
| `check_privacy.py` | Scans every tracked file for home-directory paths, private notes-folder names and email addresses. The allowed exceptions are typed lines in `privacy_allowlist.txt`. |
| `check_frontmatter.py` | Every `SKILL.md` carries only the six allowed front matter keys. |
| `find_figures.py` | Lists the figures in `skills/*/references/*.md` and checks a ledger accounts for each one. |
| `test_repo.py` | Tests of the plugin's own text: the route table, the audit procedure, the score anchors, the client-version rules and the like. |
| `check_overlap.py` | Fails on eight words in a row copied from a source. It reads the maintainer's private copies of the sources, so contributors cannot run it on the real material. |

`check_privacy.py` scans tracked files only, so a new file must be staged before it is scanned.

## Tests and gates

Each script has a test file next to it (`test_<script>.py`), written with `unittest`. Tests of rendered scripts use local pages and a local server that records every request, so nothing points at a live site; `guard_tests.py` and `form_tests.py` hold the shared pieces. Fixtures for scripts sit in `fixtures/` folders next to them. The repo-level tests are `scripts/test_repo.py`, `scripts/test_check_privacy.py`, `scripts/test_check_frontmatter.py`, `scripts/test_check_overlap.py` and `scripts/test_find_figures.py`.

## Evals

`evals/` holds three things:

- `evals/manual/` has two hand-run checklists, `register-fidelity.md` and `audit-could-not-check.md`, with a planted-defect page in `evals/manual/fixtures/`. `claude plugin eval` is generally available ([docs](https://code.claude.com/docs/en/plugin-evals)), but the cases in this repository are not in its format yet.
- `evals/0.5.0/evals.json` holds ten cases for the business model and buying path work, each with a prompt, an expected output and a list of expectations, in the `evals.json` format of Anthropic's skill-creator. Their input files are in `evals/0.5.0/fixtures/`.
- `evals/0.5.0/golden/` holds files made from the 0.4.1 release and never regenerated: a page-facts file for the planted page, score results for five audit fixtures and a copy of the 0.4.1 score anchors. They pin what 0.4.1 produced, so an audit of a page with no business model must still match them in 0.5.0.
