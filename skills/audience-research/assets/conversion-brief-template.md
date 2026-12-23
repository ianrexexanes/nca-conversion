# Conversion Brief template

This is the artifact `audience-research` writes and every downstream skill reads. Copy it, fill
every section, and treat gaps as findings rather than as formatting to clean up before delivery.

> **A section that cannot be filled is written as `NOT ESTABLISHED — <what it would take>`, never
> deleted.** Deleting an empty section hides the gap. The brief exists to record what is known and
> what is not; a missing section reads as "not researched," while `NOT ESTABLISHED` reads as
> "researched, and here is the specific unanswered question." The second is the one that gets
> unblocked. Write it even when the answer is boring — "NOT ESTABLISHED — client has not shared
> churn data; would need a CRM export."

The filled example below runs through all fourteen sections as one coherent brief for a single
fictional company, **Lindero Systems**, a fictional B2B inventory-forecasting software vendor
selling into mid-market manufacturers. Lindero Systems does not exist. Replace every line of the
example with your own client's material — nothing in this file is real research.

The brief carries its own frontmatter when filled. It is not this file's frontmatter — this file
is a template being read, not a brief being written — so the shape is shown as a fenced block:

```yaml
---
type: note
author: <researcher>
project: <client / project name>
date: <YYYY-MM-DD>
register: <one of the five archetypes — see Register section below>
tags: [conversion-brief, audience-research]
---
```

---

## Page modes and keywords

**Establishes:** for each page, its mode (Search or Direct, or pending) and, for a Search page, the
keyword research behind it, recorded once per language: the keyword, its variants, its volume and
difficulty, the tool that produced them and the date they were checked. The plugin never picks a
keyword; the user decides whether one can be won.

| Page | Language | Mode | Keyword | Variants | Volume | Difficulty | Tool | Date checked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| <page> | <language> | <Search, Direct or pending: keyword research> | <keyword> | <spelling variants> | <monthly volume> | <difficulty> | <tool> | <YYYY-MM-DD> |

**Failure mode of leaving it thin:** a Search page written before its keyword is settled gets
rewritten when the keyword changes, and a keyword nobody recorded cannot be checked later against
where it sits on the page.

**Filled example — Lindero Systems:**

| Page | Language | Mode | Keyword | Variants | Volume | Difficulty | Tool | Date checked |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Inventory forecasting service page | English | pending: keyword research | inventory forecasting software (proposed by the client) | NOT ESTABLISHED | NOT ESTABLISHED | NOT ESTABLISHED | NOT ESTABLISHED | NOT ESTABLISHED |
| Plant-manager outreach landing page | English | Direct | none | none | none | none | none | none |

`NOT ESTABLISHED — keyword research has not run for the service page; would need a volume and
difficulty export from a keyword tool, or the client's own result, before any copy is written.`

## Traffic and awareness

**Establishes:** for each page, where the visitors come from, how aware they are of the problem
(cold awareness is problem-aware: they feel the problem but do not know a fix exists; warm
awareness is solution-aware: they know solutions exist and are comparing), and their temperature
(cold, warm or hot) with the offer that suits it. Awareness and temperature are two separate
answers; neither is read off the page's mode. The offer follows the temperature: a small first step
for cold, a deeper one for warm, the paid step itself for hot.

**Failure mode of leaving it thin:** awareness decides the hero and whether pain or proof comes
first, and temperature decides how big the first ask can be. Without them a page asks a cold reader
for the paid step, or hands a hot reader a small free one and loses them.

**Filled example — Lindero Systems:**
Service page: organic search, warm awareness (the reader already knows forecasting tools exist),
temperature warm, so the offer that suits it is a guided look at the product with their own data.
Outreach landing page: sent by the sales team to plant managers, cold awareness, temperature cold,
so the offer that suits it is a short, free first step, such as a stockout-risk review of one
product line, and never a demo booking.

## Business model and buying path

**Establishes:** for each page, what the business sells (its business model) and how its customers
buy (the buying path), with the page goal and success measure the path sets. The buying path is how
the purchase is made; how the visitor reaches the page belongs in `## Traffic and awareness`. The
two are separate answers. The buying path sets the end goal and the measure. The temperature in
`## Traffic and awareness` still sizes the first ask: a small first step for cold, a deeper one for
warm, the paid step for hot. A tender or committee buyer who arrives cold gets the smallest
committee-ready item. One row per page; a group of pages may share a row, and one site can mix
buying paths.

Business model is one of `B2B services and lead-gen`, `D2C e-commerce`, `SaaS and sign-up`,
`Bookings and enrolments` or `pending`. Buying path sets the defaults below; the row records
the page goal and success measure that follow from it. The page goal is the goal the buying path
sets, not the first ask. Temperature sizes the first ask, which is recorded with the temperature in
`## Traffic and awareness`: a cold page first asks for a smaller step toward the page goal.

