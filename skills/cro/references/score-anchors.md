# Score anchors

What the low, middle and high anchor look like for each of the ten Conversion Score factors, and the rules for using them. Read the whole of How to score before scoring the first factor.

## Contents

- How to score
- What's in it for me?
- Is it for me?
- Does it work?
- What do I do next?
- Value and how it works
- Proof and trust further down the page
- Objections and risk
- The form and what happens after it
- Design that sells
- Mobile and speed, measured

## How to score

- Scores are whole numbers from 0 to 10. The low, middle and high anchors under each factor are points a reader can check on the page. Take the highest anchor the page meets in full; the low, middle and high anchors are three, six and nine. Each element of the next anchor up that the evidence names adds one point, two at most. Ten needs the high anchor met with nothing left to fault. A page that does not reach the low anchor scores zero when the thing is absent or works against the visitor, and one or two when part of it is there.
- Three states. A thing the page should have and lacks (a form, a button, proof) is a finding and scores low. A thing the page role does not need is handled by the role line under that factor. A thing that could not be observed is `not_checked`: it is left out of the total and lowers coverage.
- Ask the mode first, Search or Direct. It changes what a good first screen looks like for factors 1 and 2, which carry a line for each mode, and for factor 3, whose first proof line sits above the H1 on a Direct page and directly under the H1 and its answer sentence on a Search page. Keyword placement is not scored here: the Search check reports the six placements (title, meta description, address, H1, first sentence, H2) outside the score, with one exception, factor 1's Search line, where the H1 is read as the headline, keyword plus promise. That keeps Search and Direct pages on one scale and before-and-after comparable.
- Ask where the traffic comes from (cold outreach, ads, search or a mix) before scoring. It changes what a good first screen, proof order and form look like, so record it in the sheet's `traffic` field and judge the page against it.
- Every score names what was seen: the words quoted, the element, and its position on the page. An evidence line that holds only an opinion ("looks professional") is not finished.
- Judge both the desktop view and the phone view. When they differ, the lower view sets the score, and the evidence says which view it was. The first screen means everything visible before any scrolling.
- Register rule: a conservative Swiss B2B page never loses points for having no urgency or scarcity, and calm, sober wording is not a fault. Judge the page against the register the sheet names.
- Score each fault once, in the factor that owns it. A headline that says nothing belongs to factor 1, and the same headline set in small or low-contrast type belongs to factor 9.
- Owners: factor 4 owns the main action (its wording, how it stands out, where it sits, the reassurance under it, its repeats down the page); factor 8 owns the form (fields, layout, what it says happens after sending, the confirmation page), and the form's button wording is factor 4's; factor 9 owns the look and order of everything else. Factor 1 owns what the headline and subheadline say, factor 9 how they are set; factor 3 owns whether an image is evidence, factor 9 whether it is well made.
- A role line says what good looks like for that page role (homepage, service page or landing page). It adjusts the standard for the role and never takes points for something the role does not need.
- Changed in 0.3.0: factors 3, 4 and 6. Compare a 0.2.x score with a later one by reading, not by subtraction.
- Factor 10 needs `speed_check.py` data, run on the audited page, with its date. Without it factor 10 is `not_checked`: never guess it from how the page looks. When the measures fall in different bands, the lowest band sets the score, and the evidence names the source label and the date.
- When the page's row in the brief names a business model other than `pending`, read the Homepage lines with that model's layout, `page-types-<model>.md` in the conversion-page-build references: a store's categories and best sellers are its main services, and its routes to product pages, or a visible contact route, stand in for a form, as do a SaaS homepage's sign-up or trial button and a bookings homepage's button to its dates. When the row names `D2C e-commerce`, a product page audited as `landing` is not marked down for the store's own menu, search and cart under the Landing page line of "What do I do next?"; a page built as a paid-ad landing page still is. An About, Pricing, Case study or Contact page audited as `service` on such a row is read with its entry too: a section the entry leaves out, such as an ordered process on a Pricing page, costs no points. A page with no such row is scored by the lines as they stand.

## 1. What's in it for me?

