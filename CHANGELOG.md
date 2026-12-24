# Changelog

All notable changes to nca-conversion are listed here, newest first. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Release dates are the dates of the git tags `nca-conversion--v<version>`.

## [0.5.1] - 2026-12-24

Fixes from a second full review of 0.5.0. No command, file name or brief section changed, and a page with no row in the brief still gets the 0.4.1 audit.

### Added

- `/nca-conversion:cro page` and `/nca-conversion:cro hero` read the offer file that `offer-architect` saves beside the brief, and ask you to confirm anything it marks as a recommendation.
- The audit report's header line names the page's business model and buying path when the brief has them.
- Audit checks for a shop's About and Contact pages, and one for whether a SaaS price says how it is billed.
- An entry on carousels and sliders in `docs/playbook/conflicts.md`, which now has 40 entries.
- `.gitattributes`, so a checkout on Windows keeps the line endings the tests expect.

### Changed

- Before a real test submission, `/nca-conversion:cro form` lists what the script fills in by itself: test values, list choices and ticked boxes such as a terms box.
- Only a typed `/nca-conversion:cro setup` runs the installer. The other commands say that the runtime is missing, and go on without it where they can.
- `/nca-conversion:cro wireframe` takes the hero's layout from the hero type the deck names. Awareness decides only when the deck names none. A photo that does not exist yet no longer stops the wireframe.
- `/nca-conversion:cro hero` writes nothing for a page without a hero, such as a cart, and points to `/nca-conversion:cro page`.
- The page plan of a Search page says where the keyword goes.
- The launch check warns when buttons differ only after the `?` in their address, as plan buttons do. It used to fail them.
- `scripts/check_privacy.py` also reads file names. It finds a home path after an escaped line break or a compiler flag, in Git Bash form, and in the folder names Claude Code makes from a path.
- `scripts/check_overlap.py` reads the text of HTML and JSON files without the markup, and stops with a message on a file it cannot read.
- `PRIVACY.md` names the other hosts an audited page loads from, everything a real test submission sends, and the three downloads kept outside the plugin's folders.

### Fixed

- The shop layout and its checks follow the EU rules on crossed-out prices, and the layout follows the EU rule on the text of the pay button.
- The ASK-PATH MISMATCH rule names two exceptions: a shop's Contact page whose button sends the question, and a shop's homepage whose button leads to its products. Read to the letter, the 0.5.0 rule flagged both.
- On a bookings Contact page with online booking the main button books, and the question form has a button of its own.
- `conversion-page-build` used without `/nca-conversion:cro` follows the sections of the page's own layout.
- An About, Pricing, Case study or Contact page no longer loses points for a section its layout leaves out.
- The client version names the success measure the brief sets, so a shop's report says "Why it costs sales" and not "leads".
- The launch render leaves out its `unload` listener only when the browser lists that feature and the page forbids it.

## [0.5.0] - 2026-12-23

### Added

- The Conversion Brief has a new section, "Business model and buying path". It holds one row per page: what the business sells, how its customers buy, and the page goal and success measure that follow.
- The `/nca-conversion:cro` kickoff asks how the business sells and how its customers buy, and `/nca-conversion:cro research` writes the answer into that section.
- `offer-architect` reads the page's row and lets the buying path set the end goal of the offer.
- `conversion-page-build` reads the row, so business model, buying path and page type together pick the layout.
- `conversion-page-audit` reads the row. A page whose main ask contradicts its buying path gets an ASK-PATH MISMATCH finding under "Fix now". The finding does not change any factor score.
- A brief with no row for a page, or a row still marked `pending`, gets the 0.4.1 audit unchanged.
- `scripts/check_privacy.py` scans every tracked file for home-directory paths, private notes-folder names and email addresses. Any contributor can run it. `scripts/privacy_allowlist.txt` lists what is allowed, and the script has its own tests.
- Open-source files for contributors: this changelog, CONTRIBUTING, CONTRIBUTORS, CODE_OF_CONDUCT, CITATION.cff, PRIVACY, issue forms and a `docs/` folder.
- Ten eval cases with their fixtures, and golden files made from 0.4.1.
- Page layouts for four business models: B2B services and lead-gen, D2C e-commerce, SaaS and sign-up, and Bookings and enrolments. The SaaS and bookings layouts are a beta.
- Audit check sets for the same four models. The SaaS and bookings checks are a beta.
- A playbook in `docs/playbook/`: rules in our own words from two creators' videos, one checklist and five other public sources, each linked to its source. The skills do not open it during a run.
- `docs/playbook/conflicts.md`: the 39 places where those sources disagree with each other or with the plugin, each with the default the plugin follows. None is still open.
- `scripts/check_overlap.py`, which fails on eight words in a row copied from a source. It needs the maintainer's private copies of the sources.
- A routine for refreshing the playbook once a quarter.

