# Troubleshooting

Each entry gives the symptom, the cause and the fix. Everything here comes from the plugin's own reference files and scripts. If your problem is not listed, run `/nca-conversion:cro doctor` first; it changes nothing and shows what is installed. For the commands themselves see [COMMANDS.md](COMMANDS.md), and for how the runtime is built see [ARCHITECTURE.md](ARCHITECTURE.md).

## The runtime

### The audit says the runtime is missing, or rendered checks are "could not check"

Cause: `${CLAUDE_PLUGIN_DATA}/venv/bin/python` does not exist, so the rendered steps cannot run. The audit puts every rendered-only check under Could not check, with the reason and "run `/cro setup`".

Fix: type `/nca-conversion:cro setup`. The setup is only run when you type `setup`; any other command reports the missing runtime and stops. Then run `/nca-conversion:cro doctor` to confirm.

### Doctor prints MISSING for `venv`, `playwright` or `browser`

Cause: setup has not run, or it did not finish. `venv` looks for the folder setup makes, `playwright` for the installed version, `browser` for `chrome <major>` or `chromium (bundled)`.

Fix: run `setup` again. A second run changes nothing that is already in place. If Chrome does not launch, setup falls back to Playwright's own Chromium. The exit code is 1 until `python`, `venv`, `playwright` and `browser` are all `OK`.

### Doctor prints MISSING for `python`

Cause: the Python that runs the scripts is older than 3.10. The line reads "3.10 or later needed".

Fix: run the scripts with Python 3.10 or later. The plugin's scripts use only the standard library apart from Playwright, which lives in the venv.

### Doctor prints WARN for `pagespeed-key`, `clarity-token`, `lighthouse`, `companions` or `hallmark-lint`

Cause: these checks are optional and do not set the exit code. A WARN or `not found` means a feature is reduced, not that something is broken.

Fix: only if you want the feature. `pagespeed-key` and `clarity-token` are covered below. `lighthouse` needs `npx` on the path. `companions` names the companion plugins that are not on (for example the one used for keyword research).

## Key and token files

### Speed is labelled "lab data", or factor 10 is "not checked"

Cause: no PageSpeed key was found, so `speed_check.py` ran local Lighthouse and labels the result "lab data". If Lighthouse also failed (for example `npx` is missing), the label is "could not check", and factor 10 is then not checked whatever the phone render shows. It is never guessed from how the page looks.

Fix: store a key in `~/.config/nca-conversion/pagespeed.key`, or set `NCA_PAGESPEED_KEY`; the variable wins over the file. Create the key in the Google Cloud console for the PageSpeed Insights API and restrict it to that API. Type it into your own terminal with the hidden-input line in `skills/cro/references/setup.md`, never into the chat. Lab data is still a measurement; it is labelled so you know the source.

With a key, the speed check loads the page on Google's servers. This plugin blocks nothing there, and whether that visit shows in the client's analytics is not known.

### `/cro data` reads GA4 only

Cause: no Clarity token. `doctor` shows where the token would come from, and never shows the token.

Fix: a project admin creates the token in Clarity under Settings, Data Export, Generate new API token. Store it in `~/.config/nca-conversion/clarity.token` (mode 600) or set `NCA_CLARITY_TOKEN`. A second project's token goes in its own file and is passed with `--token-file`. The Clarity API allows ten requests per project per day, and `clarity_export.py` keeps a local count. If the figures say "reason", no Clarity figure exists for that run.

## The audit

### Rows under "Could not check"

This section is not a failure. It lists what the audit could not observe, each with a reason, and it is kept apart from "Not a problem" on purpose: "Not a problem" says something was examined and found sound, and a check that never ran must not sit there. Common reasons:

- Runtime missing. See the first entry.
- The page did not load, returned an HTTP error, the browser would not start, or one view failed. `render.json` holds the reason in `could_not_check`. Only what is missing goes in the section; the other view is still used.
- A first-screen element looks blank or unfinished (a map, video or 3D viewer). The capture runs with web workers off, so these can look blank here and fine for a visitor. The audit checks the other view first, and lists the element under Could not check rather than scoring it low.
- Speed could not be measured. See the previous section.
- A search check could not read the page. `search_check.py` exits 3; the check goes under Could not check with that reason.
- A consent banner is holding tags back. See the next entry.

### The audit says a tag is "not checked" instead of "not installed"

Cause: many consent tools hold analytics, advertising and most third-party tags until the visitor agrees. The guarded capture cannot accept a banner, and nothing in it is clicked, so it sees the page as it is before consent. A raw fetch of the markup sees the same thing.

Fix: nothing to change in the plugin. Accept the banner yourself on your own page and read the Network tab, filtered on the tag's host, to confirm what loads after consent.

### An address on the audited page "reads as blocked", or a request you expected is missing

