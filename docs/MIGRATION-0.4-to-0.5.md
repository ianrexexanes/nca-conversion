# Migrating from 0.4 to 0.5.0

Nothing breaks. Your 0.4.x briefs, copy decks, audits and score sheets keep working under 0.5.0, and you do not have to edit any of them. This page says what is new, what happens to an old brief and what happens to an audit of a page with no buying path on record. For the commands see [COMMANDS.md](COMMANDS.md); for setup see [INSTALLATION.md](INSTALLATION.md).

## What is new

0.5.0 adds one thing to the brief: a section called `## Business model and buying path`. It records, for each page:

- the business model, one of `B2B services and lead-gen`, `D2C e-commerce`, `SaaS and sign-up`, `Bookings and enrolments` or `pending`;
- the buying path, one of `On the spot`, `Sign up alone`, `Book a date`, `Through a salesperson`, `Tender or committee` or `pending`;
- for B2B, the typical deal size and the length of a sale;
- the page goal and the success measure that the buying path sets, and any risk flag.

The buying path is how the purchase is made. How the visitor reaches the page is a separate answer and stays in `## Traffic and awareness`. The kickoff has a new question for it ("Business and buying path"), and `/nca-conversion:cro research` writes the section.

The section's template is in `skills/audience-research/assets/conversion-brief-template.md`.

## An old 0.4.x brief

An old brief has no `## Business model and buying path` section. When the `audience-research` skill meets one, it:

1. asks the business and buying-path question, one question about what the business sells and how its customers buy;
2. adds the new section after `## Traffic and awareness`, with one row per page;
3. leaves every other section exactly as it was, byte for byte.

It never fills a buying path from a guess, and it does not build a row from what the page asks for today. An answer of "both" or "don't know" is recorded as `pending`, with `NOT ESTABLISHED` for the page goal and the success measure. A fixture that shows the case is `evals/0.5.0/fixtures/old-brief.md`: a brief with no such section, used by the eval case `old-brief-asks`, which expects the question to be asked, any buying path that is written to be `pending`, and every other section to stay byte-identical.

You need to do only one thing: answer the question when it is asked. `/nca-conversion:cro page`, `hero` and `audit` never ask it. They treat a brief without the section as 0.4.1 did, until `research` has added it.

## Audits and page plans under 0.5.0

Whether the new rules apply depends on the page's row in the brief.

- No row for the page, or a row whose business model and buying path are both `pending`. The audit is the 0.4.1 audit: the same checks and the same scores, and nothing about buying paths appears in the report, the score sheet or any other output. This covers every audit you ran before, every audit of a page with no brief, and every page whose row you left `pending`.
- A row with a buying path that is not `pending`. The audit adds one kind of finding. If the page's primary ask contradicts the row's buying path (a "Book a demo" hero on a `Tender or committee` row, for example), it files `ASK-PATH MISMATCH` under Fix now. It is a finding only. It changes no factor score, the ten factors and the three page roles stay as they are, and no key of `score.json` changes.
- A row that names a business model other than `pending`. The audit also runs the checks for that model, from `references/checks-<model>.md` in the audit skill. Each result is a finding with a priority and changes no factor score. The SaaS and bookings checks are a beta.

Page planning changes the same way. A row with a business model picks that model's layout, and a page with a `pending` model or no row gets the general layouts, as before.

Scores stay comparable. An audit of a page with no model still produces the same facts, scores and anchor lines as 0.4.1. The repository keeps golden files made from the 0.4.1 release in `evals/0.5.0/golden/` to hold that line.

## Score sheets and compare

Score sheets keep their format. A 0.4.1 sheet still passes `score.py` and still goes to `/nca-conversion:cro compare`, which compares two audits only within one mode, one method and one set of anchors, as before. The plugin version recorded in a new sheet comes from the manifest's `version`, so it now reads 0.5.0.

One pair needs care: a homepage whose row names a business model, or a D2C product page audited as `landing`, with a before from 0.4.x and an after from 0.5.0. 0.5.0 scores some lines of such a page with its model's layout in mind, so set the two side by side and do not read the difference in score as a change. Since 0.5.1 the same goes for an About, Pricing, Case study or Contact page whose row names a business model, with a before from 0.5.0 or older.

## Checklist

- Install or update as usual. No setup step changes; the runtime from `/nca-conversion:cro setup` is the same. If you pasted allow rules from `setup --permissions`, run it again, because the rules name the version's folder.
- Keep your old briefs. Run `/nca-conversion:cro research` on one when you next work on that site, and answer the business and buying-path question.
- Keep your old audits. Run a new one when you want one; a page with no row is audited as before.