| Buying path | Page goal | Success measure |
| --- | --- | --- |
| `On the spot` | Buy now | Sales |
| `Sign up alone` | Start a trial or sign up | Sign-ups |
| `Book a date` | Book or enrol | Bookings |
| `Through a salesperson` | Book a call | Leads |
| `Tender or committee` | A low-commitment item the buyer can take to the committee | Reach and frequency among the target titles, leads reported beside it |
| `pending` | NOT ESTABLISHED | NOT ESTABLISHED |

| Page | Business model | Buying path | Deal size | Cycle length | Page goal | Success measure | Risk flags |
| --- | --- | --- | --- | --- | --- | --- | --- |
| <page> | <one of the five model values> | <one of the six path values> | <typical deal size, for B2B> | <how long a sale takes, for B2B> | <the ask> | <what counts as success> | <label and reason, or none> |

**Rules:**
- An answer of "both" or "don't know" is written as `pending`. A `pending` path gets
  `NOT ESTABLISHED` for the page goal and the success measure, never a default of leads, because a
  guessed goal gets built into the page and measured against the wrong thing.
- When the buying path is `Tender or committee` and the page goal is a form lead (a lead form, a
  call or demo booking), or the live page still asks for one while the row's page goal is already
  the committee item, the row's Risk flags cell carries
  `HIGH RISK: form-lead goal for a tender or committee buyer`, followed by the reason: buyers who
  buy through tenders rarely fill a cold lead form; measure reach among the target titles and
  report leads beside it. In the second case, name today's ask beside the label, and take the label
  out once the page no longer asks for it.
- Deal size and cycle length are asked for B2B; for the other models write `none`.

**Failure mode of leaving it thin:** the page asks for the wrong thing and is measured by the wrong
number. A page for a committee buyer that pushes a cold "book a call" looks like a failure on
leads while it may be doing its job on reach, and a page that assumes leads when the business sells
on the spot never gets the sales measure it needs.

**Filled example — Lindero Systems:**

| Page | Business model | Buying path | Deal size | Cycle length | Page goal | Success measure | Risk flags |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Inventory forecasting service page | B2B services and lead-gen | Through a salesperson | mid-sized annual licence | a few months, with a pilot first | Book a call | Leads | none |
| Plant-manager outreach landing page | B2B services and lead-gen | Through a salesperson | mid-sized annual licence | a few months, with a pilot first | Book a call (first ask: a free stockout-risk review of one product line) | Leads | none |

A general tender example, for a firm selling to public-sector buyers (an archetype, not a client):

| Page | Business model | Buying path | Deal size | Cycle length | Page goal | Success measure | Risk flags |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Procurement-team landing page | B2B services and lead-gen | Tender or committee | large multi-year contract | set by the tender calendar | A low-commitment item the buyer can take to the committee | Reach and frequency among the target titles, leads reported beside it | none |
| Same page, live, with a call button today | B2B services and lead-gen | Tender or committee | large multi-year contract | set by the tender calendar | A low-commitment item the buyer can take to the committee | Reach and frequency among the target titles, leads reported beside it | HIGH RISK: form-lead goal for a tender or committee buyer: the page asks for a call today, and buyers who buy through tenders rarely fill a cold lead form; measure reach among the target titles and report leads beside it |
| Same page with a lead-form goal | B2B services and lead-gen | Tender or committee | large multi-year contract | set by the tender calendar | Book a call | Leads | HIGH RISK: form-lead goal for a tender or committee buyer: buyers who buy through tenders rarely fill a cold lead form; measure reach among the target titles and report leads beside it |

## ICP

**Establishes:** the company profile the offer is built for — size, sector, buying structure, and
the trigger that puts them in-market. Not a persona; personas are the people inside this company.

**Failure mode of leaving it thin:** every downstream skill inherits whatever ICP is here without
re-checking it. A vague ICP ("mid-sized companies that need better software") lets offer design and
page copy each quietly narrow it differently, and the page ends up arguing to no one in particular.

**Filled example — Lindero Systems:**
Manufacturers running discrete or batch production, 80–400 employees, on-premise or hybrid ERP
(SAP Business One, NetSuite, or a spreadsheet-plus-ERP hybrid), no dedicated demand planner on
staff. In-market trigger is a stockout or overstock event bad enough that it reached a director's
desk — not a routine software refresh. Company is past the stage where a spreadsheet was tenable
but has not yet budgeted for an enterprise planning suite.

## Personas

**Establishes:** who inside the ICP actually reads the page, in what role, and who else has to
sign off. A committee sale needs every seat in the room named, not just the champion. Name the path each one takes to the page.

