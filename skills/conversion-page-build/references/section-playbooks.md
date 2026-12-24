# Section playbooks

Per-section execution, keyed by register. `page-architecture.md` already made the case for the
order and what each section depends on; this file starts from that decision and asks a narrower
question once per section: given this section's job, what does actually writing it look like in each of
the five registers in `../../audience-research/references/register-profiles.md`?

Read the brief's Register line once, then for every section below read only that one row. The other
four rows are what a page in a different buying situation would need — not alternatives to weigh,
and not five tones on one construction. Where a row says a section is built differently rather than
voiced differently, that's the point: the framework decided what the section proves, and the
register decided what artifact proves it, and those are two different decisions.

Each section starts with **Must accomplish** and **Must not do** — the framework-level verdict,
true regardless of register — and then the five-register table. Two sections, Repeating the action
and A visual for every section, are rules that run across the whole page rather than jobs inside one
section, so they carry no register table. Where a register changes any rule below, the output says
so in one line in the deck's `Register notes`, and the user decides per page.

## Header

**Must accomplish:** tell the visitor where they are and how to act, using as few slots as the page
type allows. A landing page keeps the logo and the one button, plus a phone number where the business
takes calls, with no menu that leads off the page. A homepage or service page keeps standard
navigation, because its visitors are still finding their way. The slots a deck uses are the logo, the
one button, the phone number and, on those two page types, the menu.

**Must not do:** put links in a landing page's header that lead away from the offer, hide the button
the hero and the closer repeat, or strip a homepage's navigation to make it look like a landing page.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | The logo with the company name written in full, the one button worded as the next step, and a phone number where a person answers. Formal throughout; the button names what happens next rather than a generic ask. |
| Technical / industrial | The logo and a button that names the document or the technical conversation it leads to, with a direct line to the desk that answers technical questions. On a homepage or service page the navigation keeps an entry for datasheets and downloads. |
| Consumer / lifestyle | The logo and one plain action button, with the price or the free part visible where it fits. A simple booking or buying route matters more here than a phone number. |
| Mission / nonprofit | The logo and one button for the audience this page serves. A homepage keeps standard navigation with a route per audience, never one donate button asked of every reader. |
| Direct-response | The logo and the one commanded button, nothing else: no menu, no links off the page. A homepage or service page keeps its standard navigation, as the rule above says. |

## Hero

