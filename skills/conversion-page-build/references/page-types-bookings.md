# Page types: Bookings and enrolments

**Beta (0.5.0).** Say in the page plan and in the reply that this layout is a beta. The Rates, Reviews, Booking or enrolment page, About and Contact entries rest mostly on general rules, and little was studied on hotels, tables, tours, cancelling or waiting lists.

The Sources links are for readers; do not open them during a run.

Use this file when the page's row in the brief names `Bookings and enrolments`. Run the page's entry in order, then apply the variant for the row's buying path. A long-form landing page keeps `page-architecture.md`, and a page with no entry here uses `page-types.md`.

An offer is a course, class, workshop, tour, room, table, treatment or appointment. Its dates are of one kind: **fixed dates** (a class, a term, a tour, an event), **open times** (an appointment, a table) or **stays** (nights in a room). For open times the next date is the next free time, or the opening days when no system says which is free. For stays it is the season or the first free night.

Each section line gives its deck section, its playbook in `section-playbooks.md` and how much the register changes it. The default register is `Consumer / lifestyle`. The brief's own register wins. No page here has a pain section, so the order is the same for cold and warm visitors. Every page but the booking page is a deck: it keeps a header, hero, FAQ and closer, each as short as the page allows.

On every page here:

- **Button.** One main button, same words at every repeat, with doubt reducers beside it. It leads to where the ask is done: the booking page, else the page's form, else the contact page. Every other route is a text link.
- **Header.** Logo, menu, button, and a phone number to tap where the business takes calls; it stays on screen on phones. `page.role` is `homepage` for the homepage and `service` for every other page.
- **Closer.** The hero again in small: three to five bullets, one proof, the button, no new argument.
- **Price.** A shown price stays beside the button.
- **Scarcity.** Places left, closing dates and early prices appear only when true and current.
- **Proof and photos.** Proof names something the reader can check. People, rooms and work are real, never stock.
- **Block count.** The deck check warns outside four to eight value blocks. Where a page's content needs another number, report the warning, and never pad or drop a block for it.
- **Gaps.** `[NEEDED: <what>]`, never made up.

## What the page asks for, by buying path

| Buying path | The button asks for | Never |
| --- | --- | --- |
| `Book a date` | See the dates and book one | A form to ask about dates when they can be shown |
| `On the spot` | Buy the voucher, ticket or open pass | A date demanded before an undated purchase |
| `Sign up alone` | Enrol for the term, or join its waiting list | A phone call demanded before enrolling |
| `Through a salesperson` | A quote or call for a private group, company event or wedding | A public-date checkout as the only way in |
| `Tender or committee` | A written offer for a school or company buying places | Places-left pressure on the buyer |
| `pending` | Nothing yet: ask which path fits | Booking a date as an unasked default |

A cold visitor can be asked for a smaller first step toward the same goal, such as seeing the dates. An entry's variants say what else changes on that page; a path it does not list changes only the ask.

## Homepage

**Walks in:** a visitor who heard the name or searched for something to do, learn or have done nearby.
**Has to walk out:** knowing what can be booked, and on the way to a date.

### Sections

1. **Header** (deck `header`; playbook Header; register low). The menu names what can be booked, rates and contact.
2. **First screen** (deck `hero`; playbooks Hero and CTA; register medium). Without scrolling: what can be booked, where, for whom and when the next date is. A real photo of people taking part, or of the room or place itself, one proof, the price from and a button to the dates.
3. **Proof** (deck `proof`; playbook Proof; register high). A few dated reviews, and the score with its review site.
4. **What you can book** (deck `value`; playbook Solution; register low). One block for each kind of offer: what is included, how long it takes, price from, next date and a text link to its offer page.
5. **How booking works** (deck `how`; playbook Mechanism; register medium). Three or four steps, from choosing a date to arriving.
6. **The place and the people** (deck `team`; playbook Team; register medium). Who teaches, hosts or treats, the rooms, the address, a map link, parking or public transport, opening hours.
7. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Experience needed, what to bring, payment, and changing or cancelling in short, with the full terms on each offer page.
8. **Closer** (deck `closer`; playbooks Closer and CTA; register high). What can be booked and the next date.