**Failure mode of leaving it thin:** a page written for the champion alone stalls in procurement,
because nobody wrote anything the approver needed. This is the single most common cause of a page
that reads well and converts at zero on a considered purchase.

**Filled example — Lindero Systems:**
Primary — Operations Director, mid-40s, owns the P&L line the stockout hit, technically literate
but not a planner, evaluates on "will this actually get used" more than feature count. Secondary
— Controller or CFO, signs the check, reads for total cost and integration risk, never sees the
top of the page, goes straight to pricing and the security page. Tertiary — whoever currently
runs the spreadsheet, usually a supply chain coordinator, quietly threatened by the purchase and
capable of talking the Director out of it if the tool looks like it replaces rather than assists.

## Problems, ranked

**Establishes:** the ICP's problems in the order they actually decide the purchase, not the order
a features list would present them. Ranking is the point — an unranked list lets the page argue
its favorite problem instead of the reader's.

**Failure mode of leaving it thin:** copy built off an unranked list over-indexes on whichever
problem is easiest to write about, which is rarely the one that closes the sale.

**Filled example — Lindero Systems:**
1. Stockouts on top-selling SKUs during demand spikes — direct revenue loss, the trigger event.
2. Overstock tying up working capital on slow movers — CFO's problem, surfaces in the budget
   conversation even when it didn't trigger the search.
3. Planning currently lives in one person's spreadsheet — a bus-factor risk nobody names out loud
   until asked directly.
4. Manual reconciliation between the spreadsheet and the ERP eats a day a week — real but never
   the reason anyone searches; only surfaces once they're already evaluating.

## Voice of customer

**Establishes:** the actual words the ICP uses for their own problem, pulled from reviews, sales
call notes, support tickets, or forums — not the vendor's internal terminology translated into
what sounds like customer language.

**Failure mode of leaving it thin:** copy written in vendor vocabulary reads as accurate and
converts as foreign; the reader recognizes the problem but not the words, and recognition is what
makes a headline stop a scroll.

**Filled example — Lindero Systems:**
From sales call notes: "we keep guessing and getting it wrong," "it's all in Dana's head," "we
either run out or we're drowning in it." From a G2-style review of a competitor: "finally stopped
finding out about a stockout from an angry customer." Note the recurring frame — reactive
discovery ("finding out"), not proactive planning — which the vendor's own internal language
("demand forecasting accuracy") never uses.

## Competitive landscape

**Establishes:** who the ICP actually compares this offer against, including "do nothing" and
"keep the spreadsheet," which are real competitors and usually the strongest one.

**Failure mode of leaving it thin:** a competitive section that only names other named vendors
misses the comparison that actually happens in the buyer's head, and differentiation built against
the wrong competitor argues a point nobody was contesting.