**Must accomplish:** state discomfort, vision and path as one compressed claim specific enough to
survive the "now you can…" test (mentally prefix the line — if what follows names a concrete new
ability the reader didn't have before, it passes; if it only redescribes a feature, rewrite it), and
match whatever the traffic source already promised this specific visitor.

**Must not do:** promise a vision bigger than Problem and Outcome can actually earn back further
down the page, or let a second, equally-weighted call to action compete with the primary one above
the fold.

**The build:** the headline, the subheadline, the two proof slots and the button are built in
`../../hook-lab/references/hero-build.md`. This section sets what the hero must do; that file says
how to write it.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | States the promise in credentials-adjacent terms: plain and specific, with a named consequence and the proof beside it. Formal address from the first line; a single informal slip here costs more than the rest of the page reads well, per that register's Formality failure mode. A rule this register softens, such as stacked benefit lines or urgency, is written in the deck's `Register notes`, one line each, never softened silently. |
| Technical / industrial | Leads with a specification-shaped claim — a figure, a standard, a named use case — rather than an emotional beat. The practitioner is scanning for relevance to his job before he's scanning for how anything feels. |
| Consumer / lifestyle | The vision beat is sensory and present-tense, placing the reader inside the moment. Rhythm is legitimately doing argumentative work here, not just decoration. |
| Mission / nonprofit | Names the discomfort without describing the condition the organisation exists to relieve as a lever — no implied urgency, no rescue framing this early or anywhere else. |
| Direct-response | The full compressed promise stated as arithmetic where possible, short declaratives, fragments permitted. The loudest of the five heroes, and the only register where that volume is earned rather than a mismatch. |

## Problem

**Must accomplish:** state the discomfort in the ICP's own words from the brief's Voice of customer
section, specific enough that it would not fit a competitor's page unchanged.

**Must not do:** argue the reader out of their own account of their situation before showing you
recognize it — meet the frame the reader already holds rather than correcting it first — or stay
abstract enough that Outcome has nothing concrete to contrast against.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | States the problem as a business fact with a named consequence, not a feeling — even where the feeling is real and true. |
| Technical / industrial | States the problem as a constraint or failure mode inside the reader's own process, in the field's own terms. |
| Consumer / lifestyle | Names the frustration as a specific, personal, present-tense moment — second person, concrete. |
| Mission / nonprofit | Names the condition without naming the person by it — person-first, no pity framing, no case-not-person language. |
| Direct-response | States the problem bluntly in short lines, no hedging verbs — diagnosis stated before any prescription follows. |

This is the section that moves least across registers: a real frustration in the audience's own
words is close to register-neutral in *content*. What shifts is formality and polish, which is an
editing-pass difference, not an argument one — see `page-architecture.md`'s Problem entry for why.

**The pain section.** After a cold visitor's hero, this section is built in one of two ways. Problem,
Agitate, Solve: name the problem in the visitor's words, agitate it by showing what it costs while it
stays (the lost time, money or standing, as the brief records it), then solve it by pointing at the
offer as the way out. Or the old way set against the new one: how the visitor does it today, with its
costs, beside how the offer does it. Both end by handing over to Outcome. Warm visitors take proof
before pain (see `page-architecture.md`, Skeleton by awareness). Agitate only with costs the brief supports, never with a fear the page cannot back.
Example: a pump maintenance service. The old way: waiting for a breakdown, then calling whoever
answers. The new way: a fixed schedule and a named engineer.

## Outcome

**Must accomplish:** state a concrete, measurable-or-timeframed future state that matches Hero's
promise exactly, pitched one level above whatever the reader literally asked for — the outcome they
actually want, not the literal request on the intake form.

**Must not do:** state a soft, unfalsifiable claim ("save time," "grow your business") that resists
being wrong, or quietly shift the promise from what Hero already stated.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | States the outcome with its bounding condition attached — "in a market like this, within X weeks" — never a flat promise with no stated scope. |
| Technical / industrial | States the outcome as a spec-shaped result with the operating condition it holds under; an unqualified figure is read as the worst case and disbelieved. |
| Consumer / lifestyle | Shows one specific, picturable moment rather than a superlative — "you are in the water by nine" over "an unforgettable experience." |
| Mission / nonprofit | States the outcome at the scale the organisation actually delivers it, with attribution named — what the organisation contributed, not what happened around it. |
| Direct-response | States the outcome as a number attached to a period, spoken as arithmetic rather than adjective. |

## Solution

**Must accomplish:** name what this is clearly enough that a reader could say what they'd be buying —
product, intended buyer, and what clicking does — without yet explaining why it works.

**Must not do:** explain the mechanism here (that's the next section's job, not this one), or bury
the category behind a name so clever the reader can't tell what it is.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | Names the category plainly and formally. Specificity beats cleverness; a name that needs decoding costs trust before the offer is even understood. |
| Technical / industrial | Names it with the field's own term of art, even where that term is dense — the correct word is a competence signal, not a barrier, in this register. |
| Consumer / lifestyle | Names it in inviting, benefit-adjacent language rather than a category label. |
| Mission / nonprofit | Names the programme or service plainly, participant-first, without a commercial-sounding product name. |
| Direct-response | Names it as an ownable, methodology-named offer — naming the process raises perceived likelihood before Mechanism has explained anything. |

## Mechanism

**Must accomplish:** explain *how* the outcome happens, specific to this product, answering the
doubt the reader is actually carrying — not that this works in general, but that it works for
someone in their situation. Name the method specifically enough to be repeated back; a named process
raises believability even when the substance underneath a generic one would be identical.

**Must not do:** re-assert the outcome instead of defending it, or explain the mechanism in
vocabulary that reads as jargon rather than as a competence signal in the register you're writing
for — the Mechanism section is where an unearned technical term costs the most.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | Explains the mechanism as a documented, named process with credentials behind it — proof-adjacent, not colorful. |
| Technical / industrial | Full specification depth — tables, tolerances and diagrams outrank prose wherever the content is genuinely tabular. |
| Consumer / lifestyle | One clear sentence of *why it works*, not a technical breakdown — over-explaining here flattens the feeling the page is selling. |
| Mission / nonprofit | Shows how the intervention actually reaches the person it's for, traceable end to end from input to result. |
| Direct-response | Named, numbered, walkthrough-style — the strongest proof this register has is showing exactly how the outcome gets produced, because it's the one form a competitor can't cheaply fabricate. |

## Value stack

**Must accomplish:** itemize what's actually inside the offer so price gets judged against something
concrete, and anchor legitimately — against a comparable alternative's cost, the cost of the status
quo, or what the pieces would cost separately. Each bonus, where bonuses exist, should close one
specific objection from the brief rather than pad the list.

**Must not do:** inflate a stated value past what's defensible, or force a "stack" framing onto a
register whose buyer does not evaluate offers that way.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | A scope table — included, excluded, priced or scoped per line. Anchors against a stated cost of inaction, never a crossed-out "total value" figure, which reads as a device in this register. |
| Technical / industrial | A specification or compatibility matrix. The "stack" here is the spec sheet itself, not a value narrative laid over it. |
| Consumer / lifestyle | "What's included," shown with specifics and photography, stacked by benefit rather than by dollar figure. |
| Mission / nonprofit | No stack framing at all. Tiered participation with a concrete stated allocation per level (for instance "$50 provides X") — a value comparison here reads as commercial pressure on a cause. |
| Direct-response | The full theatrical stack — itemized components, stated values, total-value-then-price reveal, anchored against a named alternative. |

This is one of the three sections — with Guarantee and CTA — where the register difference is a
different construction, not a different tone on one construction. See `page-architecture.md`'s Value
stack entry for why a mismatch here is a wrong-argument failure rather than an editing one.

## Compare

**Must accomplish:** set the offer against the alternatives the buyer is really weighing: competitors,
and the status quo (doing nothing, doing it by hand, staying with the current supplier). Every claim
in the comparison is checkable by the reader, from public information or from proof on the page. Pick
the rows the buyer cares about, in the buyer's terms.

**Must not do:** name a competitor on a claim the page cannot prove, compare against a rival nobody
would pick, or list rows the offer wins every time, which reads as a device rather than a comparison.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | A plain table of criteria with a stated basis for each cell. The status quo row states what staying put costs. A rival is named only where the fact is public and dated. |
| Technical / industrial | A matrix in the same units across the alternatives, with the operating condition stated. Competitor figures come only from their published datasheets, with the document named. |
| Consumer / lifestyle | A short side-by-side of what the buyer gets here against the usual alternative or doing it alone, in plain benefits, with no rival named. |
| Mission / nonprofit | Compares approaches, never organisations: what happens with the cause left unaddressed against what this programme does, with attribution named. No competitor appears. |
| Direct-response | A head-to-head table of the offer against the named alternative and against doing it alone, every row backed by something the reader can check. |

## Proof

**Must accomplish:** corroborate the Mechanism and Value stack claims with evidence from outside the
seller's own copy, positioned next to the specific claim it backs rather than swept into one block.

**Must not do:** run an unattributed testimonial (missing name, role or company), or present a
best-case result as though it were typical without saying so.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | A named person with a checkable role and employer; a document the reader can inspect without contacting anyone. Proof by adjective doesn't count. |
| Technical / industrial | Datasheets, cited test-standard designations, tolerance ranges. A testimonial standing in this slot reads as a substitution for missing data, not as weaker proof. |
| Consumer / lifestyle | Real photography, reviews with visible volume, recency and platform — not a curated wall of five-star quotes, which reads as filtered. |
| Mission / nonprofit | Both an individual, dignity-consented account and a figure with a denominator — one alone reads as either deflection or as compliance with no human referent. |
| Direct-response | Numbers with a mechanism attached — dated screenshots, denominators shown next to percentages, a stated method the reader could rerun. |

This section carries the most detailed register treatment in the whole plugin because
`register-profiles.md` gives Proof its own fully worked dimension per archetype — read that
dimension in full before writing this section; the table above is a pointer into it, not a
replacement for it.

## Team

**Must accomplish:** put a person on the page: the founder's or the team's story, with real names and
photos, saying who they are, why they do this work and what they have done that the buyer can check.

**Must not do:** use stock faces, invented names or a vague "our experts" line. A missing name or photo
is a `[NEEDED: <what>]` gap, reported, never filled.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | Named people with titles and checkable credentials, a plain portrait each, formal address. The story is short and factual. |
| Technical / industrial | The engineers who will do the work, with their discipline and qualifications, photographed on site or at the bench rather than in a studio. |
| Consumer / lifestyle | The founder's story in the first person, with candid photos taken where the work happens. |
| Mission / nonprofit | The people who deliver the work and the leadership, named. People the work serves appear only with their consent, never as a pity frame. |
| Direct-response | The founder's story as the reason behind the offer, with a real photo and the results they can show. Short, and followed by the button. |

## Objections

**Must accomplish:** run the brief's ranked Objections list through the chain in
`objection-to-belief.md` — surface objection, hidden objection, belief shift, proof — and resolve
the load-bearing ones on the page itself, not only in the FAQ.

**Must not do:** answer the surface objection while leaving the hidden one untouched (the classic
miss: answering "how much does it cost" while the real objection was "will my team actually use
this"), or manufacture an objection the reader never carried just to have something to resolve.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | Lets the proof already on the page imply the shift. Never narrates "you might be thinking X" — the narration itself reads as a technique being run on the reader in this register. |
| Technical / industrial | Resolves via a specification or compatibility answer, not reassurance language — "it connects to your ERP version" beats "don't worry, integration is easy." |
| Consumer / lifestyle | Can name the doubt directly and answer it in the same breath, conversationally. |
| Mission / nonprofit | Addresses only what a genuine participant or funder would actually ask, in a tone that is never defensive. |
| Direct-response | States the objection out loud, reframes it bluntly, attaches proof immediately after — the full chain visible on the page in that order. |

## Guarantee

**Must accomplish:** reverse a stated, concrete risk with terms a reader could actually hold the
business to, sequenced after Proof and Objections so it reinforces a case already made rather than
compensating for one that wasn't.

**Must not do:** offer a generic "satisfaction guaranteed" with no conditions, or promise terms the
business could not sustain if a real fraction of buyers invoked them.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | States commitment mechanics plainly instead — what happens after submitting, when, and the exact point of commitment. Per that register's CTA-directness dimension, an ambiguous commitment point costs more here than a modest guarantee would. |
| Technical / industrial | An SLA-shaped guarantee tied to a measurable term where the category supports one, or none at all where it doesn't — a vague guarantee is worse than none in this register. |
| Consumer / lifestyle | A plain, unconditional refund window, stated simply, no legalese. |
| Mission / nonprofit | Not a commercial "guarantee" — a transparency commitment (how funds are used, what gets reported) does the equivalent trust-building work without pricing the cause. |
| Direct-response | Explicit, structural risk reversal with its conditions and duration stated — part of the offer's architecture, never a footnote. |

## CTA

**Must accomplish:** ask for one action, worded as the outcome of clicking rather than the mechanics
of the click, repeated at natural stopping points — matched to how this buyer actually decides
(alone in one sitting, brought to someone else first, or arriving at different depths of interest).

**Must not do:** run several competing, equally-weighted primary actions, or label the button with
the mechanics of the click ("Submit," "Click Here") in the slot where the outcome belongs.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | One action, in the same words every time. Most buyers here have to bring this to someone else first, so a lower-commitment second option beside the button is a departure from the one action: write it in the deck's `Register notes` (the rule, what changed, why), and the user decides per page. |
| Technical / industrial | One action per page, with the button naming the document or conversation it leads to. Gate the application support, never the specification itself. Entry points at different depths, each labelled (datasheet, sample, engineer call), depart from the one action: write them in the deck's `Register notes`, and the user decides per page. |
| Consumer / lifestyle | One obvious, low-friction action, with the price visible before the click. |
| Mission / nonprofit | One action per page, with the path chosen for the audience the page serves. Where one page must carry several parallel, non-competing paths (donate, volunteer, refer, request support), that is a departure from the one action: write it in the deck's `Register notes`, and the user decides per page. Never one donate button asked of every reader regardless of why they came. |
| Direct-response | One commanded action, with its explicit risk reversal stated right beside it. |

## FAQ

**Must accomplish:** answer real, lower-priority objections that Objections didn't resolve, plus the
category-standard questions a search or AI-answer surface would expect this kind of page to cover.

**Must not do:** pad the section with unrelated trivia that does no persuasive work, or answer a
question in a way that contradicts what the Objections section already resolved.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | Formal question phrasing; answers cite the same checkable artifacts Proof already used. |
| Technical / industrial | Questions phrased the way a practitioner actually asks them; answers as specification-precise as the Mechanism section. |
| Consumer / lifestyle | Conversational question phrasing, short answers. |
| Mission / nonprofit | Questions a genuine participant or funder would actually raise; answers held to the same dignity standard as the rest of the page. |
| Direct-response | Blunt question phrasing, short numbers-forward answers. |

Mark the section up as `FAQPage` schema where the platform supports it. That's a technical-SEO
decision, not a register one — every archetype benefits from it equally, and `conversion-page-audit`
checks for it independently of anything in this file.


## Closer

**Must accomplish:** build the closer as a mini hero: a benefit headline, three to five bullets of what
the buyer gets, stacked proof, the doubt reducers and the form or button. It repeats the promise, the
proof and the ask after the FAQ, and adds no new argument. Urgency comes only from real reasons: quick
results, the cost of waiting, a real limit on capacity or dates. What urgency may become in each
register is the "Time and urgency" column of the Register translation table in
`../../hook-lab/references/hero-build.md`.

**Must not do:** invent scarcity (a countdown, "only a few left", a deadline the business does not
keep), or raise a claim or an objection the page has not already dealt with.

| Register | Execution |
|---|---|
| Conservative B2B (DACH) | The headline states the outcome as a plain fact. The bullets are factual lines, each with its proof. A real capacity or date is named once, if there is one. The button carries the same words as every other. |
| Technical / industrial | The headline is the specification-shaped result. The bullets are the deliverables in specification terms. Urgency is only a dated fact such as a lead time. The button names the document or the technical conversation. |
| Consumer / lifestyle | A sensory headline and short bullets. A real season, booking window or remaining stock is said once, with the price visible beside the button. |
| Mission / nonprofit | The headline names the change made. The bullets say what a gift or some time does, per audience. A real deadline comes with its reason. One path per audience, and no rescue framing. |
| Direct-response | The outcome stated outright, with up to five bullets. A real deadline, cap or dated price step is kept, and the guarantee sits beside the button. |

## Repeating the action

The page asks for one action, and that same button follows nearly every major section. The hero and
the closer always carry it, and no two sections in a row go without it (the header aside), so a visitor
is never more than one section away from the button.

- Each repeat is the same action with the same label. Inside a tested variant, every button carries
  that variant's words.
- Each button goes where the others go: every repeat goes to the same place, and on a page with a form,
  every button leads to the form. A button that opens a pop-up, a calendar or another page the form does
  not use is a second action. One layout is an exception: on a bookings contact page with online
  booking the button books, and a question form with its own send button sits below it for people who
  are not ready.
- The doubt reducers sit under every repeat (in a deck, `cta.fud`), each time naming the same
  commitment point. The reader decides at the moment of the click, so the answer to the worry that
  stops it has to be there.
- Proof sits beside each repeat (see `proof-library.md`, Where proof goes).

Repeating the one action is not a second action: the CTA playbook's one-action rule still holds, and a
link to anything else is still an exit.

## A visual for every section

Every section names its visual: what it shows and why it is there. The visual is the real product, the
real outcome or the real people, never stock, and it earns its place by carrying part of the section's
argument (a result shown, a process drawn, a person met). In a copy deck every section other than the
header and the FAQ carries a `visual` line. A section that is better as plain text writes `none` and
the reason in that line, so the line is still there and the choice can be read. The header and the FAQ
carry no visual line. A visual the brief or the client cannot supply is a `[NEEDED: <what>]` gap,
reported.

The reason is practical: a wireframe drawn from a text-only deck comes out text-only. Naming the visual
at the copy stage means the page reaches design already showing something.

Example: a payroll tool for restaurants. The pain section's visual: the real rota screen with the
overtime mistake circled, because the buyer recognises their own Monday morning in it.
