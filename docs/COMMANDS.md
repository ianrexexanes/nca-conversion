# Commands

Every command is typed after `/nca-conversion:cro`. A bare `/cro` can run the `cro` of another plugin, so write the full name. The route table lives in `skills/cro/SKILL.md`; each procedure is in `skills/cro/references/`. For how the pieces fit see [ARCHITECTURE.md](ARCHITECTURE.md), and for failures see [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

Rules that hold for every command:

- The `cro` skill only routes and starts no subagents.
- Rendered evidence comes only from the plugin's guarded scripts, which block common analytics hosts.
- Client-facing text follows `skills/cro/references/client-version.md`: no score, no tool names.
- Every page has one mode, Search or Direct. The plugin never picks a keyword; you bring it from keyword research.

## Start

### (no command)

Starts a project kickoff. Asks, in one message: own site or client, page type, the business and how its customers buy, mode per page, keyword research, offer state, traffic source, language, deadline and material on hand. Records the answers and names the next command. It writes no file of its own and waits at keyword research for a Search page.

Procedure: `references/kickoff.md`.

## Audit and diagnose

### `audit <url>`

Audits one page and scores it on ten factors. Needs the page address, and asks once for what is missing: mode, the keyword and its spelling variants for a Search page, the ad or message that sent the visitor for a Direct page, traffic source, page role (homepage, service or landing) and register. You can give these in the command, for example `audit https://example.com/ mode: Direct; traffic: ads; page role: landing page`. A Conversion Brief for the page is read when one exists; without one the report says so as a limitation and goes on. The page's row in the brief also counts. A buying path other than `pending` adds the ASK-PATH MISMATCH check, under "Fix now" when the main ask contradicts the path, with no change to any score. A business model other than `pending` adds that model's checks (SaaS and bookings are a beta). With no row, or both fields `pending`, the audit is the 0.4.1 audit. The rendered steps need the runtime from `setup`.

Writes an internal report, a client version, and an evidence folder with `score.json`, `facts.json`, `speed.json`, `render/` and, on a Search page, `search.json`. The report has four sections: Fix now, Test don't guess, Not a problem and Could not check. The score total comes from `score.py`.

Procedure: `references/audit.md`, with the `conversion-page-audit` skill.

### `diagnose`

A buyer-path diagnosis of a whole site, from the visit to the sale: who arrives, whether the page speaks to them, whether they act, what happens after they act, whether they would buy the offer, and, last, whether people want it. Needs the page address, the answers `audit` asks, and whether the owner takes part. Runs the audit and the form read-only tests as legs; it never contacts a lead.

Writes an internal report with a section for each leg, a list of skipped legs and the leaks in fix order, plus a client version with the three costliest leaks.

Procedure: `references/diagnose.md`, with `lead-sources.md`, `sales-follow-up.md` and `positioning.md`.

### `compare`

Compares two audits of one page, a before and an after. Needs both evidence folders from `<project folder>/_audit-data/`. It compares only inside one mode, one method and one set of anchors; otherwise it says "New baseline" or names what could not be compared, and subtracts nothing.

Writes `compare.md` in the after audit's evidence folder and a before-and-after client version in the project folder.

Procedure: `references/compare.md`.

### `data`

Collects behaviour figures for an audit or brief: GA4 for the last 28 days (from a connected GA4 server, or an export you supply) and Microsoft Clarity for up to three days. Needs a Clarity token for the Clarity half; without one it goes on with GA4 alone. Each figure carries its source and dates, and a figure the data does not hold is reported as missing.

Writes `clarity.json` in the audit data folder and a block of figures for the audit and the brief.

Procedure: `references/data.md`.

## Research, offer and copy

### `research`

Writes the Conversion Brief: page modes and keywords, traffic and awareness, business model and buying path, ICP, personas, ranked problems, voice of customer, competitors, differentiation, objections, proof, visual inventory and register. For a Search project keyword research comes first. Needs the answers to the kickoff questions; reads an existing page when there is one.

Writes the brief in the project folder.

Procedure: `references/research.md`, with the `audience-research` skill.

### `offer`

Designs, packages or prices an offer before a page exists: Value Equation diagnosis, value stack, guarantees, price anchoring and pitch formats. Needs the audience, ideally the Conversion Brief. Output is the offer, written in the conversation or the file you name.

Goes to the `offer-architect` skill.

### `page <brief>`

Writes the page's copy deck, section by section in page order, with the hero in three variants. Needs a Conversion Brief; with none, or with the page marked "mode pending: keyword research", it writes nothing and names `research`. Asks once for what the brief lacks.

The page's row in the brief picks the layout: business model, then buying path, then page type. The SaaS and bookings layouts are a beta. With a `pending` business model or no row, the general layouts are used. A page whose layout entry names no deck section, such as a cart, a checkout, a sign-up screen or a booking page, gets a page plan and no copy deck. The row's page goal is what the page's main button works toward; temperature sizes the first ask.

Writes a copy deck in the project folder, named Copy Deck with the page name and the date. `deck_check.py` checks it.

Procedure: `references/page.md`, with the `conversion-page-build` skill.

### `hero`

Writes the hero section: three variants, a, b and c, each with its own button label. Needs the brief; with no deck yet, the output is a new deck holding the page, meta, cta and hero keys.

Writes into the copy deck.

Procedure: `references/hero.md`, with the `hook-lab` skill.

### `vsl`

Writes the hero video's script from the page's copy deck, for one hero variant (the one you name, else a). Needs a deck that holds a hero. Where no video is possible it writes no script and describes a graphic of the deliverable instead.

Writes a hero video script in the project folder, named Hero Video Script with the page name and the date.

Procedure: `references/vsl.md`.

### `sweep`

Edits copy already written, in seven passes: Clarity, Voice, So What, Prove It, Specificity, Heightened Emotion and Zero Risk, with an optional expert-panel mode. Needs the copy.

Goes to the `copy-sweeps` skill.

## Design and launch

### `wireframe`

Turns the approved deck into one HTML wireframe frame per hero variant, then draws the same frames in Paper. Needs a deck that passes `deck_check.py --final`; if it does not, nothing is drawn and the command sends you back to `page`. A frame carries the deck's words and nothing else.

Writes one HTML frame per variant in the project folder, named Wireframe with the page name, the variant and the date (the variant is left out when the deck has one).

Procedure: `references/wireframe.md`, with the `design-handoff` skill.

### `design`

Settles the style guide (colour tokens, type scale, spacing) and designs the page from a checked wireframe. Needs frames that passed `wire_check.py` and the approved deck. It changes how the page looks and leaves its words and its order alone.

Writes `_design/tokens.json` and a design notes file with a `## Design rulings` heading, in the project folder. `design_check.py` checks the tokens.

Procedure: `references/design.md`.

### `check`

The pre-launch gates for a built page, one report row each, PASS, FAIL or SKIPPED with a reason: copy, site, image text, redirects, launch render, search placements, speed and form. A gate that did not run is SKIPPED, never PASS. An optional motion review is offered when the matching design skills are installed, and it is left out of the report rows. A FAIL is fixed in the page, never by changing the checker.

Writes one report with a row for each gate, the fixes still open and what the checks cannot see. The launch render needs the runtime from `setup`.

Procedure: `references/check.md`.

### `form`

Reads a form and what a visitor sees when it works and when it fails. The read-only test runs first and the simulated success and error send nothing. A real test submission runs only through `form_consent.py`, only with the owner's yes for that test, and you run that command yourself in a terminal. If you did not ask for a real send, the command stops after the simulations. Needs the runtime from `setup`.

Writes a report on the form's fields, its warnings with the question to ask the owner, the simulated success and error, and the thank-you step, with pictures and `form.json` in a folder per test.

Procedure: `references/form.md`.

## Setup and doctor

### `setup`

Builds the render runtime: one folder, `${CLAUDE_PLUGIN_DATA}/venv`, with Playwright 1.62.0 pinned in it. Nothing goes into `~/.claude/skills/` or `~/.claude/agents/`. It uses Chrome if installed and fetches Playwright's Chromium only when Chrome will not launch. Safe to run twice.

`setup --permissions` prints allow rules for the plugin's scripts and changes nothing. Merge them into the `permissions.allow` list of `.claude/settings.local.json` in your project, and run it again after each plugin update, because the rules name the installed version's folder. It prints no rule for `form_consent.py`.

Procedure: `references/setup.md`.

### `doctor`

Reports the runtime's state and changes nothing. One line per check, `OK`, `WARN` or `MISSING`: `python`, `venv`, `playwright`, `browser`, `pagespeed-key`, `clarity-token`, `lighthouse`, `companions` and `hallmark-lint`. It exits 0 when the first four are `OK`, otherwise 1. The key and token lines show where a secret comes from and never the secret.

Procedure: `references/setup.md`.
