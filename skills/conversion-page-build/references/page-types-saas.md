# Page types: SaaS and sign-up

**Beta (0.5.0).** Say in the page plan and in your reply that this layout is a beta. Sign-up or trial start, Product or features, Customer stories, About and Contact are thinnest: they rest mostly on the plugin's own frameworks.

The Sources links are for readers; do not open them during a run.

Use this file when the page's row in the brief names `SaaS and sign-up`. Run the page's entry in order, then
apply the variant for the row's buying path. Entries are written for `Sign up alone`. A long-form landing page
keeps `page-architecture.md`; a page with no entry uses `page-types.md`.

A section line gives the deck section, the playbook in `section-playbooks.md` and how much the register changes
it. A line with no deck section is a screen in the product: plan it, write no copy deck. The default register is
`Direct-response`; the brief's own register wins.

For cold visitors swap proof and pain ("Skeleton by awareness" in `page-architecture.md`).

On every page here:

- **Button.** One main button, same words at every repeat, leading to the sign-up page or the page's own form,
  else the calendar, else the contact page. Other routes are text links.
- **Terms under the button.** One short line under every button that starts or buys: what is free and for how long, the price that
  follows or what decides it, whether a card is needed and how to leave.
- **Header.** Logo, a short menu with Pricing (plus Docs for a developer tool), the button and a quiet "Log in" text link. `page.role` is
  `homepage` for the homepage and `service` for every other page, which all keep the menu.
- **Product on view.** A real screen (for a developer tool, real code counts as one) or a short silent clip, never stock or an invented screen.
- **Closer.** The hero in small: three to five bullets, one proof, the button.
- **Proof.** It names a person, company, review platform or document the reader can check.
- **Truth.** Counts, ratings, limits, deadlines and old prices appear only when true and current.
- **Block count.** Only the product or features page aims for four to eight value blocks. Elsewhere report the
  deck check's warning; never pad or drop a block.
- **Gaps.** What the brief cannot supply is `[NEEDED: <what>]`, never made up.

## What the page asks for, by buying path

| Buying path | The button asks for | Never |
| --- | --- | --- |
| `Sign up alone` | The account, the trial or the free plan | A sales call before the trial |
| `Through a salesperson` | A short call or demo about the team's own rollout, saying what happens on it | A bare "contact us" |
| `Tender or committee` | Something the buyer can take to the committee: a security and data sheet, a price sheet, a reference case | A cold demo booking |
| `Book a date` | A date for the demo or the setup session | A form with no date behind it |
| `On the spot` | The plan at checkout, with the price shown before the click | A price on request |
| `pending` | Nothing yet: ask which path fits | A sales call as the default |

Cold visitors can get a smaller first step the product really has. A path an entry's variants do not list
changes only the ask.

## Homepage

**Walks in:** people comparing tools, from ads, listings and search, and users coming to log in.
**Has to walk out:** signing up, or on their kind of user's page.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As above.
2. **Hero** (deck `hero`; playbook Hero; register medium). Headline: the outcome and who it is for. Then what it does and how long setup takes. The button, with the starting price or free plan in its terms line. A real screen. Two proofs, such as a sourced rating and the user count, beside the no-card note where no card is needed.
3. **Proof** (deck `proof`; playbook Proof; register high). Named customers, the sourced rating and one quote with a result.
4. **Problem, kept short** (deck `pain`; playbook Problem; register low). The job as done today and what it costs, in the buyer's words.
5. **What gets done** (deck `value`, the first blocks; playbooks Outcome and Solution; register low). A block per main job: the result as heading, a real screen, a text link to its feature page.
6. **Routes by user** (deck `value`, the next blocks; playbook Solution; register low). Only for kinds of user that have their own page: a block each, with its result and a link to that page.
7. **Fits what you have** (deck `value`, the last block; playbook Solution; register low). Data in and out, connected tools and where data is kept, with a link to the full document.
8. **Compare** (deck `compare`; playbook Compare; register high). Only where the brief shows buyers comparing: beside another tool and doing it by hand. Every cell checkable.
9. **How it works** (deck `how`; playbook Mechanism; register medium). Three or four steps from sign-up to the first result, with a time the product keeps.
10. **Team** (deck `team`; playbook Team; register medium). Who builds and supports it, with real names and photos.
11. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Real objections: after the trial, the card, cancelling, moving data in, getting the team to use it.
12. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The outcome and the reason to start now.

