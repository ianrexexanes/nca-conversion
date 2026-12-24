# Installation

nca-conversion installs through Claude Code's plugin marketplace. This page follows the official guide, [Discover and install plugins](https://code.claude.com/docs/en/discover-plugins), and was checked against it for release 0.5.1.

## What you need

- Claude Code. Typing `/plugin install` with the plugin's name and marketplace installs at user scope without a confirmation step; the guide says this requires v2.1.339 or later.
- Python 3.10 or later, for the plugin's scripts.
- For the rendered checks: Chrome, or Playwright's bundled Chromium when Chrome is not installed. `setup` handles the second case.
- The plugin is built and tested on Linux with bash. Other systems are not tested.

## Install

In a Claude Code session, add the marketplace and install the plugin:

```
/plugin marketplace add ianrexexanes/nca-conversion
/plugin install nca-conversion@nca-conversion
```

Typed with the marketplace name, the second command installs at user scope without asking, and user scope loads the plugin in every folder on the machine. To choose a scope, run `/plugin install nca-conversion` instead, without picking a suggestion from the list, and select one in the details that open. Project scope shares the plugin with everyone who works in a repository. Local scope loads it for you in one repository only. Pick the narrowest one that does the job.

You can also run the same steps from a shell, with the scope as a flag:

```
claude plugin marketplace add ianrexexanes/nca-conversion
claude plugin install nca-conversion@nca-conversion --scope local
```

Read the install summary at the end. If it says `Run /reload-plugins to apply`, run `/reload-plugins`, or start a new session.

## Set up the rendered checks

The rendered checks and the form test need a small Python environment with a browser:

```
/nca-conversion:cro setup
/nca-conversion:cro doctor
```

`setup` builds the environment in the plugin's data folder. `doctor` changes nothing: it reports what is installed and what is missing. See [COMMANDS.md](COMMANDS.md) for both.

## Optional keys

- A PageSpeed Insights key makes the speed check use Google's service. Save it in `~/.config/nca-conversion/pagespeed.key`, or set `NCA_PAGESPEED_KEY`. Without it the plugin falls back to local Lighthouse, labelled as lab data, or says it could not check.
- A Microsoft Clarity export token is needed only for `/nca-conversion:cro data`. Save it in `~/.config/nca-conversion/clarity.token`, or set `NCA_CLARITY_TOKEN`.

Set the key file's permissions so only you can read it (`chmod 600`); `doctor` warns when it is looser. Never type a key into a chat. [PRIVACY.md](../PRIVACY.md) lists what each key is used for.

## Check that it works

Type `/nca-conversion:cro`. With no argument it starts a project kickoff. Write the command in full: a bare `/cro` can run the `cro` of another plugin.

## Update and remove

```
claude plugin marketplace update
claude plugin update nca-conversion@nca-conversion
```

The first command refreshes marketplace listings and leaves installed plugins at their current versions; the second updates the plugin. If you pasted allow rules from `/nca-conversion:cro setup --permissions`, run that command again after each update, because the rules name the installed version's folder.

To turn the plugin off or remove it, run `/plugin` and use the Installed tab, or `/plugin disable` and `/plugin uninstall`. From a shell: `claude plugin uninstall nca-conversion@nca-conversion --scope local`, with the scope you installed at. Uninstalling the last copy also deletes the plugin's data folder, unless you add `--keep-data`.

## If something fails

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