### Changed

- The kickoff asks one more question: what the business sells and how its customers buy.
- `audience-research` asks that question when it reads a brief without the new section, then adds the section and leaves the rest as it was.

### Fixed

- The launch render no longer records a page error on a clean page because Chromium forbids the `unload` event. The guard adds that listener only where the page allows it.

## [0.4.1] - 2026-11-17

### Changed

- A real test submission presses submit once. A second press by script happens only when the first one raised an error and the page saw neither a click nor a submit.
- A real test submission ends when its 30-second wait is over and prints a warning to check whether the test lead arrived.
- When the form's host closes the connection without an answer, the script reports a FAIL at once and no longer reports the browser's error page as the thank-you step.
- A failed or cancelled submission request is named with the browser's failure text. A page script that sends the form elsewhere is judged by that address's answer.
- `form.json` records where the outcome text came from in `submit.status_source`. A form that hides itself on success now reads as changed.
- The site gate reads the title and meta description for placeholders and forbidden words, and writes its `--visible-text` export before it works out any row.
- The site gate names an invalid child sitemap by its own file, resolves a link to `pricing` to `pricing.html` beside a `pricing` folder, and no longer stops on a JSON-LD block nested too deep.
- The live link check asks for each target once and reads the status only.
- The Search check no longer takes a date, a byline or a rating line under the H1 for the first sentence. `compare` does not compare that line across this change.
- The launch render refuses an address that is not `http://`, `https://` or `file://` before a browser opens, folds small tap targets into one warning per view, and says when the headline ratio was skipped.
- A `Failed to fetch` page error is a warning only when the launch render itself blocked a `fetch` request on that view.
- `deck_check.py --final` fails bracket placeholders such as `[CLIENT NAME]` again, and warns about a hero key whose variant is not one lowercase letter.
- `asset_text_check.py` reads only the text fields of a JPEG's EXIF block.
- `render_check.py`, `clarity_export.py`, `design_check.py` and `/nca-conversion:cro doctor` each fix a case that ended in a wrong result or a traceback.
- The reference files for `check`, `form`, `modes`, `compare`, `setup` and `hero` describe what the scripts now do.

### Fixed

- `page_facts.py` and the site gate no longer end in a traceback on a deeply nested JSON-LD block.

## [0.4.0] - 2026-11-17

### Added

- `/nca-conversion:cro wireframe` builds one HTML frame per hero variant of an approved copy deck. `wire_check.py` checks each frame against the deck.
- `/nca-conversion:cro design` starts from a checked wireframe, writes colour and type tokens, checks contrast against WCAG 2.2 with `design_check.py`, and records each departure from a design skill.
- `/nca-conversion:cro check` runs the pre-launch gates and reports one row each. A gate that did not run is SKIPPED with its reason, never PASS.
- `/nca-conversion:cro form` reads a form without sending it and simulates a success and an error. A real test submission runs only from `form_consent.py`, in your own terminal, after you type the form's host back.
- `/nca-conversion:cro data` reads GA4 and Microsoft Clarity and writes one block of behaviour figures with sources and dates.
- `/nca-conversion:cro compare` reads two audits of one page and prints what changed, within one mode, method and set of anchors.
- `/nca-conversion:cro diagnose` walks one site along the buyer path and writes an internal diagnosis and a client version.
- Three reference files on positioning, lead sources and sales follow-up, with their source recorded in `ATTRIBUTION.md`.

