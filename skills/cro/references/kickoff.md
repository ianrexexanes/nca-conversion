# Kickoff: start a landing page or site project

This is what `/nca-conversion:cro` does when it gets no command. It asks the questions below in one message, records the answers, and points the project at the next command. It starts no subagents.

## The first questions

Ask all of these in one message. Skip any the user has already answered.

1. **Own site or client.** Is this the user's own site, or a client's?
2. **Page type.** A home page, a service page, a landing page, a full site?
3. **Business and buying path.** What does the business sell (B2B services, D2C products, SaaS, bookings or enrolments), and how do its customers buy: on the spot, signing up on their own, booking a date, through a salesperson, or through a tender or buying committee? For B2B, the typical deal size and how long a sale takes. Skipped for a page whose brief row already holds a business model and a buying path; a `pending` value is asked again.
4. **Mode.** Each page has one mode, Search or Direct. Read `${CLAUDE_PLUGIN_ROOT}/skills/cro/references/modes.md` before asking.
   - Search: visitors arrive from organic search for a researched keyword.
   - Direct: visitors the owner sends, such as paid ads, outreach or email. This is not GA4's Direct channel.

   Take the mode per page. A group of pages, such as all the service pages, may share one answer.
5. **Keyword research.** For a Search page: the keyword, its variants, its monthly volume, its difficulty, the tool used and the date it was checked, once per language.
6. **Offer state.** Is there an offer already, or does it still have to be built?
7. **Traffic source.** Cold outreach, ads, search, email or mixed?
8. **Language.** Which languages does the page need? Each is written natively, never translated.
9. **Deadline.** When does the page have to be live?
10. **Material on hand.** Existing copy, proof, testimonials, brand files, analytics.

For an existing site, also ask the one action the page must win, how visitors arrive, how the page performs today (leads, sales, sign-ups or bookings, whichever the business counts), and what happens next for visitors who are not ready.

**Keyword research comes before copy.** A Search project goes to keyword research before any copy is written. When claude-seo is installed, the route is its `seo-dataforseo` skill (the DataForSEO route), which gives keyword ideas, volume and difficulty. Otherwise the user brings their own research result. The plugin never picks a keyword.

The user decides whether a keyword can be won, from the volume, difficulty and current results the plugin presents. The plugin never decides.

Name the research step and the command to run, then wait for the result. The kickoff waits and starts no subagents. A page whose research is not done is recorded as "mode pending: keyword research", and no copy is written for it until its keyword is set; the kickoff goes on with the other pages and any phase that needs no copy.

## The build phases

If your project has its own build SOP, follow its phases. The plugin does not depend on any one SOP file. These are the plugin's own phases and the command each one maps to.

| Phase | Command | Status |
| --- | --- | --- |
| 0. Decide | `/cro` with no command (this kickoff); `/cro diagnose <url>` for a prospect's site | ready |
| 1. Research | `/cro research`; `/cro data` when the site has GA4 or Clarity | ready; a Search project opens it with keyword research |
| 2. Brief and offer | `/cro offer` | ready (v1 skill) |
| 3. Copy | `/cro page`, `/cro hero`, `/cro vsl` | ready |
| 4. Wireframe | `/cro wireframe` | ready |
| 5. Style guide | `/cro design` | ready |
| 6. Design | `/cro design` | ready |
| 7. Build | none | outside the plugin |
| 8. Pre-launch | `/cro check`, `/cro form` | ready |
| 9. Launch | none | outside the plugin |
| 10. After launch | `/cro audit` again, then `/cro compare` | ready |