Cause: the analytics block list errs toward blocking. A few rules match on the path alone, on any host, because a tag can be served from the site's own domain. A page whose own address looks like `/tr?id=5` or `/tr/?id=5` reads as blocked. A finite list is not a guarantee, so a tracker not on it can still load.

Fix: open `network-log.json` in the run's output folder. It lists every request and what was blocked. Treat a blocked page of your own as a limit of the capture and say so in the report. Hosts for which no vendor page was found are marked as unverified in `skills/cro/scripts/cro_runtime.py`.

### The audit's copy and the static facts disagree

Cause: `page_facts.py` reads static markup only; it cannot see what JavaScript draws or what sits behind a banner.

Fix: none needed. The audit uses the rendered text, names the difference as a finding about the page, and does not file it under Could not check.

## Forms

### The form test does not send anything

This is by design. `form` runs a read-only test first, then a simulated success and a simulated error, and none of them sends a request that reaches the owner. After the route is installed, the form's own action address gets an answer from the plugin instead. A real test submission is a separate step that runs only through `form_consent.py` and only with the owner's yes for that test.

### `FILL` warning: "the test data does not satisfy ...; the form was not pressed"

Cause: in a simulation, the archetype test data failed the form's own rules, so the plugin did not press submit.

Fix: read the named field and its rule in the warning, and report it as a limit of the simulation.

### `FIELD_COUNT`, `CAPTCHA` and `TARGET` warnings

These are questions for the owner, not failures. `FIELD_COUNT` fires when the form shows more than four fields, `CAPTCHA` when a challenge is visible, and `TARGET` for each control smaller than the recommended touch size at phone width, with its size. Read `skills/conversion-page-audit/references/form-and-signup-audit.md` to judge which field is worth its cost.

### A `SENT` failure in a read-only or simulated run

Cause: a request other than GET left the browser. The scripts treat this as a FAIL because no such request should leave in these modes. A page that opens a popup during the press (through a `window.open` it saved earlier, or a `target="_blank"` link it clicks itself) can cause it; the popup is under the guard's rules for non-GET requests, but a GET it sends to a path on the site's own host is not covered.

Fix: read `form.json` and the network log in that run's folder to see which request left, and name it in the report.

### `SEND` warnings after a consented test

`form_consent.py` judges the one real request after the press. A WARN means the outcome is not known, not that the send failed. The messages it uses include: the page could not be read after the press, so the thank-you state is not known; the request went to a different address than the form's action address; the request was cancelled before an answer came, most likely by the page itself; the form's host had not answered after the wait; or the page that follows had not loaded. Each message says what to check.

Fix: ask the owner whether the test lead arrived, and record the timing as unknown rather than guessing. A `SEND` FAIL (a second request reached the host, the host closed the connection with no answer, or the browser reports the request as failed) means the send is not clean; do not repeat it without a new yes.

### `form_consent.py` sends nothing

Causes and fixes:

- It exits 2 before any browser opens when `--owner` is empty, `--date` is not a real date or not today's local date, or `--email` is not one address with a dot after the `@`. Give today's date as year, month and day with hyphens.
- Unless the form sends to your own machine's loopback address, it prints the host the form sends to and sends only when you type that host back in your terminal. Without a terminal it sends nothing.
- It refuses a form that submits by GET.
- It is run by you in your own terminal, not by Claude, and no `allowed-tools` rule pre-approves it.

## Permission prompts

### Claude Code asks before every script

Cause: the `cro` skill pre-approves its own scripts through `allowed-tools`, and that approval lasts only for the turn that invokes the skill. If the audit has to ask for the mode, keyword or traffic first, its scripts run in the next turn and are no longer approved.

Fix: give the answers in the command, for example `/nca-conversion:cro audit https://example.com/ mode: Direct; traffic: ads; page role: landing page`. To stop the questions, run `/nca-conversion:cro setup --permissions`, merge the printed rules into `permissions.allow` in `.claude/settings.local.json` in your project, and run it again after each `claude plugin update`, because the rules name the installed version's folder.

### The rules from `setup --permissions` do not match

Cause: a rule matches a command only when the command names the plugin's folder exactly as the rule writes it. If that folder's path holds a space, the commands must quote it, so the rules do not match and Claude Code keeps asking.

Fix: none is documented beyond this. Without a matching rule, expect the prompts.

## Other

### A script path with a space fails

Any argument that can hold a space, such as a project folder, a deck's file name or a report name, must be in double quotes after the script path. The reference files do this; a hand-typed command must too.

### The skills list costs tokens in sessions where you do not use the plugin

Cause: every enabled plugin lists its components in every conversation.

Fix: switch it off between projects with `claude plugin disable nca-conversion@nca-conversion` and on again with `claude plugin enable nca-conversion@nca-conversion`.