Comparison and guarantee sections are left out: a guarantee the business really gives goes in the FAQ. The full price list belongs on Rates.

### Buying-path variants

- **`Book a date`**: the button leads to the booking page, which opens on the dates when there is one offer and on the choice of offer when there are several.
- **`On the spot`**: the button buys the voucher, ticket or pass; the first screen says how long it stays valid.
- **`Sign up alone`**: the next date is the next term start; a full term shows the waiting list.
- **`Through a salesperson`** and **`Tender or committee`**: the button asks for a quote, and the first screen says which group sizes are taken.

Where groups or gift vouchers are a side trade, each gets a block with a text link, and the button stays with the main path.

### Sources

[clear in seconds](../../../docs/playbook/homepage.md#say-who-you-are-what-you-offer-and-what-the-visitor-gains-in-five-seconds) ·
[proof in first screen](../../../docs/playbook/homepage.md#put-proof-in-the-first-screen) ·
[how it works](../../../docs/playbook/homepage.md#explain-how-it-works-in-three-or-four-simple-steps) ·
[show availability](../../../docs/playbook/landing-page.md#show-shipping-extra-charges-and-availability-near-the-main-button) ·
[a page per offer](../../../docs/playbook/service-page.md#give-each-service-location-course-and-industry-its-own-page) ·
[experience photos](../../../docs/playbook/design-hierarchy.md#fill-the-page-with-photos-of-people-having-the-experience)

## Offer page

**Walks in:** someone weighing one course, room, tour or treatment.
**Has to walk out:** a date chosen and the button pressed.

Keep what is included, the dates and the price open on the page, never behind a tab or fold-out. Side questions may fold.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As on the homepage.
2. **The offer and its facts** (deck `hero`; playbooks Hero and CTA; register medium). Name and gain; dates, length, level or suitability, group size, place and language; price and what it includes; the button, with the cancelling rule in one line under it. For a stay: arrival and departure times and how many people the room takes. For a treatment: who pays, such as insurance, and whether a referral is needed.
3. **Proof** (deck `proof`; playbook Proof; register high). Reviews of this offer.
4. **What it is like** (deck `value`; playbook Solution; register low). The session, day or stay in order, with photos of this offer.
5. **Dates** (deck `value`, the next blocks; playbook Value stack; register high). Fixed dates are listed, each with its time and price. Open times and stays give the opening days or seasons and the price, per night for a stay, and how long it lasts where that is fixed. Places left only when true. A full date offers the waiting list or the next one.
6. **Before you come** (deck `value`, the next block; playbook Solution; register low). What to bring or wear, what costs extra and how to get there.
7. **Who you will be with** (deck `team`; playbook Team; register medium). Where a person delivers the offer: the teacher, host, guide or practitioner, by name, with a photo. A room, table or ticket leaves this section out.
8. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Beginners or first visits, access needs, late arrival, and the full terms for changing and cancelling.
9. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The offer, price and next date.

### Buying-path variants

- **`Book a date`**: the button opens the booking page with this offer already chosen.
- **`On the spot`**: an open pass or voucher shows where and how long it can be used in place of the dates.
- **`Sign up alone`**: give the start date, weekly time, number of sessions and what happens to a missed one.
- **`Through a salesperson`**: the button asks for a quote; say what can be changed for a private group and show a price from if it is public.
- **`Tender or committee`**: add a text link to one printable sheet with content, price and terms for the people who approve it.

### Sources

[list what's included](../../../docs/playbook/landing-page.md#spell-out-everything-a-high-priced-offer-includes) ·
[cancelling by button](../../../docs/playbook/landing-page.md#put-reassurance-directly-under-the-main-button) ·
[details in view](../../../docs/playbook/service-page.md#keep-the-details-of-a-bookable-offer-in-view-on-its-page) ·
[who serves you](../../../docs/playbook/about.md#show-the-people-who-will-serve-the-customer)

## Rates

**Walks in:** a visitor working out what it will cost them.
**Has to walk out:** knowing the price in their own case, and on the way to book it.

Every price lives here, on one page.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As on the homepage.
2. **What it costs** (deck `hero`; playbooks Hero and CTA; register medium). What the price includes, the price from, and the button to the dates.
3. **Proof** (deck `proof`; playbook Proof; register high). A review that speaks of value for the money.
4. **The price list** (deck `value`, one block for each group of offers; playbook Value stack; register high). Each price shown without a click, or a price from where it changes by date, with what it includes and a text link to book it.
5. **What changes the price** (deck `value`, the next block; playbook Value stack; register high). Season, group, member and child prices, optional extras and deposits. Compulsory fees are inside the shown price, never added later.
6. **Packages side by side** (deck `compare`; playbook Compare; register high). Only when visitors weigh packages against each other: matching columns, the one to recommend marked. Clearly different packages stack.
7. **FAQ** (deck `faq`; playbooks FAQ and Objections; register medium). Deposit, balance date, payment methods, refunds and vouchers.
8. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The price from and the next date.

### Buying-path variants

- **`On the spot`**: each voucher or pass shows its price and how long it is valid.
- **`Sign up alone`**: price per term and what joining or leaving costs.
- **`Through a salesperson`** and **`Tender or committee`**: give a price from or what sets the group price; the button asks for a written quote.

### Sources

[what's included](../../../docs/playbook/pricing.md#list-everything-included-so-the-price-looks-justified) ·
[compare side by side](../../../docs/playbook/pricing.md#set-packages-side-by-side-only-when-visitors-need-to-compare-them)

## Reviews

**Walks in:** a visitor checking whether others were glad they went.
**Has to walk out:** believing it, and back on the way to a date.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As on the homepage.
2. **What people say** (deck `hero`; playbooks Hero and CTA; register medium). A headline on what people gained, the score with its count and review site, the button to the dates.
3. **Reviews by offer** (deck `proof`; playbook Proof; register high). Real, dated reviews with names, sorted by offer, each with a short headline and a link to where it was given, laid out in the open. A poor one stays, with the business's reply beneath. Each group ends in a text link to its dates, term or voucher.
4. **FAQ** (deck `faq`; playbook FAQ; register medium). Who can review, whether words are edited and how to leave one.
5. **Closer** (deck `closer`; playbooks Closer and CTA; register high). One short review and the next date.

### Buying-path variants

- **`Through a salesperson`** and **`Tender or committee`**: put reviews from group organisers in their own group; the button asks for a quote.

### Sources

[verifiable reviews](../../../docs/playbook/social-proof.md#make-every-review-verifiable-with-a-name-a-photo-and-a-named-source) ·
[reviews in the open](../../../docs/playbook/social-proof.md#lay-reviews-out-in-the-open-not-in-a-carousel) ·
[a headline each](../../../docs/playbook/social-proof.md#give-each-review-a-short-headline-that-sums-it-up)

## Booking or enrolment page

**Walks in:** someone who picked an offer and wants a place.
**Has to walk out:** booked or enrolled, or on the waiting list.

This is a booking tool or form, not a deck. Where the tool fixes a step, set what it allows and report the rest.

### Sections

1. **The offer and the date** (register low). Comes first. An offer picked on the page before stays picked; otherwise the offer is chosen first. Then its dates, plain to see; a stay asks for arrival and departure. A full date offers the waiting list or the next date.
2. **The people** (register low). How many places, and the room, ticket type or level where that applies; the running total updates.
3. **Your details** (register low). The fewest fields, each with a visible label, in one column; say why a field is required. No account needed. An error keeps what was typed.
4. **Payment and terms** (playbook CTA; register high). Where payment is taken now: the total, any deposit, when the balance is due, and familiar ways to pay. Where it is not: when and how the visitor pays. The cancelling terms stand beside the button, which says whether it books, pays or only requests.
5. **What comes after** (register low). Confirmation on screen and by email: date, time, place, what to bring, how to change or cancel.

### Buying-path variants

- **`Book a date`**: as above; where the place must be confirmed by hand, say it is a request and when the answer comes.
- **`On the spot`**: no date step for a voucher or pass: choose it, say who receives it and how it arrives, show how long it is valid, pay.
- **`Sign up alone`**: the term replaces the date; a waiting list asks only name and email and says how a free place is offered.
- **`Through a salesperson`**: an enquiry form with wished dates, group size and occasion, no payment; it says who answers and when.
- **`Tender or committee`**: the form takes the organisation and number of places; offer invoice or purchase order only if accepted.

### Sources

[only needed details](../../../docs/playbook/cart-and-checkout.md#ask-only-for-details-you-need-and-say-why-a-required-field-is-needed) ·
[cancelling by button](../../../docs/playbook/landing-page.md#put-reassurance-directly-under-the-main-button) ·
[no account needed](../../../docs/playbook/cart-and-checkout.md#allow-guest-purchases-and-let-returning-customers-log-in) ·
[summary before paying](../../../docs/playbook/cart-and-checkout.md#show-a-clear-order-summary-right-before-the-shopper-commits) ·
[keep what was typed](../../../docs/playbook/cart-and-checkout.md#save-what-shoppers-typed-and-do-not-make-them-start-over-on-an-error) ·
[say what happens next](../../../docs/playbook/thank-you-and-post-purchase.md#set-expectations-on-the-thank-you-page)

## About

**Walks in:** someone checking who will teach, host or treat them.
**Has to walk out:** at ease with the people and the place, and on the way to the dates.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As on the homepage.
2. **Who you will meet** (deck `hero`; playbooks Hero and CTA; register medium). What these people help visitors do, a real photo of them at work, the button to the dates.
3. **Proof** (deck `proof`; playbook Proof; register high). What visitors say about the people.
4. **The story** (deck `value`; playbook Solution; register low). Why the place began and what that means for a visitor today.
5. **The people** (deck `team`; playbook Team; register medium). Names, faces, what each one teaches or does, and qualifications a reader can check.
6. **The place** (deck `team`; playbook Team; register medium). Photos of the rooms and surroundings, and the address.
7. **FAQ** (deck `faq`; playbook FAQ; register medium). Group size, languages, access.
8. **Closer** (deck `closer`; playbooks Closer and CTA; register high). One line on the people and the next date.

### Buying-path variants

- **`Sign up alone`**: the button leads to the next term.
- **`Through a salesperson`** and **`Tender or committee`**: name who handles group enquiries; the button asks for a quote.

### Sources

[the founder's story](../../../docs/playbook/about.md#lead-the-about-page-with-a-founder-or-origin-story) ·
[real team photos](../../../docs/playbook/about.md#replace-stock-photos-with-your-real-staff) ·
[a lighter push](../../../docs/playbook/about.md#build-the-about-page-like-your-other-pages-with-a-lighter-push-to-convert) ·
[who serves you](../../../docs/playbook/about.md#show-the-people-who-will-serve-the-customer)

## Contact

**Walks in:** someone with a question, or on the way there.
**Has to walk out:** booked, answered or sure how to get there.

### Sections

1. **Header** (deck `header`; playbook Header; register low). As on the homepage.
2. **Book or ask** (deck `hero`; playbooks Hero and CTA; register medium). The booking button first; below it, for questions, a short form with name, email and message, a phone number to tap and when a reply comes. With no online booking, the form takes the request.
3. **Proof** (deck `proof`; playbook Proof; register high). A review about being looked after, beside the form.
4. **Find us** (deck `value`; playbook Solution; register low). Address, map, opening hours, phone, parking or public transport.
5. **FAQ** (deck `faq`; playbook FAQ; register medium). Changing a booking, arrival, access.
6. **Closer** (deck `closer`; playbooks Closer and CTA; register high). The button and the reply promise.

### Buying-path variants

- **`On the spot`**: the button buys the voucher, ticket or pass.
- **`Sign up alone`**: the button enrols for the next term.
- **`Through a salesperson`** and **`Tender or committee`**: the form is the enquiry, with wished dates and group size, and the button leads to it; it names who answers.

### Sources

[booking button first](../../../docs/playbook/contact-and-forms.md#put-the-booking-button-first-on-the-contact-page-with-a-question-form-below) ·
[short forms](../../../docs/playbook/contact-and-forms.md#cut-every-form-field-that-does-not-earn-its-place) ·
[what happens next](../../../docs/playbook/contact-and-forms.md#list-three-to-five-benefits-and-next-steps-beside-the-form) ·
[proof by the form](../../../docs/playbook/social-proof.md#put-reviews-or-testimonials-next-to-the-contact-form)