### Changed

- `/nca-conversion:cro audit` no longer accepts a consent banner. A tag that a banner holds back goes to "Could not check".
- `client_check.py` also stops the plugin's own script names and a score written as a factor table.
- The Search check reads the first sentence and headings more exactly when they hold a link.
- `page_facts.py` answers a file or address it cannot read with one line and exit 2.
- `ATTRIBUTION.md` has a row for every skill file and reference file.

## [0.3.0] - 2026-11-07

### Added

- `/nca-conversion:cro research` writes the Conversion Brief with the mode of each page (Search or Direct), traffic source, awareness, a proof table and a visual inventory. The plugin never picks the keyword.
- `/nca-conversion:cro page` writes a long-form page as a copy deck.
- `/nca-conversion:cro hero` writes three hero variants into the deck, each with its own button label and two proof slots. A proof gap is reported, never filled with invented proof.
- `/nca-conversion:cro vsl` writes a short hero video script and shot list from a deck.
- `deck_check.py` checks a deck and prints FAIL and WARN lines, including generic button labels in English, German, French and Italian.
- `/nca-conversion:cro setup --permissions` prints the permission rules for the plugin's own scripts.

### Changed

- The audit reads the Conversion Brief, goes by the rendered page when it differs from the served page, and saves `facts.json`.
- `page_facts.py` lists every link and marks headings and links in the footer.
- The Search check counts headings above the footer only.
- The anchors for audit factors 3, 4 and 6 read the proof slots and the repeated button, so v0.2.x and v0.3.0 scores are not directly comparable.

## [0.2.1] - 2026-11-06

### Changed

- The Meta pixel and `/ccm/collect` block rules are narrower, so ordinary pages with similar-looking addresses are no longer blocked. `bat.bing.net` is now blocked.
- Each block-list rule was checked against its vendor's documentation.
- Audit step 7 still scores a factor when one element of the first screen is blank in the capture, and lists it under "Could not check".
- Factor 10 reads lab CLS beside the performance score, LCP and TBT.
- The client check fails "headless browser" and its German forms.
- `page_facts.py` sends a current Chrome version and decodes pages in the charset they declare.
- `/nca-conversion:cro setup` prints one line and exits with an error when it cannot create the data folder.
- Every figure in the reference files is traced to a source, labelled as an example, or removed.

## [0.2.0] - 2026-11-01

### Added

- `/nca-conversion:cro`, a front door that starts a kickoff or routes a named command.
- `/nca-conversion:cro audit <url>` scores a page out of 100 across 10 factors, ranks fixes and lists what it could not check.
- A separate client version of the audit, in the page's language, with no score.
- Search or Direct mode for every audit, with a keyword placement check for Search pages that stays outside the score.
- `render_check.py` captures desktop and phone views with common analytics hosts blocked. It sends no form and clicks nothing.
- Speed from PageSpeed Insights with a stored key, otherwise from local Lighthouse, labelled as lab data.
- `/nca-conversion:cro setup` builds the Python environment. `/nca-conversion:cro doctor` reports what is installed.

### Changed

- `page_facts.py` sends an ordinary Chrome user agent.
- Figures in the reference files were traced to a source, labelled as examples, or removed.

## [0.1.0] - 2026-09-08

### Added

- Seven skills for conversion-centred landing page work: `audience-research`, `offer-architect`, `conversion-page-build`, `conversion-page-audit`, `copy-sweeps`, `hook-lab` and `design-handoff`.
- The Conversion Brief template.
- Five register archetypes, so the same reasoning can sound different for different brands.
- `page_facts.py`, a page parser that uses only the standard library.
- A frontmatter check for the six-key Agent Skills format.
- Licence, `ATTRIBUTION.md` and README.