- **3:** The headline is a slogan, a greeting, the business name or a list of features, and the first screen never says what the visitor gets; the subheadline is missing, repeats the headline or is jargon.
- **6:** From the headline and subheadline alone, without scrolling, a visitor can tell who the page is for and what is offered, but the gain is generic (save time, better results, a trusted partner) rather than a specific result, and the subheadline does not say how.
- **9:** From the headline and subheadline alone, without scrolling, a stranger can say who it is for, what they get and how it comes about: the headline states a specific result the visitor wants in their own words, and the subheadline or short benefit lines say how.
- **Homepage:** The headline covers the main audience and the main offer in one line; naming what the business does for whom reaches the middle anchor, and adding the specific result reaches the high anchor.
- **Service page:** The headline names the service together with the result it brings; the service category alone (web design, accounting) reaches the low anchor at most.
- **Landing page:** The headline states the exact promise of its single offer; a headline for the whole company on a page for one offer reaches the low anchor at most.
- **Search page:** An H1 that carries the researched keyword together with a promise can reach the high anchor; the keyword alone as the H1, with no promise, cannot score above the low anchor. If no keyword is given, judge the promise only.
- **Direct page:** The headline states the outcome the visitor wants and short benefit lines back it up; no keyword is expected, and its absence costs nothing.

## 2. Is it for me?