### Buying-path variants

- **`Sign up alone`**: warm visitors get the form in the hero, and every button leads to it.
- **`Through a salesperson`**: the hero asks for the call and How it works starts with it. Any self-serve sign-up is a text link.
- **`Tender or committee`**: Fits what you have grows to the security, data and company facts a buyer files.
- **`Book a date`**: the button opens the calendar.
- **`On the spot`**: the button opens the checkout with the price beside it.

### Sources

[the real product first](../../../docs/playbook/design-hierarchy.md#show-your-own-work-or-the-real-product-as-the-hero-visual) ·
[doubts beside the button](../../../docs/playbook/homepage.md#put-reassurance-beside-the-main-button) ·
[rating and no card](../../../docs/playbook/social-proof.md#put-the-rating-and-user-count-beside-the-no-card-note) ·
[sign-up in the hero](../../../docs/playbook/homepage.md#put-the-sign-up-form-in-the-hero-with-one-click-login)

## Product or features

**Walks in:** wanting to know whether the product does their job.
**Has to walk out:** sure it covers that job, and starting; or on the page that covers more.

A whole-product page has a value block per feature. A one-feature page has a block per step of its job, and a
text link to the whole product.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As above.
2. **Hero** (deck `hero`; playbook Hero; register medium). What the user gets done, with the product or feature named plainly, a real screen and the button.
3. **Proof** (deck `proof`; playbook Proof; register high). A quote or result about this use, from a named customer.
4. **The job today** (deck `pain`; playbook Problem; register low). One framing line on a feature page, a few on the product page.
5. **What the user gets done** (deck `value`, one block per feature or step; playbooks Outcome and Solution; register low). The result as heading, the feature behind it and a real screen for each.
6. **Integrations, security and export** (deck `value`, the last block; playbook Solution; register low). The tools it works with, and in plain words how customer data is protected, stored and exported. Skip the tool list when the product stands alone; claim only safeguards the business can document.
7. **How it works** (deck `how`; playbook Mechanism; register medium). Three or four steps from sign-up to this job done.
8. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Whether it fits their case, setup effort, limits by plan.
9. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The job done, and the button.

Comparisons sit on the homepage, leaving terms on Pricing, people on About.

### Buying-path variants

- **`Through a salesperson`**: the button asks for a demo on the team's own case.
- **`Tender or committee`**: the data block grows into the committee's sheet, and the button sends it.

### Sources

[show how it works](../../../docs/playbook/product-page.md#show-the-mechanism-behind-what-you-sell) ·
[feature with its benefit](../../../docs/playbook/product-page.md#pair-every-feature-with-the-benefit-it-gives) ·
[connections and data](../../../docs/playbook/product-page.md#show-what-the-product-connects-to-and-how-it-guards-data)

## Pricing

**Walks in:** unsure which plan fits and what happens after sign-up.
**Has to walk out:** on a plan, with the sign-up open.

Choosing a plan is the page's one job. Do not argue the problem again.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As above.
2. **Hero** (deck `hero`; playbook Hero; register medium). One line on what every plan gives and what can be tried free, the button with its terms line and proof in both slots, short enough that the plans start on the first screen.
3. **Plans** (deck `value`, one block per plan; playbook Value stack; register high). Plans and buttons lead. Side by side: who each is for, limits, price, button, and the feature that separates it from the next. A free plan is a card too. Mark the recommended plan. One plan alone: no mark, nothing to compare. Every plan button says the same words and opens the sign-up with that plan chosen. A plan sold through sales says what decides its price and has a text link in its card, worded as what it opens.
4. **Price terms and limits** (deck `value`, the next block; playbooks Value stack and Solution; register high). Where monthly and yearly billing are both sold, both are in view or one switch away. The price on show says how it is billed; a yearly price has its yearly total beside it, and a saving, where there is one, is stated in money. Say what each limit does and costs. Below, the full features by plan.
5. **Customer proof** (deck `value`, the last block; playbook Proof; register high). One named paying customer and what they got.
6. **After sign-up** (deck `how`; playbook Mechanism; register medium). What happens on the click, what to set up and when the first charge falls.
7. **Leaving** (deck `guarantee`; playbook Guarantee; register high). The cancel, refund and data terms the business keeps. With none, say when the buyer commits.
8. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Trial end, changing plan, extra charges, tax, paying by invoice.
9. **Closer** (deck `closer`; playbooks Closer and CTA; register high). What they get and what happens after the click.

### Buying-path variants

- **`Sign up alone`**: hero and closer buttons open the sign-up with the recommended plan chosen.
- **`Through a salesperson`**: every plan button asks for the call; its form asks which plan. Where price depends on the rollout, say what decides it.
- **`Tender or committee`**: the button sends a price sheet the committee can file.
- **`On the spot`**: each plan button opens the checkout with that plan chosen.

### Sources

[answer the fear](../../../docs/playbook/pricing.md#rework-the-pricing-page-to-answer-fear-and-uncertainty) ·
[the recommended plan](../../../docs/playbook/pricing.md#make-the-plan-you-want-chosen-look-different-from-the-others) ·
[price without a click](../../../docs/playbook/pricing.md#make-price-blocks-clickable-or-show-the-price-without-a-click) ·
[plan first, detail below](../../../docs/playbook/pricing.md#let-visitors-pick-a-plan-first-and-put-feature-detail-further-down)

## Customer stories

**Walks in:** asking whether this works for a team like theirs.
**Has to walk out:** starting the trial.

One customer per page, only names and figures the brief clears. The overview page gives each story one line
(who, what changed, a text link), then the button.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As above.
2. **Hero** (deck `hero`; playbook Hero; register medium). The customer, the result and the time it took in the headline, a picture of the outcome and the button.
3. **Proof** (deck `proof`; playbook Proof; register high). The customer's own words with name, role and company, and where a figure can be checked.
4. **Where they started** (deck `pain`; playbook Problem; register low). How the job was done before, the numbers then and what was tried.
5. **What they set up** (deck `value`, the first blocks; playbook Solution; register low). Features used, with real screens, their effort and the time it took.
6. **Where they ended up** (deck `value`, the last blocks; playbook Outcome; register low). The same measures now, with the period. Say when it is a best case.
7. **FAQ** (deck `faq`; playbook FAQ; register medium). What a reader asks about copying it: team size, setup time, which plan.
8. **Closer** (deck `closer`; playbooks Closer and CTA; register high). What the reader would get, with the customer's result again.

### Buying-path variants

- **`Through a salesperson`**: the button asks for a call about a rollout like this one.
- **`Tender or committee`**: the button offers this case as a file the committee can keep.

### Sources

[start and end](../../../docs/playbook/case-study.md#show-where-a-client-started-and-where-they-ended-up) ·
[checkable details](../../../docs/playbook/case-study.md#make-every-review-verifiable-and-checkable)

## Sign-up or trial start

**Walks in:** decided to try it.
**Has to walk out:** inside the product, one step from a first result.

A screen in the product. `form-and-signup-audit.md` in the conversion-page-audit skill covers its fields.

### Sections

1. **Way back** (playbook Header; register low). No menu. The logo, unlinked, one link back to the page before and a "Log in" link for people who have an account.
2. **What they get** (playbook CTA; register high). A heading with what they are starting, what happens next and the trial terms right beside the button, with links to the terms of use and the privacy notice that open in a new tab. A card is asked for only where the business needs it, with the reason and the date of the first charge.
3. **Fields** (playbook CTA; register high). The fewest that open an account: one-click login with a provider buyers use, or email and, if needed, a password. One column, visible labels. Name, company, team size and phone wait until inside.
4. **Errors and passwords** (playbook CTA; register high). Password rules show before typing; pasting works. An error sits by its field, says how to fix it and keeps what was typed.
5. **One proof** (playbook Proof; register high). A rating, user count or short quote, small, beside the form.
6. **First screen inside** (playbook Mechanism; register medium). One step toward the first result, with sample data or an import where the product has one. Email confirmation blocks it only if it must.

### Buying-path variants

- **`Through a salesperson`**: the screen is the call request: name, work email and only what sales needs before replying. It says who answers and when.
- **`Tender or committee`**: the form asks only what is needed to prepare this buyer's item; data sheets are links.
- **`Book a date`**: the calendar takes the form's place.
- **`On the spot`**: payment joins the fields, with the total, the billing period, the renewal and how to cancel beside the pay button.

### Sources

[fewer fields](../../../docs/playbook/contact-and-forms.md#cut-every-form-field-that-does-not-earn-its-place) ·
[visible labels](../../../docs/playbook/contact-and-forms.md#keep-a-visible-label-above-every-field) ·
[one-click login](../../../docs/playbook/landing-page.md#put-the-sign-up-form-in-the-hero-with-one-click-login)

## About

**Walks in:** asking who runs this, whether it will last and where their data goes.
**Has to walk out:** believing real people stand behind it, and starting when ready.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As above.
2. **Hero** (deck `hero`; playbook Hero; register medium). Why the product exists and who it is for, a real photo of the team and the button.
3. **Proof** (deck `proof`; playbook Proof; register high). Customers, how long the product has run and reviews, each checkable.
4. **Origin story** (deck `value`, the first block; playbook Team; register medium). Who started it and the problem they had met themselves. Short and factual.
5. **Your data and our staying power** (deck `value`, the next blocks; playbook Solution; register low). Where data is kept, who sees it, how to export it and what users get if the product ends.
6. **Team** (deck `team`; playbook Team; register medium). The people who build and support it, with names, roles and photos.
7. **FAQ** (deck `faq`; playbook FAQ; register medium). Company name and place, who to reach, who sees customer data.
8. **Closer** (deck `closer`; playbooks Closer and CTA; register high). A calm invitation, without urgency.

### Buying-path variants

- **`Through a salesperson`**: the button offers a call with a named person.
- **`Tender or committee`**: add the company facts a procurement file needs; the button sends them.

### Sources

[the founder's story](../../../docs/playbook/about.md#lead-the-about-page-with-a-founder-or-origin-story) ·
[real people](../../../docs/playbook/about.md#show-real-people-to-humanise-the-brand)

## Contact

**Walks in:** a user who is stuck, or a buyer with one question left.
**Has to walk out:** at the right help, with the question sent, or starting the trial.

Help comes first, then a person. The one button is the question form's; the trial is a text link.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As described above, the button leading to the form.
2. **Help, then the form** (deck `hero`; playbooks Hero and CTA; register high). A heading that says what gets solved, then text links to the help articles, account and billing help and the status page, where they exist. Below them the form: name, email and the question, one column, visible labels.
3. **Proof** (deck `proof`; playbook Proof; register high). One customer's words about the help they got.
4. **After sending** (deck `how`; playbook Mechanism; register medium). Who reads it, when the reply comes and by which route.
5. **Who answers** (deck `team`; playbook Team; register medium). A real person or the support team, with a photo.
6. **FAQ** (deck `faq`; playbook FAQ; register medium). The questions support gets most, and how data sent here is used.
7. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The reply promise, and the button back to the form.

### Buying-path variants

- **`Through a salesperson`**: the form may add the one question sales needs, such as team size.
- **`Tender or committee`**: link data and price sheets beside the form and name a contact for tender questions.
- **`Book a date`**: the form also asks for the demo date wanted; the calendar is a text link.

### Sources

[a heading with a reason](../../../docs/playbook/contact-and-forms.md#give-the-form-a-headline-that-states-a-reason-to-fill-it-in) ·
[only the fields needed](../../../docs/playbook/contact-and-forms.md#cut-every-form-field-that-does-not-earn-its-place)