**Filled example — Lindero Systems:**
Named competitors: two enterprise planning suites (too expensive, too slow to implement for this
ICP — 6+ month rollouts) and one direct competitor at a similar price point (weaker ERP
integration, per sales team's win/loss notes). Unnamed competitor, and the real one: the existing
spreadsheet, which costs nothing incremental and requires no committee approval. Any page that
doesn't out-argue "just keep doing what we're doing" loses regardless of how it stacks against the
named vendors.

## Differentiation

**Establishes:** the specific, defensible reason to choose this offer over the alternatives named
above — mechanism, not adjective. What does it actually do differently, and can the claim survive
a reader who checks it.

**Failure mode of leaving it thin:** differentiation stated as a quality ("more accurate," "easier
to use") rather than a mechanism is unfalsifiable and every competitor claims the same adjective,
so it persuades nobody and gives an auditor nothing to verify.

**Filled example — Lindero Systems:**
Native two-way sync with the three ERPs that cover 70% of this ICP (per the ICP section) with no
middleware layer — the named competitor requires a separate integration tool, which is the actual
source of its longer, more expensive rollouts. Mechanism: forecasts recompute directly against ERP
inventory movements rather than a nightly batch export, so the Director sees a stockout risk the
same day the sell-through spikes rather than the next morning.

## Objections

**Establishes:** the specific reasons this ICP does not buy, ranked, each paired with what would
actually resolve it — not a generic FAQ list assembled after the copy is written.

**Failure mode of leaving it thin:** an objections section that lists surface questions ("how much
does it cost") misses the load-bearing one underneath ("will my team actually use this instead of
the spreadsheet"), and a page can answer every listed objection and still fail on the real one.

**Filled example — Lindero Systems:**
1. "We tried a planning tool before and nobody used it" — resolved by workflow proof (screenshots
   of the actual daily view), not a features list.
2. "Our ERP is old / heavily customized, will this even connect" — resolved by naming the specific
   ERP versions supported and a stated fallback for unsupported customizations.
3. "This is Dana's job, are we replacing her" — never answered on the page directly; this is a
   sales-conversation objection, and the page should avoid language that reads as job-replacement.
4. Price, always last — this ICP does not lead with budget, per sales notes; the Controller
   persona raises it, not the Director.

## Proof available

**Establishes:** what evidence the client can actually produce today — named customers, numbers
with a source, case studies, certifications — scoped to what is real and checkable, per the
register's proof requirements.

**Failure mode of leaving it thin:** a proof section padded with claims the client cannot back
sets up page copy that fails the moment a reader checks it, and per the register rules a single
unbackable claim discredits every checkable one beside it.

List each item in a table: the item, its source, whether it may be shown, and where it goes on the
page. Where it goes is `prooftop`, the strip, beside a button or the wall. An item with no source,
or one the client has not cleared, is a gap and never a table row to fill by guessing.

| Item | Source | May be shown | Where it goes |
| --- | --- | --- | --- |
| Reference customer quote, Operations Director | Client, quote cleared with role and company | Yes | The wall |
| Reference customer quote, second customer | Client, quote cleared with role and company | Yes | Beside a button |
| Reference customer quote, third customer | Client, quote cleared with role and company | Yes | The strip |
| Before/after stockout-rate case study | Client's analytics, stated measurement period | Not yet: method unconfirmed | The wall, once confirmed |

**Filled example — Lindero Systems:**
Available: three named reference customers willing to be quoted with role and company (Operations
Director titles, matches the persona), one before/after stockout-rate case study with a stated
measurement period. Not available: no third-party audited results, no published benchmark against
the named competitor. `NOT ESTABLISHED — client has not confirmed whether the case study's
stockout-rate figure was measured the same way before and after; would need the underlying method
from their analytics team before it can be published as a comparable number.`

## Visual inventory

**Establishes:** the real images the page can use: product shots, screenshots of the working tool,
photos of the team, and where each one is kept. Stock images are not part of the inventory.

**Failure mode of leaving it thin:** a page designed before anyone knows which real images exist
ends up filled with stock photos that prove nothing, or with placeholders that never get replaced.

**Filled example — Lindero Systems:**
Available: screenshots of the daily forecast view and the stockout-risk list, taken from the live
product by the client's product team; a team photo of the customer-success group. Not available: a
photo of the Operations Director persona's own site. `NOT ESTABLISHED — client has not confirmed a
customer may be pictured; would need written clearance from the reference customer before any photo
of their plant is used.`

## Register

**Establishes:** which of the five archetypes this brief commits to, chosen once here and
inherited unchanged by every downstream skill. See `../references/register-profiles.md` for the
full profiles, their failure modes, and the "Signals it's the right pick" test for each.

The five, byte-exact: `Conservative B2B (DACH)`, `Technical / industrial`, `Consumer / lifestyle`,
`Mission / nonprofit`, `Direct-response`.

**Failure mode of leaving it thin:** an unset or vaguely stated register lets each downstream skill
pick its own, which produces a page that is internally inconsistent — per the register profiles,
a page written in two registers cannot be defended at all, where a page written entirely in the
wrong one at least can be.

**Filled example — Lindero Systems:**
`Technical / industrial`. Signals matched: the buyer (Operations Director) personally answers for
the choice, the sale runs through ERP compatibility checks that function like a qualification
process, and the Controller and Director are different people asking different questions. Not
`Conservative B2B (DACH)` — sales cycle is weeks, not the months that register assumes, and there
is no formal-address language market in play (US/English-speaking ICP). Not `Direct-response` —
the Controller persona has to approve the spend, which the register profile calls a disqualifying
test on its own.

## Open and unconfirmed

**Establishes:** every question raised in the sections above that is not yet answered, in one
place, so a reader does not have to re-scan the whole brief to find every `NOT ESTABLISHED` line.
A brief written without the NotebookLM route lists the skip here: `- NotebookLM: skipped, because <reason>.`

**Failure mode of leaving it thin:** open items scattered only inline get missed by whoever picks
up the brief next; a single consolidated list is what actually gets closed before the page ships.

**Filled example — Lindero Systems:**
- NotebookLM: skipped, because no notebook of sources was shared.
- Case study measurement method for the before/after stockout figure (see Proof available).
- Whether the Controller persona ever visits the page directly or only sees a forwarded PDF —
  changes whether the pricing page needs to stand alone.
- No confirmed data on how much of the ICP is on NetSuite versus SAP Business One versus a
  spreadsheet hybrid; differentiation claim in this brief assumes the sales team's estimate is
  representative and has not been checked against a larger sample.
