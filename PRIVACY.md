# Privacy

This page says what the plugin sends over the network, what it reads from your machine, and what it keeps. The plugin is Markdown skills plus Python scripts, so you can check each statement below in the code. The scripts use the standard library, and the four browser scripts also need Playwright. Line numbers are for release 0.5.0; search for the name if a line has moved.

## What the plugin does not do

- It has no telemetry. No script sends usage data, page content or file names to the maintainer or to any server the maintainer runs.
- It has no account, no sign-in and no service of its own.

## What leaves your machine

| To | When | What is sent | Where in the code |
| --- | --- | --- | --- |
| The site you audit | Any audit, check or form command that reads a page | An ordinary request for the page (GET, HEAD or OPTIONS) with a Chrome user agent. In the rendered checks the common analytics and tag hosts are blocked first, and every blocked request is logged. | `skills/conversion-page-audit/scripts/page_facts.py` line 155, `skills/cro/scripts/redirect_check.py` line 42, `skills/cro/scripts/site_check.py` line 415, `skills/cro/scripts/render_check.py` line 104, `skills/cro/scripts/launch_render.py` line 496, `skills/cro/scripts/form_check.py` line 354; block list in `skills/cro/scripts/cro_runtime.py` lines 47 to 97 |
| Other hosts the audited page loads from | The rendered checks, the form test and local Lighthouse | The browser's ordinary requests for the page's scripts, fonts, images and embeds, which show your IP address to those hosts. Hosts on the block list are stopped. In the rendered checks and the form test only GET, HEAD and OPTIONS requests leave the browser, apart from the one test submission you agreed to, and `network-log.json` lists every request; local Lighthouse writes no such log. | `skills/cro/scripts/cro_runtime.py`, `on_route` |
| `googleapis.com` (PageSpeed Insights) | A speed check, and only when you have saved a PageSpeed key | The address of the page, the strategy (mobile or desktop) and your key in the `X-Goog-Api-Key` header, sent to `https://www.googleapis.com/pagespeedonline/v5/runPagespeed`. Google loads the page on its own servers, and the plugin blocks nothing there. | `skills/cro/scripts/speed_check.py` lines 26 and 83 |
| `clarity.ms` (Microsoft Clarity) | `/nca-conversion:cro data`, and only when you have given a Clarity export token | Your token in an `Authorization` header, sent to `https://www.clarity.ms/export-data/api/v1/project-live-insights`, with the dimensions you ask for. The plugin keeps a local count of requests so it stays under Clarity's daily limit. | `skills/cro/scripts/clarity_export.py` lines 27 and 107 |
| The form's own host | A real test submission, and only after you say yes in the chat and type the host back at a terminal | Your email address, the line `Test submission, consented by <owner>, <date>` in the text fields, fixed test values in the others (for example phone `0000000000`, or the first option of a list), required boxes ticked, and whatever the form already holds in hidden or pre-filled fields. The simulated success and error presses are answered by the plugin itself and reach no one. | `skills/cro/scripts/form_consent.py` |
| The Python package index and Playwright's download host | `/nca-conversion:cro setup` | A request for the pinned `playwright` package and, when Chrome is not installed, Playwright's bundled Chromium. | `skills/cro/scripts/setup.py` lines 22 to 24 |
| The npm registry | A speed check with no PageSpeed key, when Lighthouse is used instead | A request for the pinned `lighthouse` package through `npx`. | `skills/cro/scripts/speed_check.py` line 104 |

`/nca-conversion:cro data` also reads GA4 when you have connected a GA4 server to Claude Code yourself. Claude Code makes that call, not a script of this plugin, and what it sends is governed by that server. The same holds for NotebookLM, which gets your research questions, and for Paper, which gets the page's copy and design, when you have connected them.

If you never save a PageSpeed key or a Clarity token, the plugin never calls Google's PageSpeed service or Clarity.

## What the plugin reads from your machine

| What | Used for | Where in the code |
| --- | --- | --- |
| `NCA_PAGESPEED_KEY` (environment variable) or `~/.config/nca-conversion/pagespeed.key` | The PageSpeed key. The variable wins when both exist. The doctor warns when the file can be read by other users. | `skills/cro/scripts/cro_runtime.py` lines 10, 11 and 311 to 322 |
| `NCA_CLARITY_TOKEN` (environment variable) or `~/.config/nca-conversion/clarity.token` | The Clarity export token. A token file named on the command line is used instead of both. | `skills/cro/scripts/cro_runtime.py` lines 12, 13 and 325 to 343 |
| `HALLMARK_PUPPETEER` (environment variable, optional) | The health check looks there for an installed Hallmark lint script. | `skills/cro/scripts/doctor.py` line 66 |
| Your list of installed Claude plugins and npm's global folder | The health check looks there for companion plugins and the lint script. | `skills/cro/scripts/doctor.py` |
| Files you point a command at | Briefs, decks, tokens, wireframes and exports that you name in a command. | The scripts named in [docs/COMMANDS.md](docs/COMMANDS.md) |

Never type a key or a token into a chat. Save it in the key file or the environment variable.

## What the plugin keeps

- The plugin's data folder holds a Python environment for the browser steps and a small request count for Clarity (`clarity-budget.json`). Delete the folder and the plugin rebuilds what it needs on the next `/nca-conversion:cro setup`.
- Audit and test output is written to your project folder: reports, copy decks, screenshots, page text, `network-log.json`, `form.json` and `clarity.json`. They can hold text from the pages you audited, so treat them as you would the pages.
- Three downloads stay outside both places: pip keeps the Playwright package in its cache (`~/.cache/pip` on Linux), `npx` keeps Lighthouse in npm's cache, and Chromium, when setup had to download it, stays in Playwright's browser cache (`~/.cache/ms-playwright` on Linux).

## Your client's analytics

The rendered checks block the common analytics hosts, but a finite list is not a guarantee, and a speed check through PageSpeed Insights is a visit from Google's servers that the plugin cannot block. The README explains both under "Rendered checks and your client's analytics".

## Questions and reports

Open an issue on GitHub Issues. For a suspected security problem, do not post details publicly; say in an issue that you have one and the maintainer will arrange a private channel.
