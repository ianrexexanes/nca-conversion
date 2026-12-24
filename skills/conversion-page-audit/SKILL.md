---
name: conversion-page-audit
description: "Use when /cro audit runs it, or when an unscored audit is asked for by name. Returns the four-section report: Fix now, Test don't guess, Not a problem, Could not check."
license: MIT
allowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/conversion-page-audit/scripts/page_facts.py *) Bash(${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py *)
metadata:
  version: 0.5.0
---

# Conversion page audit

**Read `references/evidence-rules.md` before concluding anything.** This is a hard step, not a
suggestion. Every rule in that file exists because a plausible-looking method returned a wrong
answer with total confidence, and the report shape below only stays honest if you've read it
before you start finding things.

## Procedure

1. **Read `references/evidence-rules.md` first.** Not a skim — its closing section is what makes
   the report trustworthy, and it changes how you weigh your own findings, not just how you word
   them.
2. **Gather facts.** Run
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/conversion-page-audit/scripts/page_facts.py <url> --out <dir>/facts.json`,
   with `<dir>` the audit data folder. It prints one summary line and saves the data; read `<dir>/facts.json`. It
   returns twelve keys parsed from static markup only: `url`, `title`, `meta_description`, `headings`,
   `links`, `has_footer`, `ctas`, `forms`, `schema_types`, `images`, `lcp_candidates`, `notes`. Treat `notes`
   as an unordered set and match entries by their content, never by position — the array's order
   has already changed once between tasks and carries no guarantee it won't again. `lcp_candidates`
   are the first images in document order, not a measured Largest Contentful Paint; see
   `references/audit-framework.md` for exactly what that distinction does and does not license you
   to claim.
3. **Get a rendered capture with
   `${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py <url> --out <dir>`.**
   Rendered evidence comes only from the plugin's guarded routes, which share the analytics guard
   in `cro_runtime.py`. This is the single most important instruction in this skill: **if the venv is missing, every
   rendered-only check goes to Could not check, with the reason and "run `/cro setup`", never to
   Not a problem.** The same holds when the script exits 3 because the page did not load; its
   reason is under `could_not_check` in `render.json`. Static markup cannot see layout,
   scroll-gated content, consent-gated tags, or anything CSS hides. `references/evidence-rules.md`
   is the full account of what that blindness costs when it gets ignored instead of named.
4. **Check for a Conversion Brief** in your project's research folder. Use it if present, to check the
   page's argument and register against real audience research. If it's absent, note that as a
   stated limitation and keep going — a missing brief narrows what you can claim, it never blocks
   the audit. Then apply "The page's row in the brief" below to the page's row.
5. **Produce the report** in the shape `references/report-template.md` defines: Fix now, Test
   don't guess, Not a problem, Could not check. Follow that file's rules for each section — they
   are what keeps a "Not a problem" line from quietly becoming a guess wearing a verified finding's
   clothes.

## The page's row in the brief

When the brief has no row for the page, or a row whose business model and buying path are both `pending`, the audit is the 0.4.1 audit: the same checks and the same scores, and nothing about buying paths or model checks appears in the report, the score sheet or any other output.

Otherwise the row adds two things. Neither changes the ten factors, the three page roles or any key of `score.json`.

- **ASK-PATH MISMATCH**, whenever the row's buying path is not `pending`, whatever the business model. When the page's primary ask contradicts the row's buying path, such as a "Book a demo" hero on a `Tender or committee` row, file it under "Fix now", naming the page's primary ask, the row's buying path and, as what to ask for instead, the page goal the defaults table in `../audience-research/assets/conversion-brief-template.md` sets for that path (for `Tender or committee`: a low-commitment item the buyer can take to the committee), never the row's Page goal cell. A tender row that keeps a form-lead goal under its HIGH RISK label is still judged against the path: a call or demo ask is filed, and the finding may cite that label. Temperature sizes the first ask. A cold page that first asks for a smaller step toward the path's goal is not a mismatch; the finding is for an ask the path rules out. Two pages keep an ask of their own, as their layout entries say, and are no mismatch: a contact page whose button sends the question, and a shop's homepage whose button leads to the products. A mismatch is a finding only and changes no factor score.
- **Model checks.** Model checks run only when the row names a business model other than `pending`. Load `references/checks-<model>.md`, with `<model>` set to `b2b-services`, `ecommerce`, `saas` or `bookings` for the row's model; with a `pending` model or no row the audit runs no model checks, with no error and no invented checks. The `saas` and `bookings` sets are a beta: say so in the report and in your reply. Each result is a finding in one of the four report sections with its Impact/Cost priority. It adjusts no factor score, and a check that bears on a factor is cited in that factor's evidence. A page type outside the three roles is audited as the nearest of the three, and the report names the role used: `landing` for a shop's product page, for a checkout, and for a sign-up, trial or booking page that is only its form, and `service` for every other page outside the three roles that keeps its menu, such as a B2B About, Pricing or packages, Case study or Contact page.

## What each reference file is for

- `references/evidence-rules.md` — what an audit is allowed to conclude, and from what. Read it
  first, every time.
- `references/audit-framework.md` — the checks themselves, organized by the eleven page sections
  `conversion-page-build` writes, plus the page-level checks that don't belong to any one section.
- `references/form-and-signup-audit.md` — field count, required-field justification, signup flow
  and popup behaviour, in more depth than the framework file carries.
- `references/test-design.md` — whether a "Test, don't guess" finding is actually testable at this
  page's traffic, before you recommend running it.
- `references/report-template.md` — the four-section output shape and the rule that keeps it
  honest.
- `references/checks-b2b-services.md`, `references/checks-ecommerce.md`, `references/checks-saas.md` and
  `references/checks-bookings.md` — the check sets for one business model each. Read the first only when the
  page's row names `B2B services and lead-gen`, the second only when it names `D2C e-commerce`, the third (beta) only when it names `SaaS and sign-up`, the fourth (beta) only when it names `Bookings and enrolments`.

## Where the report goes

The report is `Conversion Audit — <Page> — <date>.md`, in your project's folder, or wherever your
project keeps audit output.

If the `humanizer` skill is available, run the finished report through it before sending it
anywhere a client will read it. If it isn't installed — a fresh install of this plugin has no
`humanizer` — apply `../copy-sweeps/references/banned-vocabulary.md` to the report directly
instead. That step is optional — the audit is complete without it.
