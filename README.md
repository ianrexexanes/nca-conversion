# nca-conversion

**nca-conversion** is a Claude Code plugin for conversion-centred landing page work — audience
research, offer architecture, page copy, conversion audits, copy editing, hooks, and design
handoff, all in one toolkit. It is framework-driven (the Value Equation, evidence-bounded audits,
seven-sweep editing) and register-aware, so the same reasoning produces deliberately different
copy for different brands rather than one house voice. It also asks how your customers buy,
and sets each page's goal from the answer.

What changed in each version: [CHANGELOG.md](./CHANGELOG.md).

## Install

```
/plugin marketplace add ianrexexanes/nca-conversion
/plugin install nca-conversion@nca-conversion
```

The second command installs the plugin for every folder on your machine. To keep it to one repository, see [docs/INSTALLATION.md](docs/INSTALLATION.md).

Then run `/nca-conversion:cro setup` once, and `/nca-conversion:cro audit https://your-page.example/` for a first result. You need Python 3.10 or later.

## The front door

The eighth skill, `cro`, sits in front of the seven. Type `/nca-conversion:cro` and it either starts a project kickoff or sends you to the right skill. It starts no subagents. A bare `/cro` can run the `cro` of another plugin, so every command in this README is written in full.

| Command | Goes to | Status |
| --- | --- | --- |
| (none) | `references/kickoff.md` | ready |
| `audit <url>` | `references/audit.md` | ready |
| `setup` | `references/setup.md` | ready |
| `doctor` | `references/setup.md` | ready |
| `offer` | the `offer-architect` skill | ready (v1 skill) |
| `sweep` | the `copy-sweeps` skill | ready (v1 skill) |
| `research` | `references/research.md`, with the `audience-research` skill | ready |
| `page <brief>` | `references/page.md`, with the `conversion-page-build` skill | ready |
| `hero` | `references/hero.md`, with the `hook-lab` skill | ready |
| `wireframe` | `references/wireframe.md`, with the `design-handoff` skill | ready |
| `vsl` | `references/vsl.md` | ready |
| `design` | `references/design.md` | ready |
| `check` | `references/check.md` | ready |
| `form` | `references/form.md` | ready |
| `data` | `references/data.md` | ready |
| `compare` | `references/compare.md` | ready |
| `diagnose` | `references/diagnose.md` | ready |

`/nca-conversion:cro page` and `/nca-conversion:cro hero` write a copy deck, a file named "Copy Deck" with the page name and the date, in your project folder. `/nca-conversion:cro vsl` writes the hero video script from that deck. `skills/cro/scripts/deck_check.py` checks a deck against the plugin's rules and prints FAIL and WARN lines.

### Setup and the PageSpeed key

`/nca-conversion:cro setup` builds a small Python environment with a browser for the rendered checks. `/nca-conversion:cro doctor` changes nothing and reports what is installed and what is missing.

Built and tested on Linux with bash; needs Python 3.10 or later, and uses Chrome, or Playwright's bundled Chromium when Chrome is not installed.

Speed checks use a PageSpeed Insights key. Store it in `~/.config/nca-conversion/pagespeed.key` or in the `NCA_PAGESPEED_KEY` environment variable. Never type it into a chat. Without a key, the plugin falls back to local Lighthouse, labelled as lab data, or says it could not check.

### Rendered checks and your client's analytics

Rendered checks run only through the plugin's own scripts, which share one guard: `render_check.py`, `launch_render.py`, `form_check.py` and `form_consent.py`. The common analytics and tag hosts are blocked, and every request is logged in `network-log.json`, so you can see what was not. A finite list is not a guarantee. Only GET, HEAD and OPTIONS leave the browser, apart from the one consented test submission described below. The browser presents an ordinary Chrome user agent, and every blocked request is written to a log. Outside the form test, no form is sent and nothing is clicked. Web workers are off in the capture, so a map, video or 3D viewer can look blank there while it shows for a visitor.

With a PageSpeed key, the speed check loads the page on Google's servers, where this plugin blocks nothing, and whether that visit shows in the client's analytics is not known. Without a key, local Lighthouse runs with the blocked hosts stopped.

The block list errs toward blocking. A few rules match on the path alone, on any host, because a tag can be served from the site's own domain: an audited page whose own address looks like `/tr?id=5` or `/tr/?id=5` reads as blocked. The browser-level patterns cannot anchor a host, so an unusual host such as `myfacebook.com/tr/` is also stopped there, while the request-level check lets it through. The Meta rules are anchored in both layers, so `facebook.com/trending` stays open. The `/ccm/collect` rules are anchored only in the request-level check: the browser-level patterns cannot end at a path, so an address such as `/ccm/collections` still reads as blocked there. Hosts for which no vendor page was found are marked in `skills/cro/scripts/cro_runtime.py` as unverified.