- **3:** Nothing on the first screen names who the page is for, or the wording would fit any competitor ("for businesses of every size"), or the headline promises something other than what sent the visitor there. A picture that only hints at the audience (a mock-up of an industry's website, a stock photo) adds one point at most and does not count as naming the audience.
- **6:** The first screen names an audience or a situation in general terms (an industry, a role) and does not contradict what sent the visitor, but the problem is put in the company's vocabulary rather than the visitor's own words.
- **9:** The first screen names the audience (a role, an industry or a situation) and the problem in the words that visitor would use, the offer continues the promise that sent them, and the page order suits the traffic: the problem named before the proof for cold visitors, the proof first for warm visitors.
- **Homepage:** A homepage serves several visitors, so it names its main audiences or sends each to its own page from the first screen; naming one audience when the business serves several reaches the middle anchor at most.
- **Service page:** It names who the service is for and the situation that makes people look for it, in the words of someone in that situation; describing the service without the buyer's situation reaches the middle anchor at most.
- **Landing page:** It serves one audience and one offer; a first screen that speaks to several audiences at once reaches the middle anchor at most.
- **Search page:** The first screen matches the intent behind the researched keyword: what the searcher came to do (hire, compare, learn, buy) is what the headline and first lines deliver; a page that answers a different question cannot score above the low anchor.
- **Direct page:** The first screen matches the ad or message that sent the visitor: the same offer, the same wording of the promise and the same subject in the image. If the sending message cannot be seen, score the audience naming alone and say so in the evidence.

## 3. Does it work?

- **3:** The first screen shows no evidence of a result: generic stock photos of smiling people, handshakes or skylines, claims with nothing behind them ("trusted by many", "best in class"), or proof that only starts below the first screen.
- **6:** The first screen carries one kind of verifiable proof (a rating with its source named, client logos, a quote with a name) or a real photo of the product or work, but the proof is general, holds no result, or sits off to the side or behind a swipe.
- **9:** The first screen of both views carries more than one kind of proof, each specific and attributable (a rating with its source, a result with a client's name, recognisable client logos), and the main image shows the real product, work or people, with the proof next to the headline or the button: a first proof line above the H1 on a Direct page, or directly under the H1 and its answer sentence on a Search page, and a second kind of proof under the button.
- **Homepage:** Client logos or a rating plus real photos of the work or the team on the first screen reach the middle anchor; adding a named result reaches the high anchor.
- **Service page:** Proof that comes from this service (a client's result for this work) sits near the headline; proof about the business in general reaches the middle anchor at most.
- **Landing page:** Proof sits beside the headline and around the button, so a visitor who never scrolls still sees it; proof that starts only below the first screen cannot score above the low anchor.

## 4. What do I do next?

- **3:** Several actions of equal weight compete on the first screen, or the only button is generic ("Submit", "Click here") or blends into the page, or it promises something other than the headline does, so the next step is unclear.
- **6:** One main action is visible on the first screen of both views and stands out, and its wording says what happens, but nothing reassuring sits next to it, or it appears only once on a long page.
- **9:** One main action stands out even when the page is blurred, its label names the outcome the headline promised, a short reassurance sits right under it (no cost, no obligation, a guarantee), and the same action returns after nearly every major section and at the end; on the phone it is reachable without scrolling back up.
- **Homepage:** A main action plus a quiet secondary route (a phone number, a contact link) is normal; the main action must still clearly win the eye.
- **Service page:** The action fits the buying step for that service (ask for a quote, book a call) and returns after each major section.
- **Landing page:** The page keeps the visitor on the action: site menu links are gone or reduced to the logo and a contact route, and every extra exit lowers the score.

## 5. Value and how it works

- **3:** Features are listed without saying what they do for the visitor, claims stay vague ("quality", "tailored solutions", "innovative approach"), text comes in long unbroken blocks, and how it works is not explained.
- **6:** Most blocks pair a feature with a benefit and sit under headings, but some claims are abstract, the process is told in a paragraph instead of ordered steps, or reading only the headings gives a partial picture.
- **9:** Reading only the headings tells the whole story; each block pairs what it is with what the visitor gets, claims are concrete and checkable (a timeline, an amount, a named outcome), the process is a short ordered list of steps that ends with the visitor's result, and text is chunked into short paragraphs, bullets or icons.
- **Homepage:** It maps the whole offer: a block per main service with a benefit line and a link; the depth belongs on the service pages, so a homepage is not marked down for lacking it.
- **Service page:** It explains the service in depth: what is included, how it is delivered, and what the visitor does and gets at each step; a service page with no ordered process reaches the middle anchor at most.
- **Landing page:** One offer is broken into benefit blocks; a comparison with the alternatives or with doing nothing, and a short process, help but must not pull the page away from the one offer.

## 6. Proof and trust further down the page

- **3:** Quotes carry no names or photos (initials only), logos look like template filler, reviews sit in a slider that shows a single slide at a time, or no proof appears below the first screen.
- **6:** Named quotes, logos or a rating sit lower on the page and look real, but they are general ("great service") rather than about a result, sit in one block away from the claims they back, or are the only kind of proof.
- **9:** Several kinds of proof sit beside the claims they support, with proof beside each button: quotes with a full name, a role or company and a photo, each about a specific result; ratings or badges from an outside source a visitor can verify; a case study or before-and-after; and, for a service, the people behind it with real photos and credentials; none of it needs a swipe or a click to be read.
- **Homepage:** Client logos, a few named quotes, the founder or team, and links to full case studies make a strong homepage; it is not marked down for keeping the long case study on its own page.
- **Service page:** Proof comes from clients who bought this service and states the result; general praise for the company reaches the middle anchor at most.
- **Landing page:** Proof is repeated near the action; a team block counts only when the offer is a service sold on trust in a person, and otherwise its absence costs nothing.

## 7. Objections and risk

- **3:** Nothing shows the page expects doubt: no guarantee, no stated terms and no questions answered, or only an empty reassurance ("satisfaction guaranteed", "we care") with no condition behind it.
- **6:** Some doubts are answered (an FAQ, or a guarantee, trial or cancellation line), but the questions are generic, the guarantee names no condition or time limit, or the answers sit where few visitors read.
- **9:** The doubts a buyer in this category really carries (price, fit, effort to get started, what happens if it does not work) are each answered in plain words; the risk is turned back on the business with terms it could be held to (a stated condition, a time limit, how to cancel, what is refunded); and the FAQ answers questions customers actually ask, directly.
- **Homepage:** A short reassurance strip with a link to the full terms is enough; the full FAQ may live elsewhere.
- **Service page:** The doubts specific to the service are answered: how pricing works (a price may be withheld on a high-ticket service sold by call if the page says how pricing is set), how long it takes, and what happens if the result does not arrive.
- **Landing page:** The answers sit just before the final action and the guarantee is stated in full there; the short reassurance line under the button belongs to factor 4.

## 8. The form and what happens after it

- **3:** The page needs a form or a contact action and has none, or the form asks for more than a visitor would give at this stage (many fields, a required phone number, side-by-side columns), and says nothing about what happens after sending.
- **6:** A short form or a booking option is on the page and asks mostly what is needed, but nothing says what comes next (who replies, how soon), or some fields could wait.
- **9:** The form asks only for what the next step needs, in a single column with visible labels; beside the form it says what happens after sending (who replies, how soon, what the visitor receives) with a privacy line; and, when the confirmation page can be viewed without sending anything, it repeats what happens next and offers a useful next step.
- **Homepage:** A form is not required; a contact route visible from the first screen (a button to the contact page, a phone number, a booking link) counts in its place, and no route at all scores below the low anchor.
- **Service page:** A form or a booking option is on the page or one click away, and it names the service it is for.
- **Landing page:** The form or the direct action is on the page itself, and a landing page without one scores below the low anchor.

## 9. Design that sells

- **3:** Nothing leads the eye: text sizes are alike, many colours or boxes compete, the first screen looks cluttered or dated, the layout breaks familiar habits (centred or right-aligned paragraphs, floating pieces), autoplay motion fights the message, or large empty areas push the selling content below the first screen.
- **6:** The layout is conventional and readable, the headline is larger than the body text, but some things compete or clash (mixed fonts or colours, uneven spacing, a blurry or badly cropped image, a decorative effect with no job).
- **9:** The eye follows a clear path: the headline is clearly the largest text, then the supporting line, then the rest of the first screen in order of importance; type, colour and spacing are consistent; the logo and menu sit where visitors expect them; images are sharp, cropped well and in one style; any motion has a job, such as showing how something works, and can be ignored.
- **Homepage:** A simple, familiar menu is expected and helps; judge whether the first screen has one clear leading element, not whether the menu is short.
- **Service page:** Type size, spacing and section breaks carry the reader through a longer page; a long page with no visible order cannot score above the middle anchor.
- **Landing page:** A site-wide menu belongs to factor 4, so judge only the order and clarity of the page itself; a long page with clear section breaks is not marked down for its length.

## 10. Mobile and speed, measured

- **3:** The render check reports horizontal scroll on the phone (`horizontal_scroll`, the page is wider than the screen), or the measured phone performance score is in the poor band, 0 to 49 (Source: Google, Lighthouse performance scoring, 2019), or the measured phone LCP is in the red band, over 4 s (Source: Google, Largest Contentful Paint, 2020), or the measured phone total blocking time is in the red band, over 600 ms (Source: Google, Total Blocking Time, 2019), or the measured lab CLS is poor, a CLS over 0.25 (Source: Google, Cumulative Layout Shift (CLS), 2023).
- **6:** The phone view has no horizontal scroll and the measured values sit in the middle band: a performance score of 50 to 89 (Source: Google, Lighthouse performance scoring, 2019), an LCP over 2.5 s and up to 4 s (Source: Google, Largest Contentful Paint, 2020), a total blocking time over 200 ms and up to 600 ms (Source: Google, Total Blocking Time, 2019), and a CLS over 0.1 and up to 0.25 (Source: Google, Cumulative Layout Shift (CLS), 2023). If the phone render did not report `horizontal_scroll` (the phone view failed or was not taken), judge factor 10 on the measured speed alone. It scores 5 at most, because the middle and high anchors need a phone view with no horizontal scroll, and the evidence says the scroll was not checked. A score that poor speed sets on its own (the low anchor) stands.
- **9:** The phone view has no horizontal scroll and the measured values sit in the good band: a performance score of 90 to 100 (Source: Google, Lighthouse performance scoring, 2019), an LCP of 2.5 s or less (Source: Google, Largest Contentful Paint, 2020), a total blocking time of 200 ms or less (Source: Google, Total Blocking Time, 2019), a CLS of 0.1 or less (Source: Google, Cumulative Layout Shift (CLS), 2023), and, when real-user data is present, Core Web Vitals at the 75th percentile within Google's good limits: LCP 2.5 s or less, INP 200 ms or less, CLS 0.1 or less (Source: Google, Web Vitals, 2024).
- **Homepage:** Measure the home address itself and say in the evidence which address the measurement came from.
- **Service page:** Measure the service page's own address, not the site's home page, and say so in the evidence.
- **Landing page:** Measure the address visitors actually land on from the ad or message; the same bands apply to every page role.