### The form test and the consent script

`/nca-conversion:cro form` reads a form without sending it. Its simulated success and simulated error press the submit button, but after the plugin's route is installed it replies in place of the form's own address, so nothing reaches the owner. A real test submission runs only through `form_consent.py`, and only with the owner's yes for that test. The model shows you the exact command and lists what else the script will fill in, such as test values, list choices and ticked boxes, and asks for your yes in the chat. You then run the command yourself in a terminal. Unless the form sends to your own machine's loopback address, the script prints the host the form sends to and sends only when you type that host back; without a terminal it sends nothing. That check stops a run that has no terminal. It cannot tell a person from a program that imitates one. Claude Code's own permission prompt is no part of this flow, because a command you run in your own terminal never passes through it. It could show only if the model ran the command itself, which the procedure tells it not to do. No `allowed-tools` rule pre-approves the script and `/nca-conversion:cro setup --permissions` prints no rule for it. Even so, the prompt does not show in auto mode, with permission prompts off, under an allow rule of your own, or after you chose "don't ask again". Interactive terminal and VS Code sessions of Claude Code 2.1.283 and later start in auto mode by default (see https://code.claude.com/docs/en/permissions and https://code.claude.com/docs/en/permission-modes).

### Script permissions last one turn

The `cro` skill pre-approves its own scripts through `allowed-tools`, and that approval lasts only for the turn that invokes the skill (see "Pre-approve tools for a skill" at https://code.claude.com/docs/en/skills). When the audit has to ask for the mode, keyword or traffic first, its scripts run in the next turn, and Claude Code asks before each one. To avoid that, give those answers in the command, for example `/nca-conversion:cro audit https://example.com/ mode: Direct; traffic: ads; page role: landing page`. To stop those questions, run `/nca-conversion:cro setup --permissions`: it prints allow rules for the plugin's scripts, which you merge into the `permissions.allow` list of `.claude/settings.local.json` in your project. The rules name the installed version's folder, so run it again after each `claude plugin update`.

### Two modes

Every page has one mode. A Search page gets its visitors from organic search for a keyword you have researched. A Direct page gets the visitors its owner sends, such as paid ads, outreach or email. The audit asks the mode first and reads its anchors by mode. On a Search page it adds a Search check that sits outside the score. The plugin never picks a keyword: you bring it from keyword research.

## The toggle, and why it exists

Every enabled plugin's component list costs tokens in every conversation, whether or not you touch
it that session. For this plugin the listing stays under about 1,350 tokens, and
`claude plugin details nca-conversion` reports the live figure. A **disabled** plugin costs zero listing
tokens. There's no penalty for installing the whole toolkit and switching it off between projects:

```
claude plugin disable nca-conversion@nca-conversion
claude plugin enable nca-conversion@nca-conversion
```

Leave it off until you're actually doing landing-page or offer work, then switch it on for that
session.

## The seven skills

- **`audience-research`** — produces the Conversion Brief; gates the rest of the build path.
- **`offer-architect`** — Value Equation, value stack, guarantees, and pricing.
- **`conversion-page-build`** — section-by-section landing page copy.
- **`conversion-page-audit`** — ranked findings across four evidence-bounded sections.
- **`copy-sweeps`** — seven editing passes, plus an expert-panel mode.
- **`hook-lab`** — eight hook types, each run through the active register.
- **`design-handoff`** — maps copy to components and layout families, then turns it into a Relume
  brief and a Paper spec. Older Figma files are read the same way.

## How the skills chain

The main path is `audience-research` → `offer-architect` → `conversion-page-build` →
`design-handoff`: the brief feeds the offer, the offer feeds the page copy, and the approved copy
feeds the handoff. `conversion-page-audit` also works standalone, against a page that already
exists, with no Conversion Brief required. `copy-sweeps` and `hook-lab` cross-cut — either can run
on copy from any stage that needs editing or headline variants, not just at the end.

Skills that save a file name it after what it holds, such as `Conversion Brief — <Client>.md`, and save it in your project's folder, or wherever your project keeps that kind of file.

`conversion-page-build` and `conversion-page-audit` both mention an optional `humanizer` skill for
a final pass over reader-facing copy. It isn't part of this plugin; if it isn't installed, both
skills fall back to `copy-sweeps/references/banned-vocabulary.md` instead.

## The buying question

The kickoff (`/nca-conversion:cro` with no argument) asks what the business sells and how its customers buy. It asks before any page is planned, because the answer changes what the page should ask for. A page that asks tender buyers for a call gets few form leads even when it reaches the right people, so it is judged a failure. The answer goes into the Conversion Brief, one row per page, and sets each page's goal.

| Buying path | Page goal |
| --- | --- |
| On the spot | Buy now |
| Sign up alone | Start a trial or sign up |
| Book a date | Book or enrol |
| Through a salesperson | Book a call |
| Tender or committee | A low-commitment item the buyer can take to the committee |

A visitor who arrives cold may get a smaller first ask on the way to that goal.

If you answer "both" or "don't know", the buying path is recorded as `pending`. The page goal and success measure then read `NOT ESTABLISHED`, and no goal is guessed.

The audit reads the row too. When a page's main ask contradicts its buying path, such as a "Book a demo" hero on a tender row, it files an ASK-PATH MISMATCH finding under "Fix now". The finding changes no factor score.

An older brief without this section keeps working. When `audience-research` next reads it, it asks the question, adds the section and leaves the rest of the brief as it was. Until then, pages are planned with the general layouts and audited as in 0.4.1.

## Business models

Each row also names one of four business models. The model decides which page layouts are used when a page is planned and which extra checks run when a page is audited.

| Business model | Page layouts | Audit checks |
| --- | --- | --- |
| B2B services and lead-gen | [layouts](skills/conversion-page-build/references/page-types-b2b-services.md) | [checks](skills/conversion-page-audit/references/checks-b2b-services.md) |
| D2C e-commerce | [layouts](skills/conversion-page-build/references/page-types-ecommerce.md) | [checks](skills/conversion-page-audit/references/checks-ecommerce.md) |
| SaaS and sign-up | [layouts](skills/conversion-page-build/references/page-types-saas.md) | [checks](skills/conversion-page-audit/references/checks-saas.md) |
| Bookings and enrolments | [layouts](skills/conversion-page-build/references/page-types-bookings.md) | [checks](skills/conversion-page-audit/references/checks-bookings.md) |

One site can mix models and buying paths, with one row per page. When the model is `pending`, the [general layouts](skills/conversion-page-build/references/page-types.md) are used and no model checks run.

### SaaS and bookings are a beta

The layouts and checks for two models, SaaS and sign-up and Bookings and enrolments, are thin in places. For SaaS, that is the sign-up or trial, product, customer story, About and Contact pages. For bookings, it is the rates, reviews, booking, About and Contact pages, and little was studied on hotels, restaurant tables, tours, cancelling or waiting lists. A run that uses them says they are a beta.

## The playbook

[The playbook](docs/playbook/README.md) holds 951 rules for pages that are built to convert. They come from two creators' videos and one creator's checklist, plus five other public sources. Each rule is written in our own words and links to its source. None of the authors wrote, reviewed or endorsed it. It is there for you to read and check: the skills do not open it during a run. It is refreshed once a quarter. [ATTRIBUTION.md](./ATTRIBUTION.md) holds the credits.

## How registers work

The frameworks above are the reasoning engine, and they travel to any brand or market unchanged.
How that reasoning gets *voiced* is a separate, explicit input — the **register** — chosen per
brand rather than assumed by default. Every skill that writes reader-facing copy asks which
register applies before it writes a word.

Five register archetypes ship with this plugin:

- `Conservative B2B (DACH)`
- `Technical / industrial`
- `Consumer / lifestyle`
- `Mission / nonprofit`
- `Direct-response`

Pick the one that fits the brand, or describe your own on the spot — the framework layer doesn't
change; only its voice does.

## Evals

`claude plugin eval` is generally available. Its [documentation](https://code.claude.com/docs/en/plugin-evals) asks for Claude Code v2.1.269 or later. This plugin's cases are not in its format yet.

- `evals/0.5.0/` holds ten cases with fixtures and golden files. The cases use the `evals.json` format of Anthropic's skill-creator.
- `evals/manual/` holds two older checklists that you run by hand: `register-fidelity.md` (one offer at two registers) and `audit-could-not-check.md` (a page with planted defects in `evals/manual/fixtures/`).

## Attribution

The external frameworks and structural patterns this plugin draws on, and their licences, are
credited in [ATTRIBUTION.md](./ATTRIBUTION.md).

## Licence

MIT — see [LICENSE](./LICENSE).
