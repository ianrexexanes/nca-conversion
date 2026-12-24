import contextlib
import fnmatch
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_frontmatter  # noqa: E402
import check_privacy  # noqa: E402

VERSION = "0.5.1"
NEEDS_GIT = unittest.skipUnless((ROOT / ".git").exists(), "needs a git checkout")


def skill_version(path: Path) -> str:
    match = re.search(r"^metadata:\s*\n(?:[ \t]+.*\n)*?[ \t]+version:\s*(\S+)", path.read_text(encoding="utf-8"), re.M)
    return match.group(1).strip("\"'") if match else "<none>"


class RepoStructureTest(unittest.TestCase):
    def test_every_version_matches(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], VERSION)
        self.assertEqual(market["metadata"]["version"], VERSION)
        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 7)
        for path in skills:
            self.assertEqual(skill_version(path), VERSION, str(path.relative_to(ROOT)))

    def test_frontmatter_guard_passes(self):
        self.assertEqual(check_frontmatter.main(str(ROOT)), 0)

    def test_frontmatter_guard_docstring_names_what_runs_it(self):
        doc = " ".join(check_frontmatter.__doc__.split())
        self.assertNotIn("at commit time", doc)
        self.assertIn("when the repo test suite runs", doc)


class SetupReferenceTest(unittest.TestCase):
    def test_setup_reference_names_both_commands_and_the_key_file(self):
        text = (ROOT / "skills" / "cro" / "references" / "setup.md").read_text(encoding="utf-8")
        for command in (
            'python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/setup.py --data-dir ${CLAUDE_PLUGIN_DATA}',
            'python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/doctor.py --data-dir ${CLAUDE_PLUGIN_DATA}',
            "~/.config/nca-conversion/pagespeed.key",
        ):
            self.assertIn(command, text)


class ScoreAnchorsTest(unittest.TestCase):
    def test_score_anchors_cover_every_factor_at_3_6_9(self):
        sys.path.insert(0, str(ROOT / "skills" / "cro" / "scripts"))
        import score
        text = (ROOT / "skills" / "cro" / "references" / "score-anchors.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## (\d+)\. (.+)$", text, re.M)
        self.assertEqual([f"{n}. {name}" for n, name in headings], [f"{i}. {name}" for i, name in enumerate(score.FACTORS, start=1)])
        sections = re.split(r"^## \d+\. .+$", text, flags=re.M)[1:]
        self.assertEqual(len(sections), 10)
        for i, body in enumerate(sections, start=1):
            for level in ("3", "6", "9"):
                self.assertRegex(body, rf"(?m)^- \*\*{level}:\*\* \S", f"factor {i} has no anchor for {level}")

    def test_factors_1_and_2_have_a_line_per_mode(self):
        text = (ROOT / "skills" / "cro" / "references" / "score-anchors.md").read_text(encoding="utf-8")
        sections = re.split(r"^## \d+\. .+$", text, flags=re.M)[1:]
        for i in (1, 2):
            for label in ("Search page", "Direct page"):
                self.assertRegex(sections[i - 1], rf"(?m)^- \*\*{label}:\*\* \S", f"factor {i} has no {label} line")


class ScoreAnchorsRulingsTest(unittest.TestCase):
    LABELS = ("3", "6", "9", "Homepage", "Service page", "Landing page", "Search page", "Direct page")

    def test_each_factor_section_holds_only_labelled_bullets_in_order(self):
        text = (ROOT / "skills" / "cro" / "references" / "score-anchors.md").read_text(encoding="utf-8")
        sections = re.split(r"^## \d+\. .+$", text, flags=re.M)[1:]
        self.assertEqual(len(sections), 10)
        for i, body in enumerate(sections, start=1):
            labels = []
            for line in body.splitlines():
                if not line.strip():
                    continue
                found = re.fullmatch(r"- \*\*(.+?):\*\* \S.*", line)
                self.assertIsNotNone(found, f"factor {i}: {line!r} is not a labelled bullet")
                labels.append(found.group(1))
            self.assertEqual(labels, [label for label in self.LABELS if label in labels], f"factor {i}: {labels}")
            self.assertEqual(labels[:3], ["3", "6", "9"], f"factor {i}")
            modes = [label for label in labels if label in ("Search page", "Direct page")]
            self.assertEqual(modes, ["Search page", "Direct page"] if i in (1, 2) else [], f"factor {i}")

    def test_how_to_score_comes_first_and_stays_under_40_lines(self):
        lines = (ROOT / "skills" / "cro" / "references" / "score-anchors.md").read_text(encoding="utf-8").splitlines()
        self.assertIn("## How to score", lines)
        start = lines.index("## How to score")
        first = next((n for n, line in enumerate(lines) if line.startswith("## 1. ")), len(lines))
        self.assertLess(start, first)
        section = lines[start:first]
        while section and not section[-1].strip():
            section.pop()
        self.assertLess(len(section), 40)
        if len(lines) > 100:
            self.assertIn("## Contents", lines[:start], "a file over 100 lines opens with ## Contents")


class ClientVersionTests(unittest.TestCase):
    def test_client_version_names_every_label_and_the_check(self):
        text = (ROOT / "skills/cro/references/client-version.md").read_text(encoding="utf-8")
        for required in (
            "**Site:**",
            "**Checked:**",
            "**Pages read:**",
            "**Method:**",
            "**Written by:**",
            "**What I saw**",
            "**Why it costs leads**",
            "**The fix**",
            "**Effort**",
            "The three leaks that cost the most, in the order I would fix them",
            "No score",
            "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/client_check.py <client file>",
        ):
            self.assertIn(required, text)


class ClientVersionRulingsTest(unittest.TestCase):
    PARTS = ["## Format", "## Rules", "## Language", "## Voice", "## The check"]

    def read_parts(self):
        lines = (ROOT / "skills/cro/references/client-version.md").read_text(encoding="utf-8").splitlines()
        parts, fenced = [["", []]], False
        for line in lines:
            if line.startswith("```"):
                fenced = not fenced
            if line.startswith("## ") and not fenced:
                parts.append([line, []])
            else:
                parts[-1][1].append(line)
        return lines, parts

    def test_parts_come_in_step_6_order(self):
        lines, parts = self.read_parts()
        self.assertTrue(lines[0].startswith("# "), lines[0])
        self.assertEqual([head for head, _ in parts[1:]], self.PARTS)
        self.assertTrue([line for line in parts[0][1][1:] if line.strip()], "a paragraph comes between the title and ## Format")

    def test_format_block_holds_the_shape_and_passes_client_check(self):
        body = dict(self.read_parts()[1][1:])["## Format"]
        fences = [n for n, line in enumerate(body) if line.startswith("```")]
        self.assertEqual(len(fences), 2, "## Format holds one fenced block")
        block = "\n".join(body[fences[0] + 1:fences[1]]) + "\n"
        shape = ["**Site:**", "**Checked:**", "**Pages read:**", "**Method:**", "**Written by:**", "### ", "**What I saw**",
                 "**Why it costs leads**", "**The fix**", "**Effort**", "## Summary",
                 "The three leaks that cost the most, in the order I would fix them."]
        found = [block.find(part) for part in shape]
        self.assertTrue(-1 not in found and found == sorted(found), list(zip(shape, found)))
        self.assertEqual(re.findall(r"(?m)^([1-9])\. \S", block[found[-1]:]), ["1", "2", "3"])
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "client.md"
            file.write_text(block, encoding="utf-8")
            done = subprocess.run([sys.executable, str(ROOT / "skills/cro/scripts/client_check.py"), str(file)],
                                  capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stdout), (0, "client_check: 0 FAIL, 0 WARN\n"))

    def test_rules_flag_the_one_example_and_the_check_gives_its_rule(self):
        parts = dict(self.read_parts()[1][1:])
        self.assertTrue(any("Example:" in line and "PageSpeed Insights" in line for line in parts["## Rules"]))
        check = "\n".join(parts["## The check"])
        self.assertIn("```bash\npython3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/client_check.py <client file>\n```", check)
        self.assertIn("fix every FAIL, read every WARN, and keep only measured facts about the client's own page", check)


class ModesReferenceTests(unittest.TestCase):
    def test_modes_reference_has_required_parts(self):
        text = (ROOT / "skills" / "cro" / "references" / "modes.md").read_text(encoding="utf-8")
        required = ("Search page", "Direct page", "GA4", "never picks a keyword",
                    "title", "meta description", "URL", "H1", "first sentence", "H2",
                    "home page", "not applicable")
        for part in required:
            self.assertIn(part, text, part)


class ModesRulingsTest(unittest.TestCase):
    PARTS = ["## The two modes", "## Keyword research comes first", "## The six placements", "## How the audit judges the hero"]

    def test_modes_parts_come_in_step_7_order(self):
        lines = (ROOT / "skills" / "cro" / "references" / "modes.md").read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines[0].startswith("# "), lines[0])
        self.assertLess(len(lines), 100)
        self.assertEqual([line for line in lines if line.startswith("## ")], self.PARTS)
        opening = [line for line in lines[1:lines.index(self.PARTS[0])] if line.strip()]
        self.assertTrue(opening, "a paragraph comes between the title and the first part")

    def test_modes_carries_the_archetype_examples_and_no_figure(self):
        text = (ROOT / "skills" / "cro" / "references" / "modes.md").read_text(encoding="utf-8")
        for example in ("Harbor Lane Cycles is a family workshop that offers bike repair for commuters and weekend riders.",
                        "Bike-Repair", "bicycle repair", "Bikerepair", "/en/"):
            self.assertIn(example, text)
        self.assertEqual(re.findall(r"\d", re.sub(r"\bH[1-6]s?\b|\bGA4\b", "", text)), [])


AUDIT = ROOT / "skills/cro/references/audit.md"
V1 = ROOT / "skills/conversion-page-audit/SKILL.md"
TEMPLATE = ROOT / "skills/conversion-page-audit/references/report-template.md"
EVAL = ROOT / "evals/manual/audit-could-not-check.md"
INVOCATIONS = (
    "python3 ${CLAUDE_PLUGIN_ROOT}/skills/conversion-page-audit/scripts/page_facts.py <url>",
    "${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py <url> --out <dir>",
    "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/speed_check.py <url> --out <file>",
    "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/score.py <sheet> --json",
    'python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/search_check.py <url> --keyword "<keyword>" --out <dir>/search.json --json',
    "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/client_check.py <client file>",
)


class AuditTextTests(unittest.TestCase):
    def test_audit_text_names_no_browser_mcp(self):
        for p in (AUDIT, V1, TEMPLATE, EVAL):
            t = p.read_text(encoding="utf-8")
            self.assertNotIn("mcp__", t, p.name)
            self.assertNotIn("Playwright MCP", t, p.name)

    def test_manual_eval_runs_cro_audit_and_names_the_branch_it_can_earn(self):
        t = flat(EVAL.read_text(encoding="utf-8"))
        self.assertIn("Run `/nca-conversion:cro audit` against", t)
        self.assertNotIn("Run `nca-conversion:conversion-page-audit` against", t)
        self.assertIn("`/cro audit` can earn only the Could not check branch of (b)", t)
        self.assertIn("launch_render.py", t)
        self.assertIn("Read the score sheet's `not_checked` reasons", t)

    def test_audit_text_uses_the_exact_script_invocations(self):
        t = AUDIT.read_text(encoding="utf-8")
        for s in INVOCATIONS:   # the six strings from the skeleton, verbatim
            self.assertIn(s, t)

    def test_audit_text_asks_the_four_questions_in_order(self):
        t = AUDIT.read_text(encoding="utf-8")
        pos = [t.index(q) for q in ("What's in it for me?", "Is it for me?", "Does it work?", "What do I do next?")]
        self.assertEqual(pos, sorted(pos))

    def test_audit_text_asks_where_the_traffic_comes_from(self):
        t = AUDIT.read_text(encoding="utf-8").lower()
        for s in ("where the traffic comes from", "cold outreach", "ads", "search"):
            self.assertIn(s, t)

    def test_audit_text_asks_the_mode_first(self):
        t = AUDIT.read_text(encoding="utf-8")
        self.assertNotIn("Page type is landing or homepage", t)
        self.assertLess(t.index("Search or Direct"), t.index("where the traffic comes from"))
        for s in ("GA4", "keyword", "variants", "never picks a keyword"):
            self.assertIn(s, t)

    def test_audit_runs_the_search_check_on_search_pages(self):
        t = AUDIT.read_text(encoding="utf-8")
        for s in ("search_check.py", "search.json", "## Search check", "Search pages only", "outside the score"):
            self.assertIn(s, t)
        self.assertLess(t.index("search_check.py"), t.index("score.py"))
        tpl = TEMPLATE.read_text(encoding="utf-8")
        self.assertLess(tpl.index("## Conversion Score"), tpl.index("## Search check"))
        self.assertLess(tpl.index("## Search check"), tpl.index("## Fix now"))

    def test_report_template_has_the_score_block(self):
        t = TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("## Conversion Score", t); self.assertIn("not checked", t)
        self.assertLess(t.index("## Conversion Score"), t.index("## Fix now"))

    def test_v1_audit_step_3_uses_render_check(self):
        t = V1.read_text(encoding="utf-8")
        self.assertIn('${CLAUDE_PLUGIN_DATA}/venv/bin/python', t)
        self.assertIn("render_check.py", t); self.assertIn("/cro setup", t)

    def test_v1_audit_description_is_the_engine_role(self):
        d = re.search(r"^description:\s*(.+)$", V1.read_text(encoding="utf-8"), re.M).group(1)
        self.assertIn("Use when /cro audit runs it, or when an unscored audit is asked for by name", d)
        self.assertNotIn("audit this page", d); self.assertLessEqual(len(d), 250)


class AuditRulingsTest(unittest.TestCase):
    HEADER = ("**Mode:** [Search (keyword: <keyword>) / Direct] · **Page role:** [homepage / service / landing] · "
              "**Traffic:** [cold outreach / ads / search / mixed / unknown] · **Register:** [archetype]")
    NO_KEYWORD = "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/search_check.py <url> --out <dir>/search.json --json"
    RENDER = "${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py <url> --out <dir>"

    def lines(self):
        return AUDIT.read_text(encoding="utf-8").splitlines()

    def steps(self):
        lines = self.lines()
        starts = [i for i, line in enumerate(lines) if re.match(r"\d+\. ", line)]
        return {int(lines[i].split(".")[0]): "\n".join(lines[i:j]) for i, j in zip(starts, starts[1:] + [len(lines)])}

    def test_step_one_asks_the_keyword_and_step_ten_applies_the_modes_line(self):
        steps = self.steps()
        self.assertIn("For a Search page also ask the keyword and its spelling variants", steps[1])
        self.assertIn("apply the line of the page's mode", steps[10])

    def test_audit_is_a_title_an_opening_and_fifteen_steps(self):
        lines = self.lines()
        self.assertTrue(lines[0].startswith("# ") and not lines[0].startswith("## "), lines[0])
        self.assertLess(len(lines), 100)
        self.assertEqual([int(line.split(".")[0]) for line in lines if re.match(r"\d+\. ", line)], list(range(1, 16)))
        self.assertEqual([line for line in lines[1:] if line.startswith("#")], [])
        opening = "\n".join(lines[1:lines.index(next(line for line in lines if line.startswith("1. ")))])
        for part in ("/cro audit <url> [mode] [keyword] [traffic] [page role] [register]",
                     "${CLAUDE_PLUGIN_ROOT}", "${CLAUDE_PLUGIN_DATA}", "full paths", "double quotes"):
            self.assertIn(part, opening)

    def test_step_11_carries_a_sample_sheet_that_score_accepts(self):
        sys.path.insert(0, str(ROOT / "skills" / "cro" / "scripts"))
        import score
        blocks = re.findall(r"```json\n(.*?)```", AUDIT.read_text(encoding="utf-8"), re.S)
        self.assertEqual(len(blocks), 1)
        step = self.steps()[11]
        self.assertIn("```json", step)
        self.assertIn("Never add the total by hand.", step)
        self.assertIn("Exit 2", step)
        sheet = json.loads(blocks[0])
        self.assertEqual(score.validate(sheet), [])
        first = sheet["factors"][0]  # a Search H1 with the keyword and no promise stays at the low anchor (score-anchors.md)
        if "no result" in first["evidence"]:
            self.assertLessEqual(first["score"], 3)
        self.assertEqual(list(sheet), ["page", "plugin_version", "mode", "page_role", "traffic", "register", "factors"])
        self.assertEqual([f["id"] for f in sheet["factors"]], list(range(1, 11)))
        self.assertTrue(any("not_checked" in f for f in sheet["factors"]))

    def test_step_4_and_step_5_cover_no_keyword_and_failure_exits(self):
        steps = self.steps()
        self.assertIn(self.NO_KEYWORD, steps[4])
        for part in ("apparent target", "not confirmed", '--variant "<variant>"'):
            self.assertIn(part, steps[4])
        for n in (4, 5):
            self.assertRegex(steps[n], r"\bexits? 3\b")
            self.assertIn("Could not check", steps[n])

    def test_step_5_renders_through_render_check_only(self):
        step = self.steps()[5]
        for part in (self.RENDER, "Rendered evidence comes only from the plugin's guarded routes, which share the analytics guard in `cro_runtime.py`.",
                     "No form is sent and nothing is clicked.", "run `/cro setup`", "layout evidence only",
                     "render.json", "first-screen"):
            self.assertIn(part, step)

    def test_factor_10_and_factor_2_read_what_was_measured_or_given(self):
        steps = self.steps()
        for part in ("speed.json", "horizontal_scroll", "could not check", "not checked"):
            self.assertIn(part, steps[9])
        self.assertNotIn("tap target", AUDIT.read_text(encoding="utf-8").lower())
        self.assertIn("the ad, email or message", steps[1])
        self.assertIn("audience naming alone", steps[7])

    def test_header_line_and_output_paths(self):
        steps = self.steps()
        self.assertIn(self.HEADER, steps[12])
        for part in ("<project folder>/Conversion Audit — <Page> — <YYYY-MM-DD>.md", "— client.md",
                     "<project folder>/_audit-data/<page-slug>-<YYYY-MM-DD>/", "score.json", "speed.json", "render/",
                     "search.json", "wherever your project keeps audit output", "outputs/"):
            self.assertIn(part, steps[14])

    def test_files_are_named_by_their_full_paths(self):
        steps = self.steps()
        for n, name in ((1, "cro/references/modes.md"), (2, "conversion-page-audit/references/evidence-rules.md"),
                        (8, "conversion-page-audit/references/audit-framework.md"), (10, "cro/references/score-anchors.md"),
                        (12, "conversion-page-audit/references/report-template.md"), (13, "cro/references/client-version.md")):
            self.assertIn("${CLAUDE_PLUGIN_ROOT}/skills/" + name, steps[n])

    def test_v1_rule_and_step_3(self):
        text = V1.read_text(encoding="utf-8")
        self.assertIn("\nallowed-tools: Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/conversion-page-audit/scripts/page_facts.py *) "
                      "Bash(${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py *)\n", text)
        self.assertIn("`" + self.RENDER + "`", text)
        step = " ".join(text[text.index("\n3. "):text.index("\n4. ")].split())
        for part in ("**Get a rendered capture with `" + self.RENDER + "`.**",
                     "Rendered evidence comes only from the plugin's guarded routes, which share the analytics guard in `cro_runtime.py`.",
                     '**if the venv is missing, every rendered-only check goes to Could not check, with the reason and "run `/cro setup`", never to Not a problem.**',
                     "exits 3", "Static markup cannot see layout, scroll-gated content, consent-gated tags, or anything CSS hides."):
            self.assertIn(part, step)

    def test_template_lists_the_ten_factors_and_keeps_lines_apart(self):
        sys.path.insert(0, str(ROOT / "skills" / "cro" / "scripts"))
        import score
        text = TEMPLATE.read_text(encoding="utf-8")
        rows = [line for line in text.splitlines() if re.match(r"\| \d+\. ", line)]
        self.assertEqual(rows, [f"| {n}. {name} | [0 to 10, or not checked] | [evidence, or what blocked the check] |"
                                for n, name in enumerate(score.FACTORS, start=1)])
        self.assertIn("An unscored audit leaves out this block", text[text.index("## Conversion Score"):text.index("## Search check")])
        block = text[text.index("## Search check"):text.index("## Fix now")]
        for label in ("**Keyword:**", "| Placement |", "[one row per placement", "**Headings (<headings_scope>):**", "**Body:**"):
            self.assertIn("\n\n" + label, block)
        self.assertIn("**Headings (<headings_scope>):**", audit_step(12))
        self.assertIn("| Title | [found / missing / not applicable / not checked] |", block)
        self.assertIn("\n\n**Apparent target:** [only when the keyword is not confirmed:", block)


CRO = ROOT / "skills/cro/SKILL.md"
KICKOFF = ROOT / "skills/cro/references/kickoff.md"
README = ROOT / "README.md"


def frontmatter_and_body(path):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    marks = [i for i, line in enumerate(lines) if line.rstrip("\n") == "---"][:2]
    return "".join(lines[marks[0] + 1:marks[1]]), "".join(lines[marks[1] + 1:])


def cro_parts():
    text = CRO.read_text(encoding="utf-8")
    fm, body = frontmatter_and_body(CRO)
    name = re.search(r"^name:\s*(.+)$", fm, re.M).group(1)
    desc = re.search(r'^description:\s*"(.+)"$', fm, re.M).group(1)
    return text, fm, body, name, desc


def table_words(text):
    # first cell of each table row, backticks and <...> removed, first word kept
    rows = [line for line in text.splitlines() if line.startswith("|")][2:]
    return [re.sub(r"<[^>]*>", "", row.split("|")[1].replace("`", "")).split()[0] for row in rows]


class CroSkillTests(unittest.TestCase):
    def test_cro_skill_frontmatter(self):
        text, fm, body, name, desc = cro_parts()
        self.assertEqual(check_frontmatter.check_frontmatter(text), [])
        self.assertIn("name: cro", fm); self.assertIn("license: MIT", fm); self.assertIn("version: " + VERSION, fm)

    def test_cro_description_rules(self):
        text, fm, body, name, desc = cro_parts()
        self.assertTrue(desc.startswith("Use when")); self.assertLessEqual(len(desc), 500)
        for s in ("audit this page", "CRO audit"): self.assertIn(s, desc)

    def test_cro_body_under_500_words(self):
        text, fm, body, name, desc = cro_parts()
        self.assertLess(len(body.split()), 500)

    def test_cro_command_table_matches_slice_3(self):
        text, fm, body, name, desc = cro_parts()
        words = table_words(body)
        self.assertEqual(words, ["(none)", "audit", "setup", "doctor", "offer", "sweep", "research",
                                 "page", "hero", "wireframe", "vsl", "design", "check", "form",
                                 "data", "compare", "diagnose"])
        statuses = [line.split("|")[3].strip() for line in body.splitlines()
                    if line.startswith("| ") and not line.startswith(("| Command", "| ---"))]
        self.assertEqual(statuses, [row[2] for row in CroRulingsTest.ROWS])

    def test_every_routed_file_and_skill_exists(self):
        text, fm, body, name, desc = cro_parts()
        # each references/<x>.md and skills/cro/scripts/<x>.py named in the body exists
        named = re.findall(r"(?:skills/([a-z-]+)/)?(references|scripts)/([A-Za-z0-9_-]+\.(?:md|py))", body)
        self.assertTrue(named)
        for folder, kind, file in named:
            self.assertTrue((ROOT / "skills" / (folder or "cro") / kind / file).is_file(), f"{folder or 'cro'}/{kind}/{file}")
        # each of offer-architect, copy-sweeps, audience-research, conversion-page-build,
        # hook-lab, design-handoff named in the body has a SKILL.md
        for skill in ("offer-architect", "copy-sweeps", "audience-research", "conversion-page-build", "hook-lab", "design-handoff"):
            self.assertIn(skill, body)
            self.assertTrue((ROOT / "skills" / skill / "SKILL.md").is_file(), skill)

    def test_allowed_tools_name_existing_scripts(self):
        text, fm, body, name, desc = cro_parts()
        allowed = re.search(r"^allowed-tools:\s*(.+)$", fm, re.M).group(1)
        rules = re.findall(r"Bash\((.*?) \*\)", allowed)
        # the path after ${CLAUDE_PLUGIN_ROOT}/ exists
        for rule in rules:
            self.assertTrue((ROOT / rule.split("${CLAUDE_PLUGIN_ROOT}/", 1)[1]).is_file(), rule)
        # the scripts named are exactly slice 2's nine plus slice 3's nine; form_consent.py is in none
        self.assertEqual(sorted(Path(rule).stem for rule in rules),
                         sorted(["setup", "doctor", "page_facts", "render_check", "speed_check", "score", "search_check", "client_check", "deck_check",
                                 "wire_check", "design_check", "site_check", "asset_text_check", "redirect_check", "clarity_export",
                                 "compare", "launch_render", "form_check"]))

    def test_listing_estimate_within_ceiling(self):
        # sum of len(name)+len(description) over every skills/*/SKILL.md, times 1140/3047, is <= 1350:
        # v1's 3,047 characters measured 1,140 tokens with `claude plugin details` (v1 plan, Task 8.4),
        # so characters/4 would under-count by about a third; the ceiling is about 3,608 characters
        paths = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(paths), 8)
        total = 0
        for path in paths:
            fm, body = frontmatter_and_body(path)
            total += len(re.search(r"^name:\s*(.+)$", fm, re.M).group(1))
            total += len(re.search(r'^description:\s*"(.+)"$', fm, re.M).group(1))
        self.assertLessEqual(total * 1140 / 3047, 1350)

    def test_kickoff_names_every_phase_and_the_questions(self):
        text = KICKOFF.read_text(encoding="utf-8").lower()
        for s in ("decide", "research", "brief and offer", "copy", "wireframe", "style guide", "design", "build",
                  "pre-launch", "launch", "after launch", "mode pending",
                  "own site or client", "page type", "mode", "keyword research", "offer state", "traffic source",
                  "language", "deadline", "material on hand"):
            self.assertIn(s, text)

    def test_manifests_name_the_front_door(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        for description in (plugin["description"], market["plugins"][0]["description"]):
            self.assertIn("/nca-conversion:cro", description)


class CroRulingsTest(unittest.TestCase):
    ROOT_RULE = "Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/"
    FRONTMATTER = (
        "name: cro\n"
        "description: \"Use when the user types /nca-conversion:cro, asks to audit or score a landing page or homepage, "
        "says 'audit this page', 'review my landing page', 'CRO audit', 'conversion audit' or 'why isn't this converting', "
        "or starts a landing page or site project and wants the conversion process: research, page copy, a hero or a "
        "hero video script.\"\n"
        "license: MIT\n"
        "allowed-tools: " + " ".join([
            ROOT_RULE + "cro/scripts/setup.py *)", ROOT_RULE + "cro/scripts/doctor.py *)",
            ROOT_RULE + "conversion-page-audit/scripts/page_facts.py *)",
            "Bash(${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/render_check.py *)",
            ROOT_RULE + "cro/scripts/speed_check.py *)", ROOT_RULE + "cro/scripts/score.py *)",
            ROOT_RULE + "cro/scripts/search_check.py *)", ROOT_RULE + "cro/scripts/client_check.py *)",
            ROOT_RULE + "cro/scripts/deck_check.py *)",
            ROOT_RULE + "cro/scripts/wire_check.py *)", ROOT_RULE + "cro/scripts/design_check.py *)",
            ROOT_RULE + "cro/scripts/site_check.py *)", ROOT_RULE + "cro/scripts/asset_text_check.py *)",
            ROOT_RULE + "cro/scripts/redirect_check.py *)", ROOT_RULE + "cro/scripts/clarity_export.py *)",
            ROOT_RULE + "cro/scripts/compare.py *)",
            "Bash(${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/launch_render.py *)",
            "Bash(${CLAUDE_PLUGIN_DATA}/venv/bin/python ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/form_check.py *)"]) + "\n"
        "metadata:\n"
        "  version: " + VERSION + "\n")
    ROWS = [("(none)", "`references/kickoff.md`", "ready"), ("`audit <url>`", "`references/audit.md`", "ready"),
            ("`setup`", "`references/setup.md`", "ready"), ("`doctor`", "`references/setup.md`", "ready"),
            ("`offer`", "the `offer-architect` skill", "ready (v1 skill)"), ("`sweep`", "the `copy-sweeps` skill", "ready (v1 skill)"),
            ("`research`", "`references/research.md`, with the `audience-research` skill", "ready"),
            ("`page <brief>`", "`references/page.md`, with the `conversion-page-build` skill", "ready"),
            ("`hero`", "`references/hero.md`, with the `hook-lab` skill", "ready"),
            ("`wireframe`", "`references/wireframe.md`, with the `design-handoff` skill", "ready"),
            ("`vsl`", "`references/vsl.md`", "ready"), ("`design`", "`references/design.md`", "ready"),
            ("`check`", "`references/check.md`", "ready"), ("`form`", "`references/form.md`", "ready"),
            ("`data`", "`references/data.md`", "ready"), ("`compare`", "`references/compare.md`", "ready"),
            ("`diagnose`", "`references/diagnose.md`", "ready")]
    TABLE = "\n".join(["| Command | Goes to | Status |", "| --- | --- | --- |"] + [f"| {a} | {b} | {c} |" for a, b, c in ROWS]) + "\n"
    PHASES = "\n".join([
        "| Phase | Command | Status |", "| --- | --- | --- |",
        "| 0. Decide | `/cro` with no command (this kickoff); `/cro diagnose <url>` for a prospect's site | ready |",
        "| 1. Research | `/cro research`; `/cro data` when the site has GA4 or Clarity | ready; a Search project opens it with keyword research |",
        "| 2. Brief and offer | `/cro offer` | ready (v1 skill) |",
        "| 3. Copy | `/cro page`, `/cro hero`, `/cro vsl` | ready |",
        "| 4. Wireframe | `/cro wireframe` | ready |",
        "| 5. Style guide | `/cro design` | ready |",
        "| 6. Design | `/cro design` | ready |",
        "| 7. Build | none | outside the plugin |",
        "| 8. Pre-launch | `/cro check`, `/cro form` | ready |",
        "| 9. Launch | none | outside the plugin |",
        "| 10. After launch | `/cro audit` again, then `/cro compare` | ready |"]) + "\n"
    PATHS = ("Reference files write this plugin's folder as CLAUDE_PLUGIN_ROOT and its data folder as CLAUDE_PLUGIN_DATA, "
             "each inside a dollar sign and braces. The shell does not know those names: in every command you run and every "
             "file you read, put `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_PLUGIN_DATA}` in their place.")

    def test_frontmatter_is_the_ruled_block(self):
        fm, body = frontmatter_and_body(CRO)
        self.assertEqual(fm, self.FRONTMATTER)

    def test_body_routes_and_states_its_rules(self):
        fm, body = frontmatter_and_body(CRO)
        self.assertIn(self.TABLE, body)
        self.assertEqual(len([line for line in body.splitlines() if line.startswith("|")]), 19)
        for part in ("`$0`", "`$ARGUMENTS`", self.PATHS, "Rendered evidence comes only from the plugin's guarded routes",
                     "`python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/setup.py --data-dir ${CLAUDE_PLUGIN_DATA}`",
                     "`python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/doctor.py --data-dir ${CLAUDE_PLUGIN_DATA}`",
                     "`references/client-version.md`"):
            self.assertIn(part, " ".join(body.split()))
        self.assertRegex(body, r"(?i)no subagents")
        self.assertRegex(body, r"(?i)show (the|this) table")
        self.assertEqual(re.findall(r"\$[1-9]", body), [])
        self.assertNotIn(chr(0x2014), body); self.assertNotIn(chr(0x2013), body)
        self.assertNotIn("Later list", body)
        self.assertIn("A row that names a reference file and a skill: read and follow the reference file; "
                      "its steps say when to use the skill.", " ".join(body.split()))
        self.assertIn("- Run `setup.py` only when the user typed `setup`. In any other command, report that the runtime is missing "
                      "and say to run `/cro setup`. Then go on only where the procedure says how to go on without it; "
                      "otherwise stop.", " ".join(body.split()))

    def test_kickoff_parts(self):
        text = KICKOFF.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertTrue(lines[0].startswith("# ") and not lines[0].startswith("## "), lines[0])
        self.assertLess(len(lines), 100)
        self.assertEqual([line for line in lines if line.startswith("## ")], ["## The first questions", "## The build phases"])
        self.assertIn(self.PHASES, text)
        self.assertLess(text.index(self.PHASES), len(text))
        self.assertGreater(text.index(self.PHASES), text.index("## The build phases"))
        for part in ("${CLAUDE_PLUGIN_ROOT}/skills/cro/references/modes.md", "mode pending: keyword research",
                     "never picks a keyword", "If your project has its own build SOP, follow its phases.",
                     "starts no subagents", "claude-seo", "seo-dataforseo", "GA4"):
            self.assertIn(part, " ".join(text.split()))
        self.assertNotIn(chr(0x2014), text); self.assertNotIn(chr(0x2013), text)
        self.assertNotIn("```", text)

    def test_readme_v2_section(self):
        text = README.read_text(encoding="utf-8")
        self.assertIn("\n## The front door\n", text)
        start = text.index("\n## The front door\n")
        self.assertLess(text.index("\n## Install\n"), start)
        self.assertLess(start, text.index("\n## The toggle, and why it exists\n"))
        section = text[start:text.index("\n## ", start + 1)]
        self.assertIn(self.TABLE, section)
        flat = " ".join(section.split())
        for part in ("/nca-conversion:cro", "/nca-conversion:cro setup", "/nca-conversion:cro doctor", "PageSpeed", "~/.config/nca-conversion/pagespeed.key",
                     "GET, HEAD and OPTIONS", "Chrome user agent", "blocked request", "Search page", "Direct page",
                     "outside the score", "never picks a keyword"):
            self.assertIn(part, flat)
        self.assertRegex(flat, r"(?i)no form")
        said = "A bare `/cro` can run the `cro` of another plugin, so every command in this README is written in full."
        self.assertIn(said, flat)
        self.assertNotRegex(" ".join(text.split()).replace(said, ""), r"(?<![:\w])/cro\b")
        self.assertNotIn(chr(0x2014), section); self.assertNotIn(chr(0x2013), section)

    def test_readme_lists_four_commands_ready_and_the_permissions_command(self):
        text = README.read_text(encoding="utf-8")
        start = text.index("\n## The front door\n")
        section = text[start:text.index("\n## ", start + 1)]
        for word in ("`research`", "`page <brief>`", "`hero`", "`vsl`"):
            row = next(line for line in section.splitlines() if line.startswith("| " + word + " |"))
            self.assertTrue(row.endswith("| ready |"), row)
        sub = section[section.index("### Script permissions last one turn"):]
        sub = " ".join(sub[:sub.index("\n### ", 5)].split())
        for part in ("/nca-conversion:cro setup --permissions", ".claude/settings.local.json"):
            self.assertIn(part, sub)

    def test_readme_listing_sentence(self):
        flat = " ".join(README.read_text(encoding="utf-8").split())
        self.assertNotIn("about 1,140 tokens", flat)
        self.assertIn("For this plugin the listing stays under about 1,350 tokens, and `claude plugin details nca-conversion` "
                      "reports the live figure.", flat)

    def test_manifests_carry_the_ruled_descriptions(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["description"], "Conversion-centred landing page work: audience research, offer design, page copy, "
                         "conversion audit, copy editing, hooks, and design handoff. Framework-driven, register-aware. "
                         "Start with /nca-conversion:cro.")
        entry = market["plugins"][0]["description"]
        self.assertTrue(entry.startswith("Eight skills for conversion-centred landing page work: "), entry[:40])
        self.assertTrue(entry.endswith(" Start with /nca-conversion:cro."), entry[-40:])
        self.assertEqual(market["metadata"]["description"], "The No-Code Alchemist's conversion and landing page toolkit")
        self.assertEqual((plugin["version"], market["metadata"]["version"]), (VERSION, VERSION))


class RoundFixesTest(unittest.TestCase):
    """Task 12: the approved round fixes, one check each."""

    @staticmethod
    def read(*parts):
        return ROOT.joinpath(*parts).read_text(encoding="utf-8")

    @staticmethod
    def factor_section(text, number):
        start = text.index("\n## %d. " % number)
        end = text.find("\n## ", start + 1)
        return text[start:end if end != -1 else len(text)]

    def test_heading_counts_say_their_scope(self):
        for parts in (("skills", "cro", "references", "modes.md"), ("skills", "cro", "references", "audit.md")):
            text = " ".join(self.read(*parts).split())
            self.assertIn("above the footer", text, "/".join(parts))
            self.assertIn("no footer element found", text, "/".join(parts))
            self.assertNotIn("whole page, footer " + "included", text, "/".join(parts))  # the old label is split on purpose, so this file never holds it as one string

    def test_report_template_starts_with_its_own_frontmatter(self):
        text = self.read("skills", "conversion-page-audit", "references", "report-template.md")
        block = "---\ntype: audit\npage: <the audited URL>\ndate: <YYYY-MM-DD>\n---\n"
        self.assertIn(block, text)
        self.assertNotIn("author:", text)

    def test_factor_10_without_a_phone_scroll_scores_five_at_most(self):
        audit = " ".join(self.read("skills", "cro", "references", "audit.md").split())
        step = audit[audit.index("9. Factor 10"):audit.index("10. Missing")]
        self.assertIn("scores 5 at most", step)
        anchors = self.read("skills", "cro", "references", "score-anchors.md")
        self.assertIn("scores 5 at most", " ".join(self.factor_section(anchors, 10).split()))

    def test_readme_says_script_permissions_last_one_turn(self):
        text = " ".join(self.read("README.md").split())
        for part in ("turn that invokes", "https://code.claude.com/docs/en/skills", "Pre-approve tools for a skill",
                     "/nca-conversion:cro audit https://example.com/ mode: Direct; traffic: ads; page role: landing page"):
            self.assertIn(part, text)

    def test_two_anchor_gaps_are_closed(self):
        anchors = self.read("skills", "cro", "references", "score-anchors.md")
        self.assertIn("adds one point at most", " ".join(self.factor_section(anchors, 2).split()))
        low = [line for line in self.factor_section(anchors, 10).split("\n") if line.startswith("- **3:**")]
        self.assertEqual(len(low), 1)
        self.assertIn("over 600 ms (Source: Google, Total Blocking Time, 2019)", low[0])


def read(*parts):
    return ROOT.joinpath(*parts).read_text(encoding="utf-8")


def flat(text):
    return " ".join(text.split())


def audit_step(number):
    audit = flat(read("skills", "cro", "references", "audit.md"))
    start = audit.index(" %d. " % number)
    end = audit.find(" %d. " % (number + 1), start)
    return audit[start:end if end != -1 else len(audit)]


def factor(number):
    return RoundFixesTest.factor_section(read("skills", "cro", "references", "score-anchors.md"), number)


def audit():
    return read("skills", "cro", "references", "audit.md")


def how_to_score():
    text = read("skills", "cro", "references", "score-anchors.md")
    start = text.index("\n## How to score")
    end = text.find("\n## ", start + 1)
    return text[start:end if end != -1 else len(text)]


def cpa_skill():
    return read("skills", "conversion-page-audit", "SKILL.md")


def audit_framework():
    return read("skills", "conversion-page-audit", "references", "audit-framework.md")


def form_audit():
    return read("skills", "conversion-page-audit", "references", "form-and-signup-audit.md")


def factor_bands(number):
    """The 3, 6 and 9 bullet lines of factor `number`'s section in score-anchors.md, in that order."""
    section = RoundFixesTest.factor_section(read("skills", "cro", "references", "score-anchors.md"), number)
    lines = section.split("\n")
    return [next(line for line in lines if line.startswith("- **%d:**" % band)) for band in (3, 6, 9)]


class AuditSlice2Tests(unittest.TestCase):
    def test_audit_reads_the_brief_or_names_its_absence(self):
        s = flat(audit_step(1))
        self.assertIn("If a Conversion Brief exists for the page, read it first", s)
        self.assertIn("If none exists, say so in the report's header as a limitation", s)

    def test_static_and_rendered_differ_is_a_finding(self):
        s = flat(audit_step(5))
        self.assertIn("When page_facts.py and render.json disagree on copy, such as a button or a heading, use the rendered text", s)
        self.assertIn("do not file it under Could not check", s)

    def test_facts_step_counts_buttons_from_links_and_saves_the_facts(self):
        s = flat(audit_step(3))
        self.assertIn("Count buttons from `links`", s)
        self.assertIn("--out <dir>/facts.json", s)
        self.assertIn("After the run, read `<dir>/facts.json`", s)
        self.assertIn("prints one summary line", s)
        v1 = flat((ROOT / "skills/conversion-page-audit/SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("page_facts.py <url> --out <dir>/facts.json", v1)
        self.assertIn("read `<dir>/facts.json`", v1)

    def test_audit_names_the_form_and_test_references(self):
        self.assertIn("form-and-signup-audit.md", flat(audit_step(8)))
        self.assertIn("test-design.md", flat(audit()))

    def test_test_design_states_the_low_traffic_rule(self):
        t = flat((ROOT / "skills/conversion-page-audit/references/test-design.md").read_text(encoding="utf-8"))
        for s in ('Route confirmed defects to "Fix now"', "name the qualitative alternative",
                  "with no traffic context attached"):
            self.assertIn(s, t)

    def test_sheet_carries_plugin_version_and_the_folder_lists_facts(self):
        self.assertIn('"plugin_version": "%s"' % VERSION, audit_step(11))
        self.assertIn(".claude-plugin/plugin.json", flat(audit_step(11)))
        self.assertIn("facts.json", flat(audit_step(14)))

    def test_v1_files_say_links_holds_every_link(self):
        af, fa, sk = flat(audit_framework()), flat(form_audit()), flat(cpa_skill())
        self.assertIn("`page_facts.py`'s `ctas` array is the hint-matched part of its `links` array, which lists every link and "
                      "button in the static markup, in page order.", af)
        self.assertIn("Confirm a genuine absence from `links`, and from the rendered page if `render_check.py` ran, never from "
                      "`ctas` alone coming up short.", af)
        self.assertIn("The script's `links` array lists every `<a>` and `<button>` unfiltered, so confirm a genuine absence from "
                      "`links` or from the rendered page, never by `ctas` alone coming up short of anything social-auth-shaped.", fa)
        self.assertIn("It returns twelve keys parsed from static markup only: `url`, `title`, `meta_description`, `headings`, "
                      "`links`, `has_footer`, `ctas`, `forms`, `schema_types`, `images`, `lcp_candidates`, `notes`.", sk)
        for text in (af, fa):
            self.assertNotIn("does not expose", text)

    def test_anchors_read_the_slots_the_button_and_proof_beside_it(self):
        f3 = factor(3)
        self.assertIn("above the H1", f3)
        self.assertIn("directly under the H1", f3)
        self.assertIn("under the button", f3)
        self.assertIn("after nearly every major section", factor(4))
        self.assertIn("beside each button", factor(6))
        self.assertIn("Changed in 0.3.0: factors 3, 4 and 6", how_to_score())

    def test_step_9_says_what_a_null_measure_means(self):  # minor 111
        s = flat(audit_step(9))
        self.assertIn("A measure that `speed.json` holds as null (the performance score, LCP, TBT or CLS) was not measured", s)
        self.assertIn("When every measure is null, factor 10 is not checked.", s)


class FinalReviewFixesTest(unittest.TestCase):
    read = staticmethod(read)
    flat = staticmethod(flat)
    audit_step = staticmethod(audit_step)

    def test_step_5_reads_a_partial_render_by_viewport(self):
        step = self.audit_step(5)
        self.assertNotIn("When the script exits 3 the page did not load", step)
        for part in ("every viewport present under `viewports` is usable", "`could_not_check` holds the reason",
                     "Only what is missing goes to Could not check", "exit code alone decides nothing"):
            self.assertIn(part, step)


    def test_step_7_sends_a_blank_element_to_could_not_check(self):
        step = self.audit_step(7)
        for part in ("looks blank or unfinished (a map, a video, a 3D viewer)", "Could not check", "not scored low",
                     "in the other view first"):
            self.assertIn(part, step)

    def test_readme_says_a_blank_element_may_be_the_capture(self):
        text = self.flat(self.read("README.md"))
        section = text[text.index("### Rendered checks and your client's analytics"):]
        section = section[:section.index("### Script permissions")]
        self.assertIn("web workers are off", section.lower())
        self.assertIn("map, video or 3D viewer", section)

    def test_readme_does_not_promise_a_clean_analytics_record(self):
        text = self.flat(self.read("README.md"))
        self.assertNotIn("so a test visit never lands in the client's reports", text)
        self.assertIn("common analytics and tag hosts are blocked", text)
        self.assertIn("every request is logged in `network-log.json`", text)
        self.assertIn("a finite list is not a guarantee", text.lower())

    def test_step_5_reads_the_network_log_for_trackers(self):
        step = self.audit_step(5)
        self.assertIn("`network-log.json`", step)
        self.assertIn("completed third-party requests that look like trackers", step)

    @NEEDS_GIT
    def test_no_playwright_mcp_text_is_left_in_the_tracked_repo(self):
        phrase = "Playwright" + " MCP"
        files = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
        hits = []
        for name in files:
            path = ROOT / name
            if not name or name == "scripts/test_repo.py" or not path.is_file():
                continue
            try:
                if phrase in path.read_text(encoding="utf-8"):
                    hits.append(name)
            except UnicodeDecodeError:
                continue
        self.assertEqual(hits, [])

    def test_setup_reference_says_the_key_line_is_for_bash(self):
        text = self.flat(self.read("skills", "cro", "references", "setup.md"))
        before = text[:text.index("umask 077")]
        self.assertIn("is for bash", before[before.rindex("5. In your own terminal"):])

    def test_readme_names_platform_and_python(self):
        text = self.flat(self.read("README.md"))
        self.assertIn("Built and tested on Linux with bash; needs Python 3.10 or later, and uses Chrome, or Playwright's bundled Chromium when Chrome is not installed.", text)

    def test_readme_says_pagespeed_runs_outside_the_block_list(self):
        text = self.flat(self.read("README.md"))
        section = text[text.index("### Rendered checks and your client's analytics"):]
        section = section[:section.index("### Script permissions")]
        self.assertIn("loads the page on Google's servers", section)
        self.assertIn("blocks nothing", section)
        self.assertIn("is not known", section)
        self.assertIn("local Lighthouse runs with the blocked hosts stopped", section)

    def test_client_version_byline_is_never_invented(self):
        text = self.flat(self.read("skills", "cro", "references", "client-version.md"))
        for part in ("use the name the user gave for this report", "if none was given, ask",
                     "Never take a name from the page, the conversation's context or memory"):
            self.assertIn(part, text)
        self.assertNotIn("Never take a name", text[text.index("```"):text.rindex("```")])

    def test_step_13_checks_a_miss_against_the_page(self):
        step = self.audit_step(13)
        for part in ("check each MISSING from the Search check against the page itself", "an abbreviation can end the first sentence early",
                     "`/index.html`"):
            self.assertIn(part, step.replace("Check each MISSING", "check each MISSING"))


class AuditStep7Tests(unittest.TestCase):
    def test_step_7_scores_the_rest_of_the_first_screen(self):
        s = flat(audit_step(7))
        self.assertIn("The factor is still scored on the rest of the first screen", s)
        self.assertIn("goes to not_checked only when that element was its only evidence", s)
        self.assertIn("An element broken in both views with a visible error", s)

    def test_factor_10_names_lab_cls_in_every_band(self):
        bands = factor_bands(10)            # the 3, 6 and 9 bullets of section 10, in order
        self.assertEqual(len(bands), 3)
        for band, value in zip(bands, ("over 0.25", "over 0.1 and up to 0.25", "0.1 or less")):
            self.assertIn("CLS", band); self.assertIn(value, band)
            self.assertIn("(Source: Google, Cumulative Layout Shift", band)


class PublicWordingTests(unittest.TestCase):
    OWNER_NAME_EXEMPT = ("CONTRIBUTORS.md", "CITATION.cff", "LICENSE")

    def public_files(self):
        """Tracked README.md, ATTRIBUTION.md, skills/ .md and .py files, and every tracked .md, .yml and .cff file."""
        files = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True, check=True).stdout.split("\n")
        for name in files:
            if not name:
                continue
            old_set = name in ("README.md", "ATTRIBUTION.md") or (name.startswith("skills/") and name.endswith((".md", ".py")))
            if (old_set or name.endswith((".md", ".yml", ".cff"))) and (ROOT / name).is_file():
                yield name

    @NEEDS_GIT
    def test_public_text_names_no_owner_or_private_skill(self):
        owner = re.compile(r"\b" + "I" + "an" + r"\b")
        private_skill = "ian" + "-voice"
        hits = []
        for name in self.public_files():
            for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").splitlines(), 1):
                if (owner.search(line) and name not in self.OWNER_NAME_EXEMPT) or private_skill in line:
                    hits.append(f"{name}:{number}")
        self.assertEqual(hits, [])

    @NEEDS_GIT
    def test_public_text_names_no_vault_and_no_c_file(self):
        needles = ("va" + "ult", "03 Pro" + "jects", "_Rese" + "arch", "[" + "C]")
        hits = []
        for name in self.public_files():
            for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").splitlines(), 1):
                if any(n in (line.lower() if n == needles[0] else line) for n in needles):
                    hits.append(f"{name}:{number}")
        self.assertEqual(hits, [])

    @NEEDS_GIT
    def test_privacy_check_passes_on_tracked_files(self):
        out, before = io.StringIO(), Path.cwd()
        os.chdir(ROOT)  # the check finds its repository from the current folder
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = check_privacy.main([])
        finally:
            os.chdir(before)
        self.assertEqual(code, 0, out.getvalue())


class CarriedFrom021Tests(unittest.TestCase):
    def test_factor_10_middle_band_starts_above_the_good_limit(self):
        line = next(l for l in factor(10).split("\n") if l.startswith("- **6:**"))
        for part in ("over 0.1", "over 2.5 s", "over 200 ms"):
            self.assertIn(part, line)
        for part in ("2.5 to 4 s", "200 to 600 ms", "0.1 to 0.25"):
            self.assertNotIn(part, line)

    def test_two_sentences_keep_the_instruction_without_the_claim(self):
        forms = flat(read("skills", "conversion-page-audit", "references", "form-and-signup-audit.md"))
        self.assertNotIn("usually loses to a multi-step flow", forms)
        self.assertIn("multi-step", forms)
        self.assertIn("progress indicator", forms)
        psychology = flat(read("skills", "conversion-page-build", "references", "conversion-psychology.md"))
        self.assertNotIn("outperforms a long one", psychology)
        self.assertNotIn("clearly beats", psychology)
        self.assertIn("**Value stack**", psychology)
        self.assertIn("tiers", psychology)


class SetupPermissionsTests(unittest.TestCase):
    def test_setup_reference_names_the_permissions_step(self):
        text = (ROOT / "skills" / "cro" / "references" / "setup.md").read_text(encoding="utf-8")
        self.assertIn("merge", text.lower())  # the permissions section opens with "Merge": the printed rules go into the existing allow list
        for needle in ("--permissions", "settings.local.json", "claude plugin update",
                       "python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/setup.py --permissions --plugin-root ${CLAUDE_PLUGIN_ROOT} --data-dir ${CLAUDE_PLUGIN_DATA}"):
            self.assertIn(needle, text)


HERO_BUILD = ROOT / "skills" / "hook-lab" / "references" / "hero-build.md"
HEADLINE_FORMULAS = ROOT / "skills" / "hook-lab" / "references" / "headline-formulas.md"
HOOK_LAB = ROOT / "skills" / "hook-lab" / "SKILL.md"
HERO_HEADS = ["## The headline build", "## The subheadline build", "## The two proof slots", "## The button",
              "## By mode", "## By awareness", "## Register translation", "## Register notes"]


def hero_build():
    return HERO_BUILD.read_text(encoding="utf-8")


def hero_section(n):
    # the n-th "## " section (1 to 8, in HERO_HEADS order), from its heading to the next "## "
    text = hero_build()
    start = text.index(HERO_HEADS[n - 1])
    end = text.find("\n## ", start + 1)
    return text[start:] if end == -1 else text[start:end]


def table_rows(text):
    rows = [l for l in text.splitlines() if l.startswith("|")]
    cells = [[c.strip() for c in l.strip().strip("|").split("|")] for l in rows]
    return [c for c in cells if not all(re.fullmatch(r":?-{3,}:?", x) for x in c)][1:]


def hook_lab_body():
    return frontmatter_and_body(HOOK_LAB)[1]


def headline_formulas():
    return HEADLINE_FORMULAS.read_text(encoding="utf-8")


def group_g(text):
    start = text.index("## G. Imperatives, and what a button may say")
    end = text.find("\n## ", start + 1)
    return text[start:] if end == -1 else text[start:end]


class HeroBuildTests(unittest.TestCase):
    def test_hero_build_has_its_parts_in_order(self):
        lines = hero_build().splitlines()
        self.assertEqual([l for l in lines if l.startswith("## ")], HERO_HEADS)

    def test_headline_build_names_its_parts_and_the_without_option(self):
        for part in ("end result", "how long it takes", "how the buyer feels", "a figure the brief supports",
                     "without", "the objection the brief records"):
            self.assertIn(part, flat(hero_section(1)))

    def test_subheadline_is_pain_to_solution(self):
        for part in ("tired of", "the old way", "two or three ways"):
            self.assertIn(part, flat(hero_section(2)))

    def test_proof_slots_come_from_the_brief(self):
        for part in ("prooftop", "proof strip", "under the button", "above the H1", "directly under the H1",
                     "body face", "sentence case", "never a pill", "[NEEDED:", "never invent", "recorded departure"):
            self.assertIn(part, flat(hero_section(3)))

    def test_call_out_above_the_h1_leaves_the_strip_two_kinds_of_proof(self):
        self.assertIn("`prooftop` holds an audience call-out above the H1, the proof strip under the button carries "
                      "two kinds of proof", flat(hero_section(3)))
        self.assertIn("`prooftop` holds an audience call-out above the H1, the proof strip under the button carries "
                      "two kinds of proof", flat(hero))

    def test_button_rule(self):
        for part in ("what the reader gets", "the concrete next step", "the seller's own name for the offer",
                     "so what", "two to five words", "six or seven", "first person", "what is free",
                     "one label per variant", "the same click", "Submit", "Contact us", "Learn more",
                     "doubt reducers", "the worry that stops the click"):
            self.assertIn(part, flat(hero_section(4)))

    def test_by_mode_gives_both_modes(self):
        for part in ("keyword near the front", "one claim", "two lines on desktop", "never cut to meet a design limit", "one or two sentences",
                     "no stacked benefits", "up to five", "continues the ad or message"):
            self.assertIn(part, flat(hero_section(5)))

    def test_by_awareness_gives_cold_and_warm(self):
        for part in ("cold", "warm", "form hero", "image or video hero", "pain section"):
            self.assertIn(part, flat(hero_section(6)))

    def test_register_translation_covers_five_registers_without_blanks(self):
        rows = table_rows(hero_section(7))  # header: Register | Time and urgency | How the buyer feels | Stacked benefits | Button voice
        self.assertEqual([r[0] for r in rows], ["Conservative B2B (DACH)", "Technical / industrial",
                                                "Consumer / lifestyle", "Mission / nonprofit", "Direct-response"])
        self.assertTrue(all(cell.strip() for r in rows for cell in r))
        self.assertEqual(len(rows[0]), 5)

    def test_register_notes_gives_both_line_forms(self):
        self.assertIn(", because ", hero_section(8))
        self.assertIn("- None: the register changed no rule.", hero_section(8))

    def test_hook_lab_builds_a_page_hero_with_the_build(self):
        self.assertIn("references/hero-build.md", hook_lab_body())
        self.assertNotIn("Not the hero section", hook_lab_body())
        self.assertIn("hero-build.md", headline_formulas())

    def test_group_g_says_the_same_button_rule(self):
        g = flat(group_g(headline_formulas()))
        for part in ("what the reader gets or the concrete next step", "never the seller's own name for the offer",
                     "six or seven only when the outcome needs them"):
            self.assertIn(part, g)
        self.assertNotIn("A button names the transaction, never the feeling.", g)
        self.assertNotIn("seven-word button", g)

    def test_hero_line_row_follows_the_spec(self):
        formulas = headline_formulas()
        row = next(l for l in formulas.splitlines() if l.startswith("| **Hero line**"))
        for part in ("Aim for two lines on desktop", "Three or four lines on a phone is fine", "hero-build.md"):
            self.assertIn(part, row)
        self.assertNotIn("Two lines at a phone width", formulas)

    def test_email_subject_row_states_no_count(self):
        formulas = headline_formulas()
        self.assertNotIn("thirty-five characters", formulas)
        row = next(l for l in formulas.splitlines() if l.startswith("| **Email subject**"))
        self.assertTrue("Front-load" in row or "front-load" in row)


BUILD_REFERENCES = ROOT / "skills" / "conversion-page-build" / "references"
PLAYBOOKS = BUILD_REFERENCES / "section-playbooks.md"
PROOF_LIBRARY = BUILD_REFERENCES / "proof-library.md"
ARCHITECTURE = BUILD_REFERENCES / "page-architecture.md"
PAGE_TYPES = BUILD_REFERENCES / "page-types.md"
# the size of page-architecture.md at 0.4.1, frozen: the cap for every page-types-*.md and checks-*.md
PAGE_ARCHITECTURE_BYTES = 19442
READER_LINE = "The Sources links are for readers; do not open them during a run."
LAYOUT_PARTS = ("**Walks in:**", "**Has to walk out:**", "### Sections", "### Buying-path variants", "### Sources")
SECTION_TO_COMPONENT = ROOT / "skills" / "design-handoff" / "references" / "section-to-component.md"
ORDER_HEADERS = ("Order", "Deck section", "What the section does", "Playbooks that write it")


def md_section(path, heading):
    # heading is a whole heading line ("## Hero", "### 10. CTA"); the text runs from that line to the next
    # heading of the same or a higher level, or to the end of the file; "" when no line equals it
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    level = len(heading) - len(heading.lstrip("#"))
    for start, line in enumerate(lines):
        if line.rstrip() == heading:
            break
    else:
        return ""
    end = len(lines)
    for n in range(start + 1, len(lines)):
        found = re.match(r"(#+) ", lines[n])
        if found and len(found.group(1)) <= level:
            end = n
            break
    return "\n".join(lines[start:end])


def playbook(name):
    return md_section(PLAYBOOKS, "## " + name)


def proof_section(name):
    return md_section(PROOF_LIBRARY, "## " + name)


def architecture(name):
    return md_section(ARCHITECTURE, "## " + name)


def page_types(name):
    return md_section(PAGE_TYPES, "## " + name)


def s2c_section(name):
    return md_section(SECTION_TO_COMPONENT, "### " + name)


def split_cells(line):
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def order_rows(text):
    # the table whose header holds the four ORDER_HEADERS, read by header name:
    # one (deck section, what the section does, playbooks) tuple per body row
    block = []
    for line in text.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            block.append(split_cells(line))
            continue
        if block and all(h in block[0] for h in ORDER_HEADERS):
            at = [block[0].index(h) for h in ORDER_HEADERS]
            body = [r for r in block[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)]
            return [tuple((r[i] if i < len(r) else "") for i in at[1:]) for r in body]
        block = []
    return []


class PageRulesTests(unittest.TestCase):
    def test_hero_row_points_at_the_build_and_names_its_register_changes(self):
        s = flat(playbook("Hero"))
        self.assertIn("hero-build.md", s)
        self.assertIn("Register notes", s)
        self.assertNotIn("stays understated", s)

    def test_problem_section_carries_pas_and_the_old_way(self):
        s = flat(playbook("Problem"))
        self.assertIn("Problem, Agitate, Solve", s)
        self.assertIn("the old way", s)

    def test_the_repeated_action(self):
        s = flat(playbook("Repeating the action"))
        for part in ("never more than one section away from the button", "the same action", "not a second action",
                     "every repeat goes to the same place", "every button leads to the form"):
            self.assertIn(part, s)

    def test_the_closer_is_a_mini_hero(self):
        s = flat(playbook("Closer"))
        for part in ("mini hero", "three to five bullets", "stacked proof", "real reasons", "Register translation"):
            self.assertIn(part, s)

    def test_header_compare_and_team_playbooks(self):
        for part in ("logo", "the one button", "no menu", "standard navigation"):
            self.assertIn(part, flat(playbook("Header")))
        for part in ("competitors", "the status quo", "checkable"):
            self.assertIn(part, flat(playbook("Compare")))
        for part in ("real names", "photos", "founder"):
            self.assertIn(part, flat(playbook("Team")))

    def test_every_section_names_its_visual(self):
        self.assertIn("names its visual", flat(playbook("A visual for every section")))

    def test_proof_placement(self):
        s = flat(proof_section("Where proof goes"))
        for part in ("prooftop", "proof strip", "beside each button", "wall of testimonials", "full name"):
            self.assertIn(part, s)

    def test_long_form_order_table_lists_the_deck_names_and_their_playbooks(self):
        order = architecture("The long-form order")
        rows = order_rows(order)
        self.assertEqual([r[0] for r in rows],
                         ["header", "hero", "pain", "proof", "value", "compare", "how", "team", "guarantee", "faq",
                          "closer"])
        for name, does, plays in rows:
            self.assertTrue(plays.strip(), name)
            for title in re.findall(r"`([^`]+)`", plays):
                self.assertTrue(playbook(title), (name, title))
        self.assertIn("four to eight value blocks", flat(order))
        self.assertIn("Objections", dict((r[0], r[2]) for r in rows)["faq"])

    def test_skeleton_by_awareness(self):
        s = flat(architecture("Skeleton by awareness"))
        for part in ("form hero", "image or video hero", "pain comes before proof", "proof comes before pain"):
            self.assertIn(part, s)

    def test_four_skeletons_in_words(self):
        s = flat(page_types("The four skeletons"))
        for part in ("image or video hero", "form hero", "e-commerce homepage", "e-commerce product page",
                     "page-types-ecommerce.md"):
            self.assertIn(part, s)

    def test_design_handoff_says_the_repeat_is_not_an_exit(self):
        s = flat(s2c_section("10. CTA"))
        self.assertIn("Repeating the page's one action after a section is not a second action", s)
        self.assertIn("the same label and the same target", s)

    def test_register_departures_from_one_action_go_in_register_notes(self):
        rows = {}
        for line in playbook("CTA").splitlines():
            if line.startswith("|"):
                cells = split_cells(line)
                rows[cells[0]] = flat(line)
        for register in ("Conservative B2B (DACH)", "Technical / industrial", "Mission / nonprofit"):
            self.assertIn(register, rows)
            self.assertIn("one action", rows[register], register)
            self.assertIn("Register notes", rows[register], register)
        self.assertIn("Register notes", flat(md_section(ARCHITECTURE, "### CTA")))
        self.assertIn("Register notes", flat(page_types("What doesn't fit any of these five")))


class DeckSectionsTest(unittest.TestCase):
    def test_deck_sections_match_page_architecture(self):
        sys.path.insert(0, str(ROOT / "skills" / "cro" / "scripts"))
        import deck_check
        self.assertEqual(list(deck_check.SECTIONS), [r[0] for r in order_rows(architecture("The long-form order"))])


def section(text, name):
    # the first heading line that is exactly `name` starts the section; it ends before the next heading of the
    # same or a higher level, or at the end of the text; "" when no heading matches
    lines = text.splitlines()
    start = level = None
    for n, line in enumerate(lines):
        found = re.match(r"(#{1,6}) (.*?)\s*$", line)
        if found and found.group(2) == name:
            start, level = n, len(found.group(1))
            break
    if start is None:
        return ""
    end = len(lines)
    for n in range(start + 1, len(lines)):
        found = re.match(r"(#{1,6}) ", lines[n])
        if found and len(found.group(1)) <= level:
            end = n
            break
    return "\n".join(lines[start:end])


def read_or_empty(*parts):
    try:
        return read(*parts)
    except FileNotFoundError:
        return ""


template = read_or_empty("skills", "audience-research", "assets", "conversion-brief-template.md")
audience_skill = read_or_empty("skills", "audience-research", "SKILL.md")
research_modes = read_or_empty("skills", "audience-research", "references", "research-modes.md")
research = read_or_empty("skills", "cro", "references", "research.md")
hero = read_or_empty("skills", "cro", "references", "hero.md")
page = read_or_empty("skills", "cro", "references", "page.md")
vsl = read_or_empty("skills", "cro", "references", "vsl.md")


def step_of(text, n):
    # the flattened text of top-level step n: from the line that starts `n. ` at column 0 to the line before the
    # next line that starts with digits and `. ` at column 0, or to the end; "" when the text is empty or step n is absent
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.startswith("%d. " % n):
            start = i
            break
    if start is None:
        return ""
    end = len(lines)
    for i in range(start + 1, len(lines)):
        if re.match(r"\d+\. ", lines[i]):
            end = i
            break
    return flat("\n".join(lines[start:end]))


def output_format(text):
    # the content of the first fenced block in text: the lines between the opening and the closing fence, with the opening
    # line's indentation removed; the opening line is spaces, three or more backticks and an optional info string, the closing
    # line the same count of backticks with only spaces around it; "" when the text is empty or holds no fence
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"( *)(`{3,})[^`]*$", line)
        if not m:
            continue
        indent, fence = m.group(1), m.group(2)
        out = []
        for later in lines[i + 1:]:
            if later.strip() == fence:
                return "\n".join(out)
            out.append(later[len(indent):] if later.startswith(indent) else later.lstrip(" "))
        return ""
    return ""


class ResearchTests(unittest.TestCase):
    def test_research_step_3_reads_the_saved_facts(self):
        s = flat(step_of(read("skills", "cro", "references", "research.md"), 3))
        self.assertIn("--out <dir>/facts.json", s)
        self.assertIn("After the run, read `<dir>/facts.json`", s)
        self.assertIn("prints one summary line", s)

    def test_research_names_the_buyers_path_to_the_page_in_step_6_and_the_personas_section(self):
        self.assertIn("the buyer's path to the page", flat(step_of(read("skills", "cro", "references", "research.md"), 6)))
        self.assertIn("the path each one takes to the page", flat(section(template, "Personas")))

    def test_brief_template_has_the_new_parts_and_one_proof_section(self):
        for head in ("## Page modes and keywords", "## Traffic and awareness", "## Proof available", "## Visual inventory"):
            self.assertIn(head, template)
        self.assertNotIn("## Proof inventory", template)
        self.assertIn("| Page | Language | Mode | Keyword | Variants | Volume | Difficulty | Tool | Date checked |",
                      section(template, "Page modes and keywords"))
        self.assertIn("| Item | Source | May be shown | Where it goes |", section(template, "Proof available"))
        self.assertIn("all fourteen sections", flat(template))
        self.assertIn("Fourteen sections:", flat(audience_skill))

    def test_traffic_part_records_temperature_and_its_offer(self):
        for part in ("temperature", "cold", "warm", "hot", "the offer that suits it"):
            self.assertIn(part, section(template, "Traffic and awareness"))

    def test_research_modes_has_the_notebooklm_route(self):
        s = section(research_modes, "NotebookLM route")
        for part in ("optional", "skipped", "rewritten, never pasted", "sources"):
            self.assertIn(part, s)

    def test_research_procedure(self):
        for part in ("keyword research", "seo-dataforseo", "never picks a keyword", "per language", "awareness", "temperature",
                     "render_check.py", "voice of customer", "Proof available", "Visual inventory", "before the design tool opens"):
            self.assertIn(part, research)
        self.assertLess(len(research.splitlines()), 100)

    def test_research_opens_with_the_paths_note(self):
        self.assertIn("full paths", research.split("1. ")[0])


# Each layout entry's sections in order: the deck section, or the line's title where the screen has no deck.
RELEASE_LAYOUT_SECTIONS = {
    "b2b-services": {
        "Homepage": "header|hero|proof|pain|value|value|how|team|faq|closer",
        "Service page": "header|hero|proof|pain|value|value|compare|how|team|guarantee|faq|closer",
        "About": "header|hero|proof|value|value|team|faq|closer",
        "Pricing or packages": "header|hero|value|compare|guarantee|faq|closer",
        "Case study": "header|hero|proof|pain|value|value|faq|closer",
        "Contact": "header|hero|proof|how|team|faq|closer",
    },
    "bookings": {
        "Homepage": "header|hero|proof|value|how|team|faq|closer",
        "Offer page": "header|hero|proof|value|value|value|team|faq|closer",
        "Rates": "header|hero|proof|value|value|compare|faq|closer",
        "Reviews": "header|hero|proof|faq|closer",
        "Booking or enrolment page": "The offer and the date|The people|Your details|Payment and terms|What comes after",
        "About": "header|hero|proof|value|team|faq|closer",
        "Contact": "header|hero|proof|value|faq|closer",
    },
    "ecommerce": {
        "Store homepage": "header|hero|proof|value|value|value|team|guarantee|faq|closer",
        "Collection page": "Header|Title and controls|Product grid|Quick add|Category text and questions",
        "Product page": "header|hero|proof|value|compare|how|guarantee|faq|closer",
        "Cart": "Items|Shipping progress|Totals|Checkout button|Reassurance and help|A few extras",
        "Checkout": "Order summary|Contact and delivery|Payment|Trust and help",
        "Thank-you and post-purchase": "Confirmation|Delivery|Help|One further offer|Short question|Confirmation email",
        "About": "header|hero|proof|value|team|faq|closer",
        "Contact": "header|hero|proof|faq|closer",
        "Ad-to-landing-page match": "header|hero|pain|proof|value|compare|how|guarantee|faq|closer",
    },
    "saas": {
        "Homepage": "header|hero|proof|pain|value|value|value|compare|how|team|faq|closer",
        "Product or features": "header|hero|proof|pain|value|value|how|faq|closer",
        "Pricing": "header|hero|value|value|value|how|guarantee|faq|closer",
        "Customer stories": "header|hero|proof|pain|value|value|faq|closer",
        "Sign-up or trial start": "Way back|What they get|Fields|Errors and passwords|One proof|First screen inside",
        "About": "header|hero|proof|value|value|team|faq|closer",
        "Contact": "header|hero|proof|how|team|faq|closer",
    },
}
# The committee variant on each layout's main offer page; a shop has no committee buyer.
RELEASE_COMMITTEE = {
    "b2b-services": ('Service page', 'Proof adds a reference list and certificates, and Scope reads as a sample scope of work. A data sheet or specification downloads without a form; a form is only for something made for this buyer, and asks what is needed to send it.'),
    "bookings": ('Offer page', 'leave out places left; add a text link to one printable sheet with content, price and terms for the people who approve it.'),
    "ecommerce": ('Product page', None),
    "saas": ('Product or features', "the data block grows into the committee's sheet, and the button sends it."),
}


class Release051RepoTests(unittest.TestCase):
    PATH_DEFAULTS = (("`On the spot`", "Buy now", "Sales"),
                     ("`Sign up alone`", "Start a trial or sign up", "Sign-ups"),
                     ("`Book a date`", "Book or enrol", "Bookings"),
                     ("`Through a salesperson`", "Book a call", "Leads"),
                     ("`Tender or committee`", "A low-commitment item the buyer can take to the committee",
                      "Reach and frequency among the target titles, leads reported beside it"))
    MAIN_HEADINGS = {
        "docs/ARCHITECTURE.md": ("The pieces", "Skills and the front door", "Layouts and check sets by business model",
                                 "The playbook", "Scripts", "The guarded render runtime", "Where data and outputs go",
                                 "Repo checks in `scripts/`", "Tests and gates", "Evals"),
        "docs/MIGRATION-0.4-to-0.5.md": ("What is new", "An old 0.4.x brief", "Audits and page plans under 0.5.0",
                                         "Score sheets and compare", "Checklist"),
        "docs/TROUBLESHOOTING.md": ("The runtime", "Key and token files", "The audit", "Forms", "Permission prompts", "Other"),
        "CONTRIBUTORS.md": ("Maintainer", "Sources", "Everyone else"),
    }

    def test_the_brief_template_keeps_its_five_default_rows_whole(self):
        rows = table_rows(section(template, "Business model and buying path"))
        for row in self.PATH_DEFAULTS:
            with self.subTest(path=row[0]):
                self.assertIn(list(row), rows)

    def test_the_kickoff_question_names_all_five_buying_paths(self):
        item = next(l for l in read("skills", "cro", "references", "kickoff.md").splitlines() if l.startswith("3. "))
        for said in ("on the spot", "signing up on their own", "booking a date", "through a salesperson",
                     "tender or buying committee"):
            with self.subTest(said=said):
                self.assertIn(said, item)

    def layout(self, model):
        return BUILD_REFERENCES / ("page-types-%s.md" % model)

    def test_each_layout_entry_holds_its_deck_sections_in_order(self):
        for model, entries in RELEASE_LAYOUT_SECTIONS.items():
            text = self.layout(model).read_text(encoding="utf-8")
            found = [name for name in re.findall(r"(?m)^## (.+)$", text)
                     if section(md_section(self.layout(model), "## " + name), "Sections")]
            self.assertEqual(found, list(entries), model)
            for name, keys in entries.items():
                with self.subTest(model=model, entry=name):
                    lines = section(md_section(self.layout(model), "## " + name), "Sections")
                    got = [key or title for title, key in
                           re.findall(r"(?m)^\d+\. \*\*(.+?)\*\*(?: \(deck `(\w+)`)?", lines)]
                    self.assertEqual("|".join(got), keys)

    def test_each_main_offer_page_keeps_its_committee_variant(self):
        for model, (name, sentence) in RELEASE_COMMITTEE.items():
            with self.subTest(model=model):
                entry = md_section(self.layout(model), "## " + name)
                self.assertTrue(entry, name)
                said = re.findall(r"(?m)^- \*\*`Tender or committee`\*\*: (.+)$", entry)
                self.assertEqual(said, [] if sentence is None else [sentence])

    def headings(self, path):
        """Every heading of a Markdown file as GitHub's anchor, a repeat numbered; code blocks are left out."""
        text = re.sub(r"(?ms)^```.*?^```", "", path.read_text(encoding="utf-8"))
        seen, anchors = {}, set()
        for heading in re.findall(r"(?m)^#{1,6} (.+)$", text):
            slug = github_slug(heading)
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            anchors.add("%s-%d" % (slug, count) if count else slug)
        return anchors

    def test_every_relative_link_in_the_readme_and_docs_resolves(self):
        checked = 0
        for page in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
            text = re.sub(r"(?ms)^```.*?^```", "", page.read_text(encoding="utf-8"))
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                if re.match(r"[a-z][a-z0-9+.-]*:", target):
                    continue
                checked += 1
                with self.subTest(page=page.name, link=target):
                    name, _, anchor = target.partition("#")
                    aim = (page.parent / name).resolve() if name else page
                    self.assertTrue(aim.exists(), "no such file")
                    if anchor and aim.suffix == ".md":
                        self.assertIn(anchor, self.headings(aim), "no such heading")
        self.assertGreater(checked, 10)

    def test_the_project_documents_are_not_empty_shells(self):
        for name, heads in self.MAIN_HEADINGS.items():
            for head in heads:
                with self.subTest(file=name, heading=head):
                    body = section_between(read(name), "## " + head, "## ").split("\n", 1)
                    self.assertTrue(len(body) == 2 and body[1].strip(), "heading missing or empty")

    def test_the_marketplace_source_leads_to_the_plugin(self):
        listed = json.loads(read(".claude-plugin", "marketplace.json"))["plugins"]
        self.assertTrue(listed)
        for plugin in listed:
            self.assertTrue((ROOT / plugin["source"] / ".claude-plugin" / "plugin.json").is_file(), plugin["source"])

    def test_the_ids_in_each_issue_form_are_unique(self):
        for form in OpenSourceFilesTests.FORMS:
            with self.subTest(form=form):
                ids = re.findall(r"(?m)^\s+id:\s*(\S+)", read(".github", "ISSUE_TEMPLATE", form + ".yml"))
                self.assertTrue(ids)
                self.assertEqual(sorted(ids), sorted(set(ids)))


class BuyingPathTests(unittest.TestCase):
    HEAD = "## Business model and buying path"
    HEADER = "| Page | Business model | Buying path | Deal size | Cycle length | Page goal | Success measure | Risk flags |"
    RISK = "HIGH RISK: form-lead goal for a tender or committee buyer"
    PATHS = ("On the spot", "Sign up alone", "Book a date", "Through a salesperson", "Tender or committee", "pending")
    MODELS = ("B2B services and lead-gen", "D2C e-commerce", "SaaS and sign-up", "Bookings and enrolments", "pending")

    def kickoff_item(self, n):
        for line in read("skills", "cro", "references", "kickoff.md").splitlines():
            if line.startswith(f"{n}. "):
                return line
        return ""

    def test_brief_template_has_buying_path_section_after_traffic(self):
        heads = [line for line in template.splitlines() if line.startswith("## ")]
        self.assertIn(self.HEAD, heads)
        self.assertEqual(heads.index(self.HEAD), heads.index("## Traffic and awareness") + 1)

    def test_brief_template_buying_path_table_header(self):
        self.assertIn(self.HEADER, section(template, "Business model and buying path").splitlines())

    def test_brief_template_lists_every_path_and_model(self):
        s = section(template, "Business model and buying path")
        for value in self.PATHS + self.MODELS:
            self.assertIn(f"`{value}`", s)

    def test_brief_template_pending_path_has_no_default_goal(self):
        s = flat(section(template, "Business model and buying path"))
        self.assertIn("A `pending` path gets `NOT ESTABLISHED` for the page goal and the success measure", s)
        self.assertIn("| `pending` | NOT ESTABLISHED | NOT ESTABLISHED |", s)

    def test_brief_template_carries_the_risk_label(self):
        s = section(template, "Business model and buying path")
        self.assertIn(self.RISK, s)
        self.assertIn("When the buying path is `Tender or committee` and the page goal is a form lead", flat(s))
        self.assertIn("the row's Risk flags cell carries `" + self.RISK + "`", flat(s))

    def test_risk_label_stays_while_the_live_page_asks_for_a_lead(self):
        s = section(template, "Business model and buying path")
        for said in ("or the live page still asks for one while the row's page goal is already the committee item",
                     "name today's ask beside the label", "take the label out once the page no longer asks for it"):
            with self.subTest(said=said):
                self.assertIn(said, flat(s))
        rows = [r for r in table_rows(s) if len(r) == 8 and r[2] == "Tender or committee"]
        self.assertTrue([r for r in rows if r[5].startswith("A low-commitment item") and r[7].startswith(self.RISK)
                         and "asks for a call today" in r[7]])
        self.assertTrue([r for r in rows if r[5].startswith("A low-commitment item") and r[7] == "none"])
        self.assertIn("also when only the live page still asks for the form lead", flat(audience_skill))

    def test_kickoff_asks_business_and_buying_path_third(self):
        self.assertTrue(self.kickoff_item(3).startswith("3. **Business and buying path.**"), self.kickoff_item(3))
        self.assertTrue(self.kickoff_item(2).startswith("2. **Page type.**"), self.kickoff_item(2))
        self.assertTrue(self.kickoff_item(4).startswith("4. **Mode.**"), self.kickoff_item(4))
        self.assertTrue(self.kickoff_item(10).startswith("10. **Material on hand.**"), self.kickoff_item(10))

    def test_audience_research_asks_when_section_missing(self):
        s = flat(audience_skill)
        for part in ("An existing brief without `## Business model and buying path`",
                     "ask the kickoff's business-and-buying-path question and add the section",
                     "Never fill a guessed path", "`pending`", "left exactly as it was",
                     "A page whose business model and buying path are not on record"):
            self.assertIn(part, s)
        r = flat(read("skills", "cro", "references", "research.md"))
        self.assertIn("`## Business model and buying path` section is written per page from the kickoff's item 3 answers", r)
        self.assertIn("a page with no answer is asked, never guessed", r)

    def test_kickoff_skips_business_question_for_a_filled_row(self):
        self.assertIn("Skipped for a page whose brief row already holds a business model and a buying path; a `pending` value "
                      "is asked again.", self.kickoff_item(3))

    def test_buying_path_is_not_the_path_to_the_page(self):
        s = flat(section(template, "Business model and buying path"))
        self.assertIn("The buying path is how the purchase is made", s)
        self.assertIn("how the visitor reaches the page belongs in `## Traffic and awareness`", s)
        self.assertIn("The page goal is the goal the buying path sets, not the first ask", s)
        self.assertIn("the first ask, which is recorded with the temperature in `## Traffic and awareness`", s)
        row = next(l for l in section(template, "Business model and buying path").splitlines()
                   if l.startswith("| Plant-manager outreach landing page |"))
        self.assertEqual(split_cells(row)[5], "Book a call")
        self.assertIn("a short, free first step, such as a stockout-risk review of one product line",
                      flat(section(template, "Traffic and awareness")))

    def test_brief_names_fourteen_sections(self):
        self.assertIn("all fourteen sections", flat(template))
        s = flat(audience_skill)
        self.assertIn("Fourteen sections:", s)
        self.assertIn("Traffic and awareness, Business model and buying path,", s)


class BuyingPathReadersTests(unittest.TestCase):
    """The offer, page build and audit skills read the page's row in `## Business model and buying path`."""

    def offer(self):
        return read("skills", "offer-architect", "SKILL.md")

    def test_offer_architect_reads_buying_path_first(self):
        s = flat(section(self.offer(), "Read the brief first, if one exists"))
        self.assertIn("`## Business model and buying path`", s)
        self.assertIn("the page's row", s)
        self.assertIn("temperature", s)
        self.assertIn("Where the path is `pending`, write `NOT ESTABLISHED` for the goal and do not assume leads", s)

    def test_offer_architect_committee_offer_rule(self):
        s = flat(section(self.offer(), "Read the brief first, if one exists"))
        self.assertIn("`Tender or committee`", s)
        self.assertIn("never a cold \"Book a call\"", s)
        for part in ("committee-ready", "low-commitment", "spec sheet", "reference case", "comparison document"):
            self.assertIn(part, s)
        angles = flat(read("skills", "offer-architect", "references", "offer-angles.md"))
        self.assertIn("committee-ready item", angles)
        self.assertIn("not a cold call booking", angles)

    def test_page_build_picks_layout_by_model_path_and_type(self):
        s = flat(read("skills", "conversion-page-build", "SKILL.md"))
        self.assertIn("business model plus buying path plus page type picks the layout", s)
        self.assertIn("`references/page-types-<model>.md`", s)
        for model in ("b2b-services", "ecommerce", "saas", "bookings"):
            self.assertIn("`" + model + "`", s)
        self.assertIn("Buying-path variants", s)
        self.assertIn("When the model is `pending` or the page has no row, use `references/page-types.md`", s)
        self.assertIn("Read each page's own row", s)
        self.assertIn("never defaulted to leads", s)
        self.assertIn("A `Tender or committee` page asks for a committee-ready, low-commitment item, never a cold call booking", s)

    def test_audit_defines_ask_path_mismatch(self):
        s = flat(section(cpa_skill(), "The page's row in the brief"))
        for part in ("ASK-PATH MISMATCH", "\"Fix now\"", "whenever the row's buying path is not `pending`",
                     "whatever the business model", "changes no factor score",
                     "the page's primary ask, the row's buying path and, as what to ask for instead, the page goal the defaults table in `../audience-research/assets/conversion-brief-template.md` sets for that path",
                     "never the row's Page goal cell", "a call or demo ask is filed", "HIGH RISK label",
                     "A cold page that first asks for a smaller step toward the path's goal is not a mismatch"):
            self.assertIn(part, s)
        self.assertNotIn("The row's Page goal is the goal the path sets", s)
        self.assertIn("The page's row in the brief", flat(read("skills", "conversion-page-audit", "SKILL.md").split("## The page's row in the brief")[0]))

    def test_audit_without_model_is_0_4_1(self):
        s = section(cpa_skill(), "The page's row in the brief")
        paragraphs = s.split("\n\n")
        self.assertGreater(len(paragraphs), 1, "the audit skill has no section on the page's row in the brief")
        first = flat(paragraphs[1])
        self.assertIn("has no row for the page, or a row whose business model and buying path are both `pending`", first)
        self.assertIn("is the 0.4.1 audit", first)
        self.assertIn("nothing about buying paths or model checks", first)
        self.assertNotIn("ASK-PATH MISMATCH", first)
        flat_s = flat(s)
        self.assertIn("Model checks run only when the row names a business model other than `pending`", flat_s)
        self.assertIn("`references/checks-<model>.md`", flat_s)
        self.assertIn("no model checks, with no error and no invented checks", flat_s)
        self.assertIn("adjusts no factor score", flat_s)
        self.assertIn("cited in that factor's evidence", flat_s)

    def test_cro_audit_flags_ask_path_mismatch(self):
        s = flat(audit_step(1))
        for part in ("ASK-PATH MISMATCH", "under Fix now", "changes no factor score", "`Tender or committee`",
                     "defaults table in `${CLAUDE_PLUGIN_ROOT}/skills/audience-research/assets/conversion-brief-template.md` sets for that path, never the row's Page goal cell",
                     "buying path is not `pending`", "is not a mismatch"):
            self.assertIn(part, s)
        self.assertIn("audited exactly as in 0.4.1", s)
        self.assertIn("ASK-PATH MISMATCH", flat(audit_framework()))


class HeroCommandTests(unittest.TestCase):
    def test_hero_asks_the_page_questions_first(self):
        for part in ("mode", "page role", "traffic", "awareness", "register", "language", "the one action"):
            self.assertIn(part, step_of(hero, 1))

    def test_hero_builds_three_variants_with_transformation_first(self):
        for part in ("hero-build.md", "three variants", "transformation", "a, b and c"):
            self.assertIn(part, hero)

    def test_hero_writes_a_label_per_variant(self):
        for part in ("cta.hook", "completes its own headline", "the same click", "cta.fud", "commitment point", "so what"):
            self.assertIn(part, flat(hero))

    def test_hero_says_never_invent_proof(self):
        self.assertIn("[NEEDED:", hero)
        self.assertIn("never invent", hero)
        self.assertIn("prooftop", hero)

    def test_hero_visual_is_the_real_product(self):
        self.assertIn("the real product or outcome", hero)
        self.assertIn("never stock", hero)

    def test_hero_writes_register_notes_and_checks_the_deck(self):
        self.assertIn("## Register notes", hero)
        self.assertIn('python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/deck_check.py "<deck>" --part hero', hero)

    def test_hero_routes_the_text_through_a_voice_skill(self):
        self.assertIn("humanizer", hero)
        self.assertIn("banned-vocabulary.md", hero)
        self.assertIn("German copy is flagged for the user's own check", flat(hero))


class PageCommandTests(unittest.TestCase):
    def test_page_asks_mode_traffic_and_awareness_first(self):
        for part in ("mode", "traffic", "awareness"):
            self.assertIn(part, step_of(page, 1))
        step = step_of(page, 1)
        asked = step[step.index("Ask once"):]
        self.assertLess(asked.index("the mode"), asked.index("the traffic"))
        self.assertLess(asked.index("the traffic"), asked.index("the awareness"))
        self.assertIn("separate from the mode", page)

    def test_page_picks_the_skeleton_and_order(self):
        for part in ("Skeleton by awareness", "The long-form order", "pain comes before proof", "proof comes before pain"):
            self.assertIn(part, page)

    def test_page_writes_the_hero_through_hero_md(self):
        self.assertIn("references/hero.md", page)

    def test_page_rules(self):
        for part in ("never more than one section away from the button", "every button leads to the same place",
                     "names its visual", "mini hero", "no menu", "FAQPage schema", "faq.q1", "answer-first sentence",
                     "deck_check.py", "/nca-conversion:cro sweep", "German copy is flagged for the user's own check"):
            self.assertIn(part, flat(page))


class PageDeckOrderTests(unittest.TestCase):
    def test_step_9_puts_the_header_keys_before_the_hero_keys(self):
        step = flat(step_of(read("skills", "cro", "references", "page.md"), 9))
        self.assertNotIn("then the header keys between", step)
        self.assertIn("The header keys go after the cta keys and before the hero keys, and every other section follows in the order step 2 chose", step)


class PendingModeTests(unittest.TestCase):
    def test_page_and_hero_step_1_stop_for_a_mode_pending_page_and_the_kickoff_goes_on(self):
        rule = "When the brief records the page as `mode pending: keyword research`, write nothing and name `/cro research`."
        for name in ("page", "hero"):
            self.assertIn(rule, flat(step_of(read("skills", "cro", "references", name + ".md"), 1)), name)
        self.assertIn("the kickoff goes on with the other pages and any phase that needs no copy",
                      flat(read("skills", "cro", "references", "kickoff.md")))


class SecondLanguageFlagTests(unittest.TestCase):
    def test_french_and_italian_copy_is_flagged_where_german_copy_is(self):
        flag = "Copy in French or Italian is flagged for the user's own check"
        for name in ("hero", "page", "vsl"):
            text = flat(read("skills", "cro", "references", name + ".md"))
            self.assertIn("German copy is flagged for the user's own check", text, name)
            self.assertIn(flag, text, name)
        text = flat(read("skills", "cro", "references", "client-version.md"))
        self.assertIn("German text goes to the user for their own check before it is sent", text)
        self.assertIn("French or Italian text goes the same way", text)


class VslTests(unittest.TestCase):
    def test_vsl_output_headings_in_order(self):
        heads = [l for l in output_format(vsl).splitlines() if l.startswith("## ")]
        self.assertEqual(heads, ["## Hook", "## The deliverable on screen", "## Proof", "## The ask", "## Shot list"])

    def test_vsl_rules(self):
        for part in ("plays on a click", "never autoplay with sound", "captions", "the exact deliverable",
                     "only as strong as its script", "a graphic of the deliverable", "the page's one action"):
            self.assertIn(part, flat(vsl))
        self.assertIsNone(re.search(r"\d+\s?%", vsl))

    def test_vsl_opens_with_the_paths_note(self):
        self.assertIn("full paths", vsl.split("1. ")[0])

    def test_vsl_routes_the_text_through_a_voice_skill(self):
        self.assertIn("humanizer", vsl)
        self.assertIn("banned-vocabulary.md", vsl)
        self.assertIn("German copy is flagged for the user's own check", flat(vsl))


class Slice2RoundFixesTests(unittest.TestCase):
    def test_direct_response_service_page_keeps_its_menu(self):
        rows = [l for l in playbook("Header").splitlines() if l.startswith("| Direct-response |")]
        self.assertEqual(len(rows), 1)
        self.assertIn("homepage or service page", rows[0])
        self.assertIn("standard navigation", rows[0])

    def test_hero_step_4_allows_an_audience_call_out(self):
        step = flat(step_of(hero, 4))
        self.assertIn("audience call-out", step)
        self.assertIn("the strip still carries proof", step)

    def test_hero_build_benefit_count_has_no_unsourced_reason(self):
        text = flat(read("skills", "hook-lab", "references", "hero-build.md"))
        self.assertIn("naming two or three ways it does.", text)
        self.assertNotIn("reads as thin", text)
        self.assertNotIn("stops being read", text)

    def test_hero_build_names_no_plan_stage(self):
        text = read("skills", "hook-lab", "references", "hero-build.md")
        self.assertNotIn("slice", text.casefold())
        self.assertIn("the design step writes it down as a ruling line with its reason", flat(text))

    def test_problem_playbook_has_no_length_claim(self):
        text = flat(read("skills", "conversion-page-build", "references", "section-playbooks.md"))
        self.assertIn("Warm visitors take proof before pain", text)
        self.assertNotIn("runs shorter", text)

    def test_design_handoff_names_its_file_cleanly(self):
        text = flat(read("skills", "design-handoff", "SKILL.md"))
        self.assertIn("A single handoff document: `Design Handoff — <Page>.md`, in the page's folder in your project, "
                      "or wherever the project keeps specs.", text)
        self.assertNotIn("; anywhere else, wherever the project", text)


class FixWave1Tests(unittest.TestCase):
    def test_build_points_the_page_at_the_long_form_order(self):
        text = flat(read("skills", "conversion-page-build", "SKILL.md"))
        self.assertIn("The long-form order", text)
        self.assertIn("page-architecture.md", text)
        self.assertNotRegex(text, r"page-architecture\.md` is that order")

    def test_hero_build_by_mode_holds_the_headline_ladder(self):
        text = flat(md_section(ROOT / "skills" / "hook-lab" / "references" / "hero-build.md", "## By mode"))
        for part in ("50 characters", "51 to 90", "over 90"):
            self.assertIn(part, text)

    def test_test_comments_name_no_process_words(self):
        bad = re.compile("the " + "controller|plugin " + r"gate|README\.md " + r"line \d")
        hits = []
        for path in sorted(ROOT.rglob("test_*.py")):
            if ".git" in path.parts:
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if bad.search(line):
                    hits.append("%s:%d" % (path.relative_to(ROOT), number))
        self.assertEqual(hits, [])

    def test_deck_form_says_to_leave_the_variants_key_out_when_empty(self):
        for name in ("hero.md", "page.md"):
            self.assertIn("leave the key out when there are none", flat(read("skills", "cro", "references", name)), name)

    def test_page_reads_the_brief_the_command_names(self):
        self.assertIn("the brief the command names", step_of(page, 1))

    def test_kickoff_offers_the_five_traffic_values(self):
        self.assertIn("7. **Traffic source.** Cold outreach, ads, search, email or mixed?", read("skills", "cro", "references", "kickoff.md"))

    def test_readme_says_what_the_copy_deck_is(self):
        text = flat(read("README.md"))
        self.assertIn("copy deck", text)
        self.assertIn("deck_check.py", text)


class DesignRulesTests(unittest.TestCase):
    HEADS = ["## The six rules", "## Measured thresholds", "## What design never does", "## Design skills, by mode", "## Rulings"]

    def setUp(self):
        self.text = read_or_empty("skills", "design-handoff", "references", "design-rules.md")

    def section(self, n):
        parts = re.split(r"^## .*$", self.text, flags=re.M)
        return flat(parts[n]) if len(parts) > n else ""

    def test_it_says_only_what_the_launch_gate_and_check_really_read(self):
        text = flat(self.text)
        self.assertNotIn("the launch gate reads the same file", text)
        self.assertIn("`/cro check` measures what it can of them on the built page. Those commands point here", text)
        self.assertIn("`/cro design` guards the blur test on the main button", text)
        self.assertNotIn("`/cro design` and `/cro check` guard the blur test", text)

    def test_headings_in_order(self):
        self.assertEqual([l.strip() for l in self.text.splitlines() if l.startswith("## ")], self.HEADS)

    def test_six_rules(self):
        for part in ("three to four times the body size", "dark grey, not black", "a directional cue",
                     "emotional, social and functional", "no carousels", "tight hero padding on a phone"):
            self.assertIn(part, self.section(1))

    def test_thresholds(self):
        for part in ("4.5:1", "3:1", "24 by 24", "44 by 44", "https://www.w3.org/TR/WCAG22/"):
            self.assertIn(part, self.section(2))

    def test_never_list(self):
        for part in ("award-chasing", "scroll-jacking", "preloaders", "sliders", "autoplaying background video"):
            self.assertIn(part, self.section(3))

    def test_never_list_says_what_check_detects(self):
        s = self.section(3)
        self.assertIn("`/cro check` reports sliders and autoplaying video", s)
        self.assertIn("design-time rule", s)
        self.assertNotIn("guard this list", s)

    def test_ladder_in_order(self):
        s = self.section(4)
        rungs = [s.find(w) for w in ("WCAG 2.2", "conversion rules", "Impeccable", "Hallmark", "Taste", "Emil")]
        self.assertNotIn(-1, rungs)
        self.assertEqual(rungs, sorted(rungs))
        for part in ("Direct page", "Search page", "design authority", "never apply to a conversion page", "built code"):
            self.assertIn(part, s)

    def test_rulings(self):
        s = self.section(5)
        self.assertIn("- <skill> <rule>: <what this page does instead>, because <conversion rule>; mode <search or direct>.", s)
        for part in ("prooftop", "audience call-out", "body face", "sentence case", "matched to a ruling line",
                     "/hallmark:hallmark audit"):
            self.assertIn(part, s)

    def test_rung_one_states_the_safety_rule_as_the_spec_does(self):
        row = next(l for l in self.text.splitlines() if l.startswith("| 1. WCAG"))
        self.assertIn("blocked", row)
        self.assertIn("tags", row)
        self.assertNotIn("nothing in the design blocks analytics", row)

    def test_handoff_points_to_the_rules(self):
        self.assertIn("references/design-rules.md", read("skills", "design-handoff", "SKILL.md"))


class WireframeTests(unittest.TestCase):
    DH = ROOT / "skills" / "design-handoff"

    def setUp(self):
        sys.path.insert(0, str(ROOT / "skills" / "cro" / "scripts"))
        self.addCleanup(sys.path.pop, 0)

    def layout_table(self):
        # the rows of the layout table under "## Layout families by section", by header name:
        # one (section, families) pair per body row, in order
        block = [split_cells(l) for l in md_section(SECTION_TO_COMPONENT, "## Layout families by section").splitlines()
                 if l.lstrip().startswith("|")]
        if not block:
            return []
        head = [c.lower() for c in block[0]]
        section_at = head.index("section")
        families_at = next(i for i, c in enumerate(head) if c.startswith("famil"))
        return [(re.sub(r"[`*]", "", r[section_at]), [f.strip() for f in r[families_at].split(",")]) for r in block[2:]]

    def test_layout_table_sections_are_the_deck_sections(self):
        import deck_check
        self.assertEqual([s for s, _ in self.layout_table()], list(deck_check.SECTIONS))

    def test_layout_table_uses_only_the_known_families_and_every_one_of_them(self):
        import wire_check
        used = {f for _, families in self.layout_table() for f in families}
        self.assertTrue(used <= set(wire_check.LAYOUT_FAMILIES), used - set(wire_check.LAYOUT_FAMILIES))
        self.assertEqual(used, set(wire_check.LAYOUT_FAMILIES))

    def test_the_checker_allows_what_the_table_allows(self):
        import wire_check
        self.assertEqual({s: tuple(f) for s, f in self.layout_table()}, dict(wire_check.LAYOUT_RULES))

    def test_the_hero_may_not_be_a_logo_strip(self):
        self.assertNotIn("logo-strip", dict(self.layout_table())["hero"])

    def test_the_table_names_the_v1_section_each_row_replaces(self):
        rows = [r for r in md_section(SECTION_TO_COMPONENT, "## Layout families by section").splitlines() if r.startswith("| `")]
        text = flat(" ".join(rows))
        for new in ("header", "compare", "team"):
            self.assertIn("new in v2", flat(next(r for r in rows if r.startswith("| `%s`" % new))))
        for part in ("1. Hero", "2. Problem", "7. Proof", "3. Outcome", "4. Solution", "6. Value stack", "5. Mechanism",
                     "9. Guarantee", "11. FAQ", "8. Objections", "10. CTA"):
            self.assertIn(part, text)

    def test_icon_cards_are_right_for_three_to_six_parallel_items_the_visual_field_names(self):
        problem = flat(s2c_section("2. Problem"))
        self.assertIn("The over-add", problem)
        self.assertIn("three to six parallel items, and the visual field names them", problem)
        self.assertIn("three to six parallel items, and the visual field names them",
                      flat(md_section(SECTION_TO_COMPONENT, "## Layout families by section")))

    def test_design_handoff_names_paper_and_figma_only_as_older_files(self):
        text = (self.DH / "SKILL.md").read_text(encoding="utf-8")
        front, body = text.split("\n---", 2)[0], text.split("\n---", 2)[-1]
        description = next(l for l in front.splitlines() if l.startswith("description:"))
        self.assertIn("Paper spec", description)
        self.assertIn("Figma spec", description)
        self.assertIn("Paper", body)
        for path in sorted(self.DH.rglob("*.md")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if "Figma" in line and not line.startswith("description:"):
                    self.assertIn("older", line.lower(), "%s: %s" % (path.name, line[:80]))

    def test_the_readme_skill_list_names_paper_for_design_handoff(self):
        lines = read("README.md").splitlines()
        start = next(i for i, l in enumerate(lines) if l.startswith("- **`design-handoff`**"))
        item = [lines[start]]
        for line in lines[start + 1:]:
            if not line.startswith("  ") or not line.strip():
                break
            item.append(line.strip())
        self.assertIn("Paper", " ".join(item))

    def test_the_refinement_spec_is_named_for_paper_and_nothing_links_the_old_name(self):
        self.assertTrue((self.DH / "references" / "paper-refinement-spec.md").is_file())
        self.assertFalse((self.DH / "references" / ("figma-refinement" + "-spec.md")).exists())
        old = "figma-refinement" + "-spec"
        found = [str(p.relative_to(ROOT)) for p in ROOT.rglob("*")
                 if p.is_file() and ".git" not in p.relative_to(ROOT).parts and p.suffix in (".md", ".py", ".json", ".html", ".txt")
                 and old in p.read_text(encoding="utf-8", errors="replace")]
        self.assertEqual(found, [])
        self.assertIn("paper-refinement-spec.md", read("ATTRIBUTION.md"))

    def test_the_worked_hero_example_does_not_call_the_proof_strip_decoration(self):
        t = flat(read("skills", "design-handoff", "references", "paper-refinement-spec.md"))
        example = t[t.index("## Worked example"):]
        self.assertNotIn("proof strip is decoration", example)
        self.assertIn("4 badge row", example)

    def test_wireframe_reference_names_the_method(self):
        text = flat(read("skills", "cro", "references", "wireframe.md"))
        for part in ("wire_check.py", "--variant", "get_guide", "finish_working_on_nodes", "1440", "390", "a visual per section",
                     "one frame per variant", "design-rules.md", "directional cue", "carousel", "deck_check.py", "--final"):
            self.assertIn(part, text)
        self.assertRegex(text, r"When Impeccable or Taste is on, take direction from them as `design-rules\.md` ranks them")
        self.assertIn("name any that were off in the report", text)

    def test_wireframe_reference_runs_wire_check_again_after_the_notes_block(self):
        raw = read("skills", "cro", "references", "wireframe.md")
        step8 = flat(re.search(r"^8\. (.*(?:\n(?!\d+\. |\n).*)*)", raw, re.M).group(1))
        self.assertIn("wire_check.py", step8)
        self.assertRegex(step8, r"again.{0,80}notes|notes.{0,80}again")

    def test_wireframe_reference_says_a_none_visual_carries_no_figure(self):
        text = flat(read("skills", "cro", "references", "wireframe.md"))
        self.assertIn("A section whose visual line in the deck starts with `none` carries no figure.", text)

    def test_wireframe_reference_places_prooftop_by_mode(self):
        text = flat(read("skills", "cro", "references", "wireframe.md"))
        self.assertIn("The `prooftop` element comes before the H1 on a Direct page and after it on a Search page.", text)

    def test_wireframe_reference_names_every_rule_the_checker_prints_and_fixes_the_second_run(self):
        script = read("skills", "cro", "scripts", "wire_check.py")
        rules = set(re.findall(r'add\("(?:FAIL|WARN)",[^,]+,\s*"([A-Z_]+)"', script))
        self.assertGreaterEqual(len(rules), 11, rules)
        raw = read("skills", "cro", "references", "wireframe.md")
        text = flat(raw)
        self.assertEqual([r for r in sorted(rules) if "`%s`" % r not in text], [])
        step5 = flat(re.search(r"^5\. .*$", raw, re.M).group(0))
        self.assertIn("A `NOTES` WARN at this step only means the notes block is not written yet", step5)
        step8 = flat(re.search(r"^8\. .*$", raw, re.M).group(0))
        self.assertIn("Every FAIL of the second run is fixed before the frames are reported", step8)

    def test_wireframe_reference_reads_the_nav_as_a_list(self):
        text = flat(read("skills", "cro", "references", "wireframe.md"))
        self.assertIn("`<ns>.header.nav` is a list split on semicolons, and each label is its own link", text)


class DesignTests(unittest.TestCase):
    def setUp(self):
        self.text = flat(read_or_empty("skills", "cro", "references", "design.md"))

    def test_steps_4_and_11_name_the_skip_when_hallmark_is_not_on(self):
        raw = read_or_empty("skills", "cro", "references", "design.md")
        skip = "Hallmark audit skipped: Hallmark is not on"
        self.assertIn(skip, flat(step_of(raw, 11)))
        self.assertIn("Without Hallmark, write", flat(step_of(raw, 11)))
        self.assertIn("Hallmark's four questions skipped: Hallmark is not on", flat(step_of(raw, 4)))

    def test_it_points_to_the_rules_and_restates_none(self):
        self.assertIn("design-rules.md", self.text)
        rules = flat(read("skills", "design-handoff", "references", "design-rules.md")).lower().split()
        mine = self.text.lower().split()
        shared = {" ".join(mine[i:i + 8]) for i in range(len(mine) - 7)} & {" ".join(rules[i:i + 8]) for i in range(len(rules) - 7)}
        self.assertEqual(sorted(shared), [])

    def test_it_names_the_checks_and_the_hand_offs(self):
        for part in ("design_check.py", "--blur", "## Design rulings", "sloplint.mjs", "matched to a ruling line",
                     "/hallmark:hallmark audit", "get_tokens", "Hallmark lint skipped", "most visible"):
            self.assertIn(part, self.text)

    def test_hallmarks_four_questions_are_answered_from_the_brief(self):
        paragraph = next((p for p in re.split(r"\n\s*\n", read_or_empty("skills", "cro", "references", "design.md"))
                          if "brief" in p.lower() and all(re.search(r"\b%s\b" % w, p, re.I) for w in ("material", "audience", "use", "tone"))), "")
        self.assertTrue(paragraph)

    def test_it_asks_which_token_is_which_colour(self):
        self.assertRegex(self.text, r"which token is the text, background, action and action-text colour")

    def test_it_does_not_name_emil(self):
        self.assertTrue(self.text)
        self.assertNotIn("Emil", self.text)


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.raw = read_or_empty("skills", "cro", "references", "check.md")
        self.text = flat(self.raw)

    def steps(self):
        return [(int(m.group(1)), flat(m.group(2))) for m in re.finditer(r"^(\d+)\. (.*(?:\n(?!\d+\. |\n).*)*)", self.raw, re.M)]

    def test_it_opens_with_the_paths_note(self):
        self.assertRegex(self.text, r"This is the procedure `/cro check` follows\. It writes the plugin's folder as `\$\{CLAUDE_PLUGIN_ROOT\}`")

    def test_it_names_every_gate_in_order_with_its_invocation(self):
        gates = ("deck_check.py", "client_check.py", "site_check.py", "asset_text_check.py", "redirect_check.py", "launch_render.py",
                 "search_check.py", "speed_check.py", "/nca-conversion:cro form")
        first = [next((n for n, body in self.steps() if gate in body), None) for gate in gates]
        self.assertNotIn(None, first, list(zip(gates, first)))
        self.assertEqual(first, sorted(first))
        for part in ("--final", "--visible-text", "--dist", "--url", "--deck", "--map", "--pages", "--forbid", "--dir", "--cases"):
            self.assertIn(part, self.text)

    def test_the_copy_gate_comes_first_and_runs_the_deck_check_before_the_client_check(self):
        steps = self.steps()
        self.assertTrue(steps)
        self.assertIn("deck_check.py", steps[0][1])
        self.assertLess(steps[0][1].index("deck_check.py"), steps[0][1].index("client_check.py"))
        self.assertIn("deck_check.py", self.text.split("client_check.py")[0])
        self.assertIn("--visible-text", steps[0][1] + " " + steps[1][1])

    def test_step_2_says_the_error_page_and_a_verification_file_are_not_launch_pages(self):
        step = next(body for n, body in self.steps() if n == 2)
        sentence = ("With `--dist`, the error page (`404.html`) and Google's verification file are not launch pages: each is a "
                    "`SKIPPED` row, unless the pages list names it.")
        self.assertIn("and `ROBOTS`. " + sentence + " `NOINDEX` is a WARN", step)

    def test_step_1_lets_the_user_keep_words_a_page_means_to_say(self):
        step = next(body for n, body in self.steps() if n == 1)
        sentence = ("and fix every FAIL, with one exception: a FAIL on words the page means to say, such as the name of an AI product "
                    "on a page that sells an AI service or a score the owner publishes, is put to the user, and on their yes the line "
                    "stays and the gate's row gives the reason. A WARN is read")
        self.assertIn(sentence, step)

    def test_step_5_has_two_kinds_of_fail_confirmed_in_an_ordinary_browser_first(self):
        step = next(body for n, body in self.steps() if n == 5)
        sentence = ("A FAIL is fixed in the page. Two kinds are confirmed in an ordinary browser first: a `PAGE_ERROR`, because this run "
                    "blocks tag hosts and every non-GET request, which can itself make a page script fail, and a `CONTRAST` FAIL, "
                    "because the pass reads a background from the element's own ancestors and misses one drawn by a sibling layer.")
        self.assertIn(sentence, step)

    def test_it_cites_the_pages_the_noindex_rule_rests_on(self):
        for url in ("developers.google.com/search/docs/crawling-indexing/block-indexing",
                    "developers.google.com/search/docs/crawling-indexing/google-special-case-crawlers", "support.google.com/google-ads",
                    "support.google.com/adspolicy"):
            self.assertIn(url, self.text)
        self.assertIn("UNVERIFIED", self.text)

    def test_it_names_emils_skills_as_an_optional_review_of_motion(self):
        paragraphs = re.split(r"\n\s*\n", self.raw)
        self.assertTrue(any("Emil" in p and "optional" in p.lower() and "motion" in p.lower() and "design principle" in p.lower()
                            for p in (flat(q) for q in paragraphs)) or any(
            "Emil" in body and "optional" in body.lower() and "motion" in body.lower() for _, body in self.steps()))

    def test_it_reports_one_row_per_gate_with_pass_fail_or_skipped(self):
        for word in ("PASS", "FAIL", "SKIPPED"):
            self.assertIn(word, self.raw)
        self.assertRegex(self.text, r"one (report )?row (for|per) (each|every) gate")

    def test_the_gates_it_names_exist(self):
        for name in ("site_check.py", "asset_text_check.py", "redirect_check.py", "deck_check.py", "client_check.py", "search_check.py",
                     "speed_check.py", "launch_render.py"):
            self.assertTrue((ROOT / "skills" / "cro" / "scripts" / name).is_file(), name)

    def step(self, n):
        return dict(self.steps())[n]

    def test_step_6_passes_the_url_on_a_built_page_and_sets_the_row_result(self):
        body = self.step(6)
        self.assertIn("--url", body)
        self.assertIn("NOT CHECKED", body)
        self.assertRegex(body, r"MISSING placement.{0,40}FAIL")
        self.assertRegex(body, r"heading counts? never fail")


    def test_step_10_lists_a_noindex_sent_as_a_header_among_what_the_checks_cannot_see(self):
        self.assertIn("a noindex sent as an `X-Robots-Tag` header", self.step(10))


    def test_step_2_says_a_live_link_check_reads_the_status_and_no_body(self):
        self.assertIn("`LINK` check on a live run asks every same-origin link once for its status and reads no body", self.step(2))
        self.assertNotIn("in full", self.step(2))


class FormTests(unittest.TestCase):
    def setUp(self):
        self.raw = read_or_empty("skills", "cro", "references", "form.md")
        self.text = flat(self.raw)

    def steps(self):
        return [(int(m.group(1)), flat(m.group(2))) for m in re.finditer(r"^(\d+)\. (.*(?:\n(?!\d+\. |\n).*)*)", self.raw, re.M)]

    def test_it_opens_with_the_paths_note(self):
        self.assertRegex(self.text, r"This is the procedure `/cro form` follows\. It writes the plugin's folder as `\$\{CLAUDE_PLUGIN_ROOT\}`")

    def test_it_carries_numbered_steps(self):
        self.assertGreaterEqual(len(self.steps()), 4)

    def test_it_runs_the_read_only_test_first_then_the_simulations_and_the_send_last(self):
        text = self.text
        self.assertRegex(text, r"(?i)read-only")
        self.assertIn("form_check.py", text)
        self.assertIn("--simulate", text)
        self.assertRegex(text, r"(?i)simulated success")
        self.assertRegex(text, r"(?i)simulated error")
        self.assertLess(text.index("form_check.py"), text.index("--simulate"))
        self.assertLess(text.index("--simulate"), text.rindex("form_consent.py"))

    def test_it_sends_only_with_the_owners_yes_and_hands_the_command_to_the_user(self):
        self.assertIn("only with the owner's yes, given for this test", self.text)
        step = step_of(self.raw, 7)
        self.assertIn("Always print the exact command with every value it will send, both folders written out in full, and ask the user "
                      "for the owner's yes to it in the chat, whatever the permission mode.", step)
        self.assertIn("On that yes the user runs the command in a terminal of their own; do not run it yourself.", step)
        self.assertIn("Unless the form sends to the machine's own loopback address, the script prints the host the form sends to and sends "
                      "only when that host is typed back at the terminal; a run with no terminal prints `SKIPPED ... SEND` with exit 3 "
                      "and sends nothing.", step)
        self.assertIn("When the user says it has run, read `<folder>/consent/form.json` for the result.", step)
        self.assertNotIn("run it only on that yes", step)
        self.assertNotIn("Claude Code asks as well", step)
        self.assertNotRegex(self.text, r"(?i)before every (real )?send|always asks")

    def test_it_says_what_to_tell_the_user_when_the_fill_is_refused(self):
        self.assertIn("When the form's own validation refuses the fill, the script prints `not sent: the fill does not satisfy "
                      "<field> (<message>)`; tell the user the field and the message and that nothing was sent.", self.text)

    GUARD_LIMIT = ("So no non-GET request leaves in this run at any time, and after the route is installed no request to the "
                   "form's address leaves; a GET that the page's own script sends somewhere else is not covered, and neither is a GET "
                   "to that address while the page loads or on the phone pass.")
    POPUP_LIMIT = ("A route on the browser context aborts every request to the form's action address first, whatever its method, "
                   "and to every submit control's own `formaction` address. The form's target is set to the same page and "
                   "`window.open` returns null before the press, but a page that saved `window.open` earlier, or that clicks a "
                   "`target=\"_blank\"` link itself, can still open a popup during the press. Such a popup is under the guard's "
                   "context rules (every non-GET request aborted, the blocked hosts stopped) and under the form-address route, "
                   "but not under the address block the guard puts on the page it opens itself, so a GET the popup sends to a path "
                   "on the site's own host is not covered.")

    def test_it_says_when_the_form_address_promise_holds_and_what_a_popup_can_still_do(self):
        self.assertIn(self.POPUP_LIMIT, self.text)
        self.assertIn(self.GUARD_LIMIT, self.text)
        self.assertNotIn("No non-GET request and no request to the form's address leaves the browser", self.text)
        self.assertNotIn("A page route aborts", self.text)
        doc = flat(read("skills/cro/scripts/form_check.py").split('"""')[1])
        self.assertIn("A route on the browser context aborts every request to the form's action address first", doc)
        self.assertIn("after the route is installed no request to the form's action address", doc)
        self.assertIn("is under the guard's context rules and the form-address route, but not under the address block the guard "
                      "puts on the page it opens itself", doc)
        self.assertNotIn("so no popup carries a request past the route", doc)

    def test_it_says_the_send_needs_a_request_that_carries_the_typed_address(self):
        self.assertIn("The one send goes only to a request whose body carries the address given in `--email`. When no request to "
                      "the form's host carries it, such as a form with no email field or one that sends the address in another "
                      "shape, it prints `SKIPPED ... SEND` with exit 3 and sends nothing.", self.text)

    def test_it_says_the_send_waits_for_the_hosts_answer_and_what_an_unanswered_one_prints(self):
        self.assertIn("check that the test lead arrived before any rerun. It waits for the form's host to answer before it judges the send. "
                      "When the host has not answered by the end of the wait, it prints `WARN ... SEND` with exit 0: whether the test lead "
                      "arrived is not known, so check before any rerun.", self.text)

    def test_it_says_what_a_page_lost_after_the_press_and_a_failure_after_the_consent_print(self):
        self.assertIn("When the page cannot be read after the press but the consented request has left, it prints `WARN ... SEND` with "
                      "exit 0: the thank-you state is not known, so check that the test lead arrived before any rerun. When the script "
                      "fails after the consent was opened, it prints a line on standard error that a submission may have been sent: "
                      "check before any rerun.", self.text)

    def test_it_says_a_form_without_a_script_is_not_simulated(self):
        self.assertIn("say that this form could not be simulated and give the reason. A form that submits without a script prints "
                      "`SKIPPED ... SIMULATE` too, because the simulated reply would replace the page: say that its success and error "
                      "states could not be simulated, and judge that form by the thank-you step alone.", self.text)

    def test_the_consent_script_docstring_does_not_say_always_asks(self):
        doc = flat(read("skills/cro/scripts/form_consent.py").split('"""')[1])
        self.assertIn("The yes in the chat comes first, as `form.md` step 7 says", doc)
        self.assertIn("Run by the owner in a terminal, with the plugin's venv python, and only after the owner has said yes for this test:", doc)
        self.assertIn("Then, unless the action host is loopback (127.0.0.1, ::1 or localhost), the script asks at the terminal before it opens "
                      "the consent: it prints the action host and goes on only when that host is typed back on standard input.", doc)
        self.assertIn("With no terminal on standard input, or any other answer, the form is SKIPPED and exit 3, with nothing sent. "
                      "No flag, variable or file answers for the terminal.", doc)
        self.assertNotRegex(doc, r"(?i)before every|always asks|nothing asks")

    def test_it_points_at_the_form_audit_and_reads_the_thank_you_step(self):
        self.assertIn("form-and-signup-audit.md", self.text)
        self.assertTrue((ROOT / "skills" / "conversion-page-audit" / "references" / "form-and-signup-audit.md").is_file())
        self.assertIn("what happens next", self.text)
        self.assertIn("thank-you", self.text.lower())
        self.assertIn("reply", self.text.lower())

    def test_it_says_what_the_guard_covers_and_what_it_reports_after_the_fact(self):
        for part in ("formaction", "submits by GET", "redirect that keeps the method", "a GET that the page's own script sends somewhere else is not covered"):
            self.assertIn(part, self.text)
        self.assertNotIn("the press cannot send anything", self.text)

    def test_the_scripts_it_names_exist(self):
        for name in ("form_check.py", "form_consent.py"):
            self.assertTrue((ROOT / "skills" / "cro" / "scripts" / name).is_file(), name)


class DataTests(unittest.TestCase):
    def setUp(self):
        self.raw = read_or_empty("skills", "cro", "references", "data.md")
        self.text = flat(self.raw)

    def test_it_opens_with_the_paths_note(self):
        self.assertRegex(self.text, r"This is the procedure `/cro data` follows\. It writes the plugin's folder as `\$\{CLAUDE_PLUGIN_ROOT\}`")

    def test_it_carries_numbered_steps(self):
        steps = re.findall(r"^\d+\. ", self.raw, re.M)
        self.assertGreaterEqual(len(steps), 4)

    def test_it_names_the_ga4_route_and_its_fallback(self):
        self.assertRegex(self.text, r"(?i)GA4 MCP server")
        self.assertRegex(self.text, r"(?i)last 28 days")
        self.assertRegex(self.text, r"(?i)(ask|asks) the user for a GA4 export")
        for part in ("landing page", "form start", "device", "source and medium"):
            self.assertIn(part, self.text.lower())

    def test_it_runs_clarity_through_the_script_within_its_budget(self):
        self.assertIn("clarity_export.py", self.text)
        self.assertIn("--dimension URL --dimension Device", self.text)
        self.assertIn('--out "<audit data folder>/clarity.json"', self.text)
        self.assertIn("clarity-token", self.text)
        self.assertIn("setup.md", self.text)
        self.assertRegex(self.text, r"(?i)never ask for the token in the chat")
        self.assertRegex(self.text, r"(?i)ten (calls|requests)")
        self.assertNotIn("--endpoint", self.text)

    def test_it_maps_each_clarity_metric_to_an_audit_factor(self):
        text = self.text
        self.assertRegex(text, r"(?i)rage clicks?[^.]*dead clicks?[^.]*factor 9|dead clicks?[^.]*rage clicks?[^.]*factor 9")
        self.assertRegex(text, r"(?i)quick-?backs?[^.]*factor 2")
        self.assertRegex(text, r"(?i)scroll depth[^.]*where the page loses people")
        self.assertRegex(text, r"(?i)form starts[^.]*factor 8")

    def test_it_marks_the_reset_time_unverified_with_a_429_as_the_authority(self):
        self.assertRegex(self.text, r"(?i)reset time is UNVERIFIED")
        self.assertRegex(self.text, r"(?i)429[^.]*(authority|decides)|(authority|decides)[^.]*429")

    def test_it_invents_nothing_and_says_when_a_result_is_cut(self):
        self.assertRegex(self.text, r"(?i)missing, never estimated or invented")
        self.assertIn("truncated", self.text)
        self.assertIn("clarity.json", self.text)

    def test_it_names_no_c_prefixed_file(self):
        self.assertNotIn("[C]", self.raw)

    def test_the_script_it_names_exists(self):
        self.assertTrue((ROOT / "skills" / "cro" / "scripts" / "clarity_export.py").is_file())

    def test_setup_md_has_the_token_section_and_the_two_doctor_rows(self):
        setup = read_or_empty("skills", "cro", "references", "setup.md")
        flat_setup = flat(setup)
        self.assertIn("## The Clarity token", setup)
        self.assertLess(setup.index("## The PageSpeed key"), setup.index("## The Clarity token"))
        self.assertIn("read -rs -p 'Clarity token: '", setup)
        self.assertIn("~/.config/nca-conversion/clarity.token", setup)
        self.assertIn("NCA_CLARITY_TOKEN", setup)
        self.assertIn("--token-file", setup)
        rows = [line.split("|")[1].strip() for line in setup.splitlines() if line.startswith("| `")]
        self.assertEqual(rows, ["`python`", "`venv`", "`playwright`", "`browser`", "`pagespeed-key`", "`clarity-token`", "`lighthouse`", "`companions`", "`hallmark-lint`"])
        self.assertIn("never the token", flat_setup)


class CompareTests(unittest.TestCase):
    def setUp(self):
        self.raw = read_or_empty("skills", "cro", "references", "compare.md")
        self.text = flat(self.raw)

    def test_it_opens_with_the_paths_note(self):
        self.assertRegex(self.text, r"This is the procedure `/cro compare` follows\. It writes the plugin's folder as `\$\{CLAUDE_PLUGIN_ROOT\}`")

    def test_new_baseline_says_the_speed_search_and_facts_lines_still_follow(self):
        self.assertIn("The speed, search and facts lines that follow are changes in the page's parts, not a score comparison, "
                      "and are written up as such.", self.text)

    def test_footer_headings_count_in_the_h2_list_on_every_facts_file(self):
        self.assertIn("A footer heading counts in the H2 list on every facts file, because facts from before 0.3.0 cannot say "
                      "which headings sit in a footer and both sides are read the same way.", self.text)

    def test_facts_lines_are_not_compared_across_the_040_change_of_reading(self):
        self.assertIn("When one side was read before 0.4.0 and the other by 0.4.0 or later, the H1, the H2 list and the button labels are not compared, because 0.4.0 reads nested text differently.", self.text)

    def test_the_version_note_warns_that_021_changed_factor_10(self):
        self.assertIn("a sheet without `plugin_version` reads as the oldest anchors, and the line says which sheet it is. "
                      "When both sheets lack it, a caution says 0.2.1 changed factor 10's anchors, so a change in factor 10 may come from the version.", self.text)

    def test_it_carries_numbered_steps(self):
        steps = re.findall(r"^\d+\. ", self.raw, re.M)
        self.assertGreaterEqual(len(steps), 4)

    def test_it_runs_the_script_and_the_script_exists(self):
        self.assertIn("python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/compare.py <before folder> <after folder>", self.text)
        self.assertTrue((ROOT / "skills" / "cro" / "scripts" / "compare.py").is_file())

    def test_it_writes_compare_md_in_the_after_audits_data_folder(self):
        self.assertRegex(self.text, r"(?i)write `compare\.md` in the after audit's data folder")

    def test_it_names_the_client_file_and_checks_it(self):
        self.assertIn("Before and After \u2014 <Page> \u2014 <YYYY-MM-DD> \u2014 client.md", self.text)
        self.assertIn("client_check.py", self.text)

    def test_the_client_version_lists_fixed_and_open_leaks_and_no_score(self):
        self.assertRegex(self.text, r"(?i)lists the fixed leaks and the open leaks and gives no score")

    def test_a_live_test_changes_one_thing_at_a_time(self):
        self.assertRegex(self.text, r"(?i)a live test changes one thing at a time")
        self.assertIn("The result cannot be put down to either change.", self.text)

    def test_it_never_edits_a_sheet_to_make_a_comparison_run(self):
        self.assertRegex(self.text, r"(?i)never edited to make a comparison run")

    def test_it_names_no_c_prefixed_file(self):
        self.assertNotIn("[C]", self.raw)


def section_between(text, start, end):
    # the text from the first line that starts with `start` up to the first later line that starts with `end`; "" when
    # `start` is absent
    lines = text.splitlines()
    begin = next((n for n, line in enumerate(lines) if line.startswith(start)), None)
    if begin is None:
        return ""
    stop = next((n for n in range(begin + 1, len(lines)) if lines[n].startswith(end)), len(lines))
    return "\n".join(lines[begin:stop])


class FounderPlaybookTests(unittest.TestCase):
    REFS = ("skills", "cro", "references")
    COMMIT = "e811e63be42c9b64a208707220b145451ad4b6c8"

    def raw_of(self, name):
        return read_or_empty(*self.REFS, name)

    def headings(self, raw):
        return re.findall(r"^## (.+?)\s*$", raw, re.M)

    def check_sections(self, name, title, headings):
        raw = self.raw_of(name)
        self.assertTrue(raw, name + " is missing")
        self.assertEqual(raw.splitlines()[0], title)
        self.assertEqual(self.headings(raw), headings)
        first = raw.index("\n## ")
        between = raw[len(title):first].strip()
        self.assertTrue(between and "\n\n" not in between, "one paragraph between the title and the first section")

    def no_code(self, raw):
        return re.sub(r"`[^`\n]*`", "", raw)

    def test_positioning_has_its_sections_in_order(self):
        self.check_sections("positioning.md", "# Positioning", [
            "Competitive alternatives", "What is unique", "The value it enables", "Who cares most",
            "The market category", "How each feeds the page"])

    def test_lead_sources_has_its_sections_in_order(self):
        self.check_sections("lead-sources.md", "# Lead sources", [
            "The four ways leads arrive", "Lead magnets", "How the traffic leg reads them"])

    def test_sales_follow_up_has_its_sections_in_order(self):
        self.check_sections("sales-follow-up.md", "# Sales follow-up", [
            "The discovery-call questions", "Response time", "The promised next step", "The confirmation message"])

    def test_a_lead_hears_back_within_minutes_not_days(self):
        s = flat(section(self.raw_of("sales-follow-up.md"), "Response time"))
        self.assertIn("a lead hears back within minutes, not days", s)

    def test_the_confirmation_says_what_happens_next_and_when(self):
        s = flat(section(self.raw_of("sales-follow-up.md"), "The confirmation message"))
        self.assertIn("what happens next and when", s)

    def test_attribution_carries_the_founder_playbook_row(self):
        text = flat(read("ATTRIBUTION.md"))
        self.assertIn("[getagentseal/founder-playbook](https://github.com/getagentseal/founder-playbook)", text)
        self.assertIn(self.COMMIT, text)
        row = next((r for r in read("ATTRIBUTION.md").splitlines() if "getagentseal/founder-playbook](" in r), "")
        self.assertIn("AgentSeal", row)
        self.assertIn("| MIT |", row)
        for path, folder in (("positioning.md", "skills/obviously-awesome"), ("lead-sources.md", "skills/100m-leads"),
                             ("sales-follow-up.md", "skills/spin-selling")):
            self.assertIn("`skills/cro/references/%s`" % path, row)
            self.assertIn("`%s`" % folder, row)
        self.assertRegex(flat(row), r"(?i)response-time and confirmation sections are the plugin's own rules")

    def test_attribution_carries_the_mit_notice(self):
        block = section_between(read("ATTRIBUTION.md"), "**founder-playbook licence.**", "## 2. Statement of changes")
        self.assertIn("```text", block)
        self.assertIn("MIT License", block)
        self.assertIn("Copyright (c) 2026 AgentSeal", block)
        self.assertIn("Permission is hereby granted, free of charge", block)

    def test_attribution_lists_the_fifteen_source_books(self):
        block = section_between(read("ATTRIBUTION.md"), "**founder-playbook's source books**", "## 2. Statement of changes")
        books = re.findall(r"^- (.+?) — (.+?)\s*$", block, re.M)
        self.assertEqual(len(books), 15)
        self.assertTrue(all(title and author for title, author in books))

    def test_the_source_books_block_claims_only_what_this_task_can_know(self):
        block = flat(section_between(read("ATTRIBUTION.md"), "**founder-playbook's source books**", "## 2. Statement of changes"))
        self.assertNotIn("nowhere else", block)
        self.assertRegex(block, r"the three reference files rewritten from founder-playbook .*name none of them")

    def test_attribution_maps_each_new_file_to_its_folder(self):
        rows = [r for r in read("ATTRIBUTION.md").splitlines() if r.startswith("| `skills/cro/references/")]
        for path, folder in (("positioning.md", "skills/obviously-awesome"), ("lead-sources.md", "skills/100m-leads"),
                             ("sales-follow-up.md", "skills/spin-selling")):
            hit = [r for r in rows if r.startswith("| `skills/cro/references/%s`" % path)]
            self.assertGreaterEqual(len(hit), 1, path)
            self.assertIn("`getagentseal/founder-playbook` at `e811e63`", hit[0])
            self.assertIn("`%s`" % folder, hit[0])
        positioning_row = next(r for r in rows if r.startswith("| `skills/cro/references/positioning.md`"))
        for term in ("competitive alternatives", "market category", "unique attribute", "so what?", "Who cares most"):
            self.assertIn('"%s"' % term, positioning_row)
        self.assertNotIn("Nothing else is kept", positioning_row)
        follow = next(r for r in rows if "sales-follow-up.md" in r)
        self.assertRegex(flat(follow), r"(?i)response-time and confirmation sections draw on no source")

    def test_research_sends_positioning_gaps_to_positioning(self):
        raw = read("skills", "cro", "references", "research.md")
        step = step_of(raw, 7)
        self.assertIn("positioning gap", step)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/skills/cro/references/positioning.md", step)
        self.assertEqual(len(re.findall(r"^\d+\. ", raw, re.M)), 11)

    def test_the_three_references_hold_no_digit(self):
        for name in ("positioning.md", "lead-sources.md", "sales-follow-up.md"):
            raw = self.raw_of(name)
            self.assertTrue(raw, name + " is missing")
            self.assertNotRegex(self.no_code(raw), r"\d", name)

    def test_the_three_references_name_no_source(self):
        for name in ("positioning.md", "lead-sources.md", "sales-follow-up.md"):
            raw = self.raw_of(name)
            self.assertTrue(raw, name + " is missing")
            for word in ("founder-playbook", "obviously-awesome", "100m-leads", "spin-selling"):
                self.assertNotIn(word, raw, name)
            for domain in re.findall(r"\b[\w-]+(?:\.[\w-]+)*\.(?:[a-z]{2,})\b", self.no_code(raw)):
                self.assertTrue(domain.endswith(".example"), "%s: %s" % (name, domain))


class DiagnoseTests(unittest.TestCase):
    STEP_FIRST = re.compile(r"^1\. ", re.M)
    LEGS = (
        (2, "Traffic and search: are the right people arriving?"),
        (3, "The page: do they see it is for them?"),
        (4, "Form and behaviour: do they act?"),
        (5, "Follow-up: what happens after they act?"),
        (6, "The offer: would they buy?"),
        (7, "Demand: do people want it?"),
    )
    REF = "${CLAUDE_PLUGIN_ROOT}/skills/cro/references/"
    NEVER_AUDIT = "Never run claude-seo's `seo-audit`: it audits a whole site and hands its work to subagents."
    NO_SUBAGENTS = ("Start no subagents, and use no browser tool from an MCP server: every leg runs in this conversation, "
                    "one after another, and a page is rendered only by the plugin's own scripts, which block the site's analytics.")
    ORDER = ("The walk keeps the buyer-path order, from the visit to the sale, rather than starting with whether people want the "
             "offer, because a free diagnosis sees the traffic and the page from outside; only the owner's data answers whether "
             "people want it.")

    def setUp(self):
        self.raw = read_or_empty("skills", "cro", "references", "diagnose.md")
        self.text = flat(self.raw)
        first = self.STEP_FIRST.search(self.raw)
        self.before = flat(self.raw[:first.start()]) if first else self.text

    def step(self, n):
        return flat(step_of(self.raw, n))

    def test_it_opens_with_the_paths_note(self):
        self.assertTrue(self.raw, "diagnose.md is missing")
        self.assertEqual(self.raw.splitlines()[0], "# The /cro diagnose procedure")
        self.assertIn("This is the procedure `/cro diagnose` follows. It writes the plugin's folder as `${CLAUDE_PLUGIN_ROOT}` "
                      "and its data folder as `${CLAUDE_PLUGIN_DATA}`. The shell sets neither one, so put the full paths the `cro` "
                      "skill gave you in their place in every command you run and every file you read. Any argument that can hold "
                      "a space, such as a folder name, goes in quotation marks. The output is a buyer-path diagnosis of one site, "
                      "internal first and then a client version.", self.before)

    def test_step_three_says_where_the_audits_internal_report_stays(self):
        self.assertIn("The audit's internal report stays in the audit data folder as the page leg's evidence; the diagnosis "
                      "report cites it and does not copy it.", flat(self.step(3)))

    def test_it_carries_eleven_numbered_steps(self):
        numbers = [int(n) for n in re.findall(r"^(\d+)\. ", self.raw, re.M)]
        self.assertEqual(numbers, list(range(1, 12)))
        self.assertEqual(re.findall(r"^## ", self.raw, re.M), [], "no heading below the title")

    def test_the_legs_follow_the_buyer_path(self):
        for n, label in self.LEGS:
            self.assertTrue(self.step(n).startswith("%d. **%s**" % (n, label)), "step %d" % n)

    def test_the_walk_keeps_the_buyer_path_order_and_says_why(self):
        self.assertIn(self.ORDER, self.before)
        self.assertEqual(self.text.count(self.ORDER), 1)

    def test_each_leg_names_its_command_or_reference(self):
        names = {
            1: ["python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/doctor.py --data-dir ${CLAUDE_PLUGIN_DATA}", "companions",
                "clarity-token", "<project folder>/_audit-data/<page-slug>-<YYYY-MM-DD>/", "Search Console", "**Written by:**"],
            2: [self.REF + "lead-sources.md", "seo-page", "seo-google", "search_check.py"],
            3: ["/cro audit", self.REF + "audit.md", self.REF + "positioning.md", "factor 1", "factor 2", "6 or under"],
            4: ["/cro form", self.REF + "form.md", "/cro data", self.REF + "data.md", "steps 1 to 5"],
            5: [self.REF + "sales-follow-up.md", "form_consent.py", "owner's yes", "steps 6 and 7",
                "a lead hears back within minutes, not days"],
            6: ["${CLAUDE_PLUGIN_ROOT}/skills/offer-architect/references/offer-audit-checklist.md", "no composite score"],
            7: ["/cro research", self.REF + "research.md"],
            11: ["/cro compare", self.REF + "compare.md", "every other leg is read again from its own new evidence"],
        }
        for n, wanted in names.items():
            step = self.step(n)
            self.assertTrue(step, "step %d is missing" % n)
            for name in wanted:
                self.assertIn(name, step, "step %d" % n)

    def test_traffic_leg_names_seo_page_and_seo_google(self):
        step = self.step(2)
        self.assertRegex(step, r"claude-seo's `seo-page` on the page's raw HTML, never with claude-seo's render option")
        self.assertIn("claude-seo's renderer does not block the site's analytics", step)
        self.assertRegex(step, r"`seo-google` for the page's Search Console data when the user has Search Console access")
        self.assertRegex(step, r"Without claude-seo, run `search_check\.py`")
        self.assertRegex(step, r"On a Direct page the search part is skipped")

    def test_diagnose_never_calls_the_site_audit(self):
        self.assertEqual(self.text.count("seo-audit"), 1)
        self.assertEqual(self.text.count(self.NEVER_AUDIT), 1)
        self.assertIn(self.NEVER_AUDIT, self.step(2))

    def test_demand_is_asked_last_and_goes_back_to_research(self):
        step = self.step(7)
        self.assertIn("only when every other leg passes and leads still do not buy", step)
        self.assertRegex(step, r"which goes back to `/cro research`")
        self.assertRegex(step, r"A free diagnosis does not reach it")
        self.assertEqual([m.start() for m in re.finditer(r"\*\*Demand: ", self.raw)], [self.raw.index("**Demand: ")])
        self.assertGreater(self.raw.index("**Demand: "), self.raw.index("**The offer: "))

    def test_it_says_which_legs_were_skipped_and_why(self):
        step = self.step(8)
        self.assertTrue(step.startswith("8. Say which legs were skipped and why"))
        self.assertIn("## Skipped legs", step)
        self.assertIn("- <leg>: skipped, because <reason>.", step)
        self.assertIn("A leg is never left out silently.", step)
        for n, reason in ((2, "Direct page"), (2, "Without claude-seo"), (2, "has Search Console access"), (4, "without a form"),
                          (4, "skip it with its reason"), (5, "Without the owner"), (7, "does not reach it")):
            self.assertIn(reason.lower(), self.step(n).lower(), "step %d: %s" % (n, reason))
        for n in range(2, 8):
            self.assertRegex(self.step(n), r"(?i)skip", "step %d names what it skips" % n)

    def test_a_test_lead_needs_the_owners_yes(self):
        step = self.step(5)
        self.assertIn("form_consent.py", step)
        self.assertIn("owner's yes", step)
        self.assertIn("the command is shown and the yes asked in the chat, as `form.md` step 7 says", step)
        self.assertIn("the user then runs it in a terminal of their own", step)
        self.assertNotRegex(step, r"(?i)asks about before|before every|always asks")
        mark = self.raw.index("\n5. ")
        self.assertNotIn("form_consent.py", self.raw[:mark])
        self.assertNotIn("form_consent.py", flat(step_of(self.raw, 4)))
        self.assertIn("stop before its step 6", self.step(4))

    def test_the_internal_report_has_a_section_per_leg(self):
        step = self.step(9)
        self.assertIn("<project folder>/Buyer-Path Diagnosis — <Site> — <YYYY-MM-DD>.md", step)
        names = ["## Traffic and search", "## The page", "## Form and behaviour", "## Follow-up", "## The offer", "## Demand",
                 "## Skipped legs", "## Leaks in fix order"]
        at = [step.index(name) for name in names]
        self.assertEqual(at, sorted(at))
        self.assertIn("`score.py`'s `line` word for word", step)
        self.assertRegex(step, r"an earlier leg first where two cost about the same")

    def test_the_client_version_follows_client_version_md(self):
        step = self.step(10)
        self.assertIn("<project folder>/Buyer-Path Diagnosis — <Site> — <YYYY-MM-DD> — client.md", step)
        self.assertIn(self.REF + "client-version.md", step)
        self.assertIn("the three costliest leaks across the legs, in the order to fix them", step)
        self.assertIn("no score", step)
        self.assertIn("Public pages only. No logins, and no form was sent.", step)
        self.assertRegex(step, r"says where it was seen")

    def test_it_runs_client_check(self):
        step = self.step(10)
        self.assertIn("python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/client_check.py <client file>", step)
        self.assertIn("fix every FAIL", step)

    def test_it_starts_no_subagents(self):
        self.assertIn(self.NO_SUBAGENTS, self.before)
        self.assertEqual(self.text.count(self.NO_SUBAGENTS), 1)

    def test_every_path_it_names_exists(self):
        paths = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`'\"<>)]+)", self.raw)
        paths = [p.rstrip(".,;:") for p in paths]
        self.assertGreaterEqual(len(paths), 8)
        for path in paths:
            self.assertTrue((ROOT / path).is_file(), path)
        for script in ("doctor.py", "search_check.py", "form_consent.py", "client_check.py", "score.py"):
            self.assertIn(script, self.raw)
            self.assertTrue((ROOT / "skills" / "cro" / "scripts" / script).is_file(), script)

    def test_it_names_no_source(self):
        self.assertTrue(self.raw, "diagnose.md is missing")
        for word in ("founder-playbook", "skills/diagnose", "obviously-awesome", "100m-leads", "spin-selling", "One-Skill",
                     "Misdiagnosis"):
            self.assertNotIn(word, self.raw)
        bare = re.sub(r"`[^`\n]*`", "", self.raw)
        for domain in re.findall(r"\b[\w-]+(?:\.[\w-]+)*\.(?:[a-z]{2,})\b", bare):
            self.assertTrue(domain.endswith(".example"), domain)

    def test_attribution_maps_diagnose_to_its_source(self):
        text = read("ATTRIBUTION.md")
        sentence = ("Its diagnostic questions, read in `skills/diagnose`, inform the legs of `skills/cro/references/diagnose.md`, "
                    "which walks them in the buyer-path order with demand last rather than in the source's order.")
        row = next((r for r in text.splitlines() if "getagentseal/founder-playbook](" in r), "")
        self.assertIn(sentence + " The licence notice and the source books follow this section's notes.", flat(row))
        rows = [r for r in text.splitlines() if r.startswith("| `skills/cro/references/diagnose.md`")]
        self.assertEqual(len(rows), 1)
        self.assertIn("`getagentseal/founder-playbook` at `e811e63`, `skills/diagnose`", rows[0])
        self.assertIn("its five questions only", rows[0])
        self.assertRegex(flat(rows[0]), r"walked in the buyer-path order with demand last rather than in the source's order")
        self.assertRegex(flat(rows[0]), r"no term kept word for word")
        self.assertRegex(flat(rows[0]), r"The legs' commands, references and outputs are the plugin's own\.")


class RouterTests(unittest.TestCase):
    NEW_COMMAND = ("python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/setup.py --permissions --plugin-root ${CLAUDE_PLUGIN_ROOT} "
                   "--data-dir ${CLAUDE_PLUGIN_DATA}")
    SPACE_PARAGRAPH = ("A rule matches a command only when the command names the plugin's folder exactly as the rule writes it. "
                       "If that folder's path holds a space, the commands have to quote it, so the rules do not match and "
                       "Claude Code keeps asking before each script.")
    FORM_PARAGRAPH = ("`/nca-conversion:cro form` reads a form without sending it. Its simulated success and simulated error press the submit "
                      "button, but after the plugin's route is installed it replies in place of the form's own address, so nothing reaches the owner. A real "
                      "test submission runs only through `form_consent.py`, and only with the owner's yes for that test. "
                      "The model shows you the exact command and lists what else the script will fill in, such as test values, list choices and ticked boxes, and asks for your yes in the chat. "
                      "You then run the command yourself in a terminal. Unless the form sends to your own machine's loopback address, "
                      "the script prints the host the form sends to and sends only when you type that host back; without a terminal it sends nothing. "
                      "That check stops a run that has no terminal. It cannot tell a person from a program that imitates one. "
                      "Claude Code's own permission prompt is no part of this flow, because a command you run in your own terminal never passes "
                      "through it. It could show only if the model ran the command itself, which the procedure tells it not to do. "
                      "No `allowed-tools` rule pre-approves the script and `/nca-conversion:cro setup --permissions` prints no rule for it. "
                      "Even so, the prompt does not show in auto mode, with permission prompts off, under an allow rule of your own, or after "
                      "you chose \"don't ask again\". Interactive terminal and VS Code sessions of Claude Code 2.1.283 and later start in auto "
                      "mode by default (see https://code.claude.com/docs/en/permissions and https://code.claude.com/docs/en/permission-modes).")
    GUARDED_NEW = ("Rendered checks run only through the plugin's own scripts, which share one guard: `render_check.py`, "
                   "`launch_render.py`, `form_check.py` and `form_consent.py`.")
    GUARDED_OLD = "Rendered checks run only through `render_check.py`."
    SENTENCES_NEW = ("Only GET, HEAD and OPTIONS leave the browser, apart from the one consented test submission described below. "
                     "The browser presents an ordinary Chrome user agent, and every blocked request is written to a log. "
                     "Outside the form test, no form is sent and nothing is clicked.")
    SENTENCES_OLD = ("Only GET, HEAD and OPTIONS leave the browser, the browser presents an ordinary Chrome user agent, and every "
                     "blocked request is written to a log. No form is sent and nothing is clicked.")
    RESEARCH_NEW = ("where the site has it, never invented: read GA4 and Microsoft Clarity as "
                    "`${CLAUDE_PLUGIN_ROOT}/skills/cro/references/data.md` says, or use exports the user supplies.")

    def allowed(self):
        fm, body = frontmatter_and_body(CRO)
        return re.search(r"^allowed-tools:\s*(.+)$", fm, re.M).group(1)

    def readme_section(self):
        text = README.read_text(encoding="utf-8")
        start = text.index("\n## The front door\n")
        return text[start:text.index("\n## ", start + 1)]

    def test_consent_script_is_never_pre_approved(self):
        allowed = self.allowed()
        self.assertNotIn("form_consent.py", allowed)
        entries = re.findall(r"Bash\([^)]*\)", allowed)
        self.assertEqual(len(entries), 18)
        with tempfile.TemporaryDirectory() as tmp:
            done = subprocess.run([sys.executable, str(ROOT / "skills/cro/scripts/setup.py"), "--permissions",
                                   "--plugin-root", str(ROOT), "--data-dir", tmp], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
        rules = json.loads(done.stdout[:done.stdout.rindex("}") + 1])["permissions"]["allow"]
        self.assertNotIn("form_consent", done.stdout)
        self.assertEqual(len(rules), len(entries))

    def test_no_skill_pre_approves_the_consent_script(self):
        # Every SKILL.md in the repo, by the script's name and by any rule, wildcard or bare Bash, that would also cover it.
        run = "${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/form_consent.py https://example.com --owner Someone --date 2026-01-01 --email a@example.com"
        commands = ["python3 " + run, "python " + run, "${CLAUDE_PLUGIN_DATA}/venv/bin/python " + run]
        found = 0
        for skill in sorted((ROOT / "skills").glob("*/SKILL.md")):
            fm, _body = frontmatter_and_body(skill)
            line = re.search(r"^allowed-tools:\s*(.+)$", fm, re.M)
            if not line:
                continue
            found += 1
            self.assertNotIn("form_consent", line.group(1), skill.parent.name)
            self.assertFalse(re.search(r"(^|\s)Bash(\s|$)", line.group(1)), "a bare Bash rule allows every command: " + skill.parent.name)
            for entry in re.findall(r"Bash\(([^)]*)\)", line.group(1)):
                pattern = entry.replace(":*", " *")
                for command in commands:
                    self.assertFalse(fnmatch.fnmatchcase(command, pattern), "%s: Bash(%s) covers the consent script" % (skill.parent.name, entry))
        self.assertGreaterEqual(found, 2)

    def test_router_has_no_not_built_yet_bullet(self):
        fm, body = frontmatter_and_body(CRO)
        self.assertNotIn('A "not built yet" row: say so and name its slice.', body)
        route = body[body.index("## Route"):body.index("## Rules")]
        self.assertEqual(len([line for line in route.splitlines() if line.startswith("- ")]), 3)

    def test_readme_lists_all_seventeen_commands(self):
        section = self.readme_section()
        self.assertEqual(len(CroRulingsTest.ROWS), 17)
        for cell, goes, status in CroRulingsTest.ROWS:
            self.assertTrue(any(line.startswith("| " + cell + " |") for line in section.splitlines()), cell)

    def test_readme_form_section_says_who_runs_the_consent_script(self):
        text = README.read_text(encoding="utf-8")
        a = text.index("### Rendered checks and your client's analytics")
        b = text.index("### The form test and the consent script")
        c = text.index("### Script permissions last one turn")
        self.assertLess(a, b); self.assertLess(b, c)
        self.assertIn(self.FORM_PARAGRAPH, flat(text[b:c]))
        self.assertEqual(len([line for line in text[b:c].splitlines() if line.strip() and not line.startswith("#")]), 1)

    def test_readme_names_every_guarded_renderer(self):
        text = flat(README.read_text(encoding="utf-8"))
        for new in (self.GUARDED_NEW, self.SENTENCES_NEW):
            self.assertIn(new, text)
        for old in (self.GUARDED_OLD, self.SENTENCES_OLD):
            self.assertNotIn(old, text)

    def test_readme_drops_the_next_release_sentence(self):
        self.assertNotIn("next planned release", README.read_text(encoding="utf-8"))

    def test_research_reads_behaviour_data_through_cro_data(self):
        text = read("skills", "cro", "references", "research.md")
        self.assertIn(self.RESEARCH_NEW, text)
        self.assertNotIn("is not built yet", text)
        self.assertEqual(len(re.findall(r"^\d+\. ", text, re.M)), 11)

    def test_setup_reference_says_a_spaced_path_keeps_the_prompts(self):
        text = read("skills", "cro", "references", "setup.md")
        self.assertEqual(text.count(self.SPACE_PARAGRAPH), 1)
        self.assertLess(text.index("Merge the printed rules"), text.index(self.SPACE_PARAGRAPH))
        self.assertLess(text.index(self.SPACE_PARAGRAPH), text.index("## The PageSpeed key"))
        self.assertIn(self.NEW_COMMAND, text)

    def test_every_rule_matches_how_the_references_run_its_script(self):
        # a rule matches literal text (Task 12 Step 0): the interpreter a reference writes must be the rule's
        rules = {}
        for entry in re.findall(r"Bash\(([^)]*) \*\)", self.allowed()):
            interpreter, script = entry.split(" ", 1)
            rules[script] = interpreter
        files = [*sorted((ROOT / "skills").glob("*/references/*.md"))]
        cro_body = frontmatter_and_body(CRO)[1]
        run = re.compile(r"(\S+) (\$\{CLAUDE_PLUGIN_ROOT\}/skills/[a-z-]+/scripts/([A-Za-z0-9_]+)\.py)")
        seen = set()
        texts = [(path.name, path.read_text(encoding="utf-8")) for path in files] + [("SKILL.md", cro_body)]
        for name, text in texts:
            for interpreter, script, stem in run.findall(text):
                if stem == "form_consent":
                    continue
                interpreter = interpreter.strip("`'\"(")
                self.assertIn(script, rules, f"{name}: {script}")
                self.assertEqual(interpreter, rules[script], f"{name}: {script}")
                seen.add(script)
        self.assertEqual(seen, set(rules))

    def test_no_cro_file_says_not_built_yet(self):
        paths = [p for p in (ROOT / "skills" / "cro").rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        paths.append(README)
        for path in paths:
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for phrase in ("not built yet", "v1 engine until slice 3", "next planned release"):
                self.assertNotIn(phrase, text, f"{path.relative_to(ROOT)}: {phrase}")


REFS = ROOT / "skills/cro/references"


class RoundFixTests(unittest.TestCase):
    def test_check_redirect_status_is_the_final_answer(self):
        text = (REFS / "check.md").read_text(encoding="utf-8")
        step = [l for l in text.splitlines() if l.startswith("4.")][0]
        self.assertIn("final answer", step)
        self.assertIn('{"from": "http://example.com/", "to": "https://example.com/", "status": 200}', step)

    def test_design_step_8_states_a_missing_render_tier(self):
        step = [l for l in (REFS / "design.md").read_text(encoding="utf-8").splitlines() if l.startswith("8.")][0]
        self.assertIn("render tier off", step)
        self.assertIn("without `--render`", step)
        self.assertIn("design notes", step)

    def test_form_tests_write_to_separate_folders(self):
        form = (REFS / "form.md").read_text(encoding="utf-8")
        for folder in ("read-only", "simulated-success", "simulated-error", "consent"):
            self.assertEqual(form.count('--out "<folder>/%s"' % folder), 1, folder)
        self.assertIn("simulated-success/form.json", [l for l in form.splitlines() if l.startswith("5.")][0])
        seen = {}
        for path in sorted(REFS.glob("*.md")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if "form_check.py" in line or "--simulate" in line:
                    outs = re.findall(r'--out "[^"]*"', line)
                    self.assertTrue(outs or "--simulate" not in line, "%s: a form_check run without its own --out" % path.name)
                    for out in outs:
                        self.assertNotIn(out, seen, "%s and %s run form_check on the same %s" % (seen.get(out), path.name, out))
                        seen[out] = path.name


class ScoreRulePinsTest(unittest.TestCase):
    def anchors(self):
        return flat((ROOT / "skills/cro/references/score-anchors.md").read_text(encoding="utf-8"))

    def test_factor_four_ties_the_button_to_the_headline_promise(self):
        t = self.anchors().split("## 4. What do I do next?")[1].split("## 5.")[0]
        self.assertIn("or it promises something other than the headline does", t)
        self.assertIn("its label names the outcome the headline promised", t)

    def test_register_rule_never_costs_a_swiss_b2b_page_for_no_urgency(self):
        self.assertIn("Register rule: a conservative Swiss B2B page never loses points for having no urgency or scarcity", self.anchors())

    def test_three_states_are_missing_not_applicable_and_not_checked(self):
        t = self.anchors()
        self.assertIn("Three states.", t)
        self.assertIn("A thing the page should have and lacks (a form, a button, proof) is a finding and scores low.", t)
        self.assertIn("A thing the page role does not need is handled by the role line under that factor.", t)
        self.assertIn("A thing that could not be observed is `not_checked`: it is left out of the total and lowers coverage", t)

    def test_wireframe_says_which_layout_route_was_used(self):
        t = flat((ROOT / "skills/cro/references/wireframe.md").read_text(encoding="utf-8"))
        self.assertIn("When UI/UX Pro Max is on, run its layout pass", t)
        self.assertIn("When it is off, use the table alone", t)
        self.assertIn("Say in the output which of the two was used.", t)


class AttributionTextTests(unittest.TestCase):
    @NEEDS_GIT
    def test_every_skill_file_and_reference_has_a_derivation_row(self):
        section = read("ATTRIBUTION.md").split("## 3. Derivation map", 1)[1]
        rows = [r for r in section.splitlines() if r.startswith("| `")]
        tracked = subprocess.run(["git", "ls-files", "skills/*/SKILL.md", "skills/*/references/*.md"], cwd=ROOT,
                                 capture_output=True, text=True, check=True).stdout.split()
        self.assertGreaterEqual(len(tracked), 60)
        for path in tracked:
            hit = [r for r in rows if r.startswith("| `%s`" % path)]
            self.assertGreaterEqual(len(hit), 1, path)

    def test_slice_3_rows_claim_only_what_their_file_names(self):
        section = read("ATTRIBUTION.md").split("## 3. Derivation map", 1)[1]
        rows = [r for r in section.splitlines() if r.startswith("| `")]
        names = ("audit", "client-version", "compare", "form", "hero", "modes", "page", "vsl", "kickoff",
                 "research", "data", "setup", "wireframe", "check", "design")
        for name in names:
            first = "| `skills/cro/references/%s.md` |" % name
            hit = [r for r in rows if r.startswith(first)]
            self.assertEqual(len(hit), 1, name)
            row = hit[0]
            for banned in ("Original", "No derivation", "taken from", "text is used", "is copied"):
                self.assertNotIn(banned, row, name)
            self.assertNotIn("original", row.lower(), name)
            source = row.split("|")[2].strip()
            self.assertNotEqual(source, "None", name)
            self.assertNotEqual(source, "", name)


class EvidenceRulesTextTests(unittest.TestCase):
    def test_evidence_rules_use_no_browser_tool_and_click_no_banner(self):
        text = flat(read("skills/conversion-page-audit/references/evidence-rules.md"))
        for gone in ("browser automation tool", "click the accept control", "real browser"):
            self.assertNotIn(gone, text)
        self.assertIn("The plugin's guarded capture cannot accept a banner and nothing in it is clicked, so a tag that a consent "
                      "banner holds back goes to Could not check with that reason, not to not installed.", text)
        self.assertIn("Rendered evidence comes only from the plugin's scripts, with analytics blocked, and no browser tool is run "
                      "on a page that is not the user's own.", text)
        self.assertNotIn("Accept the consent banner before auditing tags", text)
        self.assertIn("### A tag behind a consent banner is not checked, not missing", text)


class ReferenceTextRound3Tests(unittest.TestCase):
    """The reference sentences that say what a script does, as the 0.4.1 fixes left it."""

    def ref(self, name, n=None):
        raw = (ROOT / "skills/cro/references" / name).read_text(encoding="utf-8")
        return flat(step_of(raw, n) if n else raw)

    def test_the_consented_press_is_made_once_and_pressed_means_a_click_landed(self):
        step = self.ref("form.md", 7)
        self.assertIn("The press is made once: a second press by script is made only when the first raised an error and the page saw "
                      "neither a click nor a submit. `pressed` in `form.json` is true when a click was made or cannot be shown to have "
                      "failed. It is false when the form has no submit control, when the first click raised an error and the page had "
                      "closed, or when the press by script failed too. Whether the send went out is told by `network.consented` in "
                      "`form.json` and by the `SEND` lines, never by `pressed` alone.", step)

    def test_a_consented_answer_of_400_or_more_fails_wherever_the_request_went(self):
        step = self.ref("form.md", 7)
        self.assertIn("when the answer to the one consented request was HTTP 400 or more, wherever that request went, with the form's host, "
                      "or the address when the request went elsewhere, and the status in the line,", step)

    def test_the_simulated_success_names_where_the_status_text_came_from(self):
        step = self.ref("form.md", 3)
        self.assertIn("Read `submit.state`, `submit.status_text`, `submit.status_source` and the picture", step)
        self.assertIn("`status_source` is `region`, `form`, `page` or `none`. `page` is the page's own text, read after a navigation or "
                      "when the form is gone or no longer shown. `none` with a null `status_text` means the form's text did not change, "
                      "the form stayed in view and no status region showed text; a message that appears elsewhere on the page while "
                      "the form stays as it was is not read.", step)

    def test_an_unwritable_text_folder_stops_the_run_before_any_row(self):
        step = self.ref("check.md", 1)
        self.assertIn("that one run is the site gate too. A text folder that cannot be written stops the run with exit 2 "
                      "before any row is worked out.", step)

    def test_the_text_export_starts_with_the_title_and_the_meta_description(self):
        step = self.ref("check.md", 1)
        self.assertIn("Each file starts with the title on line 1 and the meta description on line 2, an empty line when the page "
                      "has none, then the page text.", step)

    def test_placeholder_and_forbidden_read_the_title_and_the_meta_description(self):
        step = self.ref("check.md", 2)
        self.assertIn("`PLACEHOLDER` and `FORBIDDEN` read the title, the meta description and the page text, and the row says which "
                      "of the three held the word.", step)

    def test_the_first_sentence_skips_a_date_byline_or_read_time_line(self):
        text = self.ref("modes.md")
        self.assertIn("The check reads the first block under the H1 that holds no time element and either ends with a full stop, `!` or `?`, "
                      "looked for in the block's whole text with its links, or runs to twelve words outside links and buttons, so a date, byline, rating or read-time line is skipped; when no block does, it reads "
                      "the first block with text of its own.", text)

    def test_the_launch_render_checks_each_address_before_a_browser_opens(self):
        step = self.ref("check.md", 5)
        self.assertIn("Each address is checked first: it starts with `http://`, `https://` or `file://`, and a bad one stops the run "
                      "with exit 2 before a browser opens.", step)

    def test_an_unchecked_headline_ratio_is_a_skipped_row_on_the_widest_view_read(self):
        step = self.ref("check.md", 5)
        self.assertIn("The headline ratio is read at the widest view only; when that view does not load, the widest view that did "
                      "gets a `SKIPPED` `HEADLINE_RATIO` row that says the ratio was not checked.", step)

    def test_small_targets_are_one_warn_row_for_each_view(self):
        step = self.ref("check.md", 5)
        self.assertIn("Targets under 44 CSS pixels come as one `WARN` `TARGET` row for each view, with the count and examples; a "
                      "target under 24 pixels with no clear space around it is a `FAIL` row of its own.", step)

    def test_a_label_with_an_arrow_is_still_the_label(self):
        step = self.ref("check.md", 5)
        self.assertIn("A button carries the label when its text matches it once every character that is not a letter or a digit is "
                      "dropped from both ends, so \"Book my pump check \u2192\" is the label for \"Book my pump check\".", step)

    def test_a_page_error_is_a_warn_only_for_a_fetch_the_guard_blocked(self):
        step = self.ref("check.md", 5)
        self.assertIn("A `PAGE_ERROR` is a `WARN` only when all three hold: its text holds `Failed to fetch`, the guard blocked at least "
                      "one request the page made with `fetch` on that view, and no `fetch` request on that view failed on its own. "
                      "The row says how many `fetch` requests the guard blocked and to confirm in an ordinary browser; every other "
                      "`PAGE_ERROR` is a `FAIL`.", step)

    def test_the_hallmark_lint_row_names_the_highest_installed_version(self):
        text = (ROOT / "skills/cro/references/setup.md").read_text(encoding="utf-8")
        self.assertIn("| `hallmark-lint` | where the lint script of the highest installed Hallmark version is, or `not found` | no |", text)

    def test_a_deck_variant_is_one_lowercase_letter(self):
        text = self.ref("hero.md")
        self.assertIn("takes the lettered form, `<ns>.hero.<v>.<slot>`, where `<v>` is one lowercase letter", text)
        self.assertIn("A key with fewer than three parts is an `UNKNOWN_KEY` WARN.", text)

    def test_a_late_answer_and_a_late_page_after_the_send_are_told_apart(self):
        step = self.ref("form.md", 7)
        self.assertIn("A form that submits without a script then has no picture and no thank-you text, because the page cannot be asked "
                      "while its own request is unanswered.", step)
        self.assertIn("When the send was answered but the page that follows it had not loaded when "
                      "the script stopped waiting for it, it prints `WARN ... SEND` naming the HTTP status the send was answered with: the thank-you "
                      "state is not known, so check that the test lead arrived before any rerun.", step)

    def test_a_connection_ended_without_an_answer_is_a_fail_and_never_the_thank_you_step(self):
        step = self.ref("form.md", 7)
        self.assertIn("when the form's host ended the connection on the consented request without an answer (an empty response, a "
                      "reset connection or a closed connection), with the browser's failure text in the line, ", step)
        self.assertIn("After a connection that ended without an answer, a browser can send the request a second time by itself, below "
                      "the guard, so the host may have received the submission twice, once or not at all: the line says so, and the "
                      "report must say it too.", step)
        self.assertIn("The browser's own error page is never reported as the thank-you step: `thank_you.url` "
                      "and `thank_you.text` stay null.", step)

    def test_a_send_that_does_not_end_is_stopped_with_ctrl_c_and_checked(self):
        step = self.ref("form.md", 7)
        self.assertIn("If the command is still running a minute after the host was typed, or a minute after it started when no host is "
                      "asked, the page is holding it. The user stops it with Ctrl+C, the script prints the same line, and the same "
                      "check applies.", step)

    def test_a_dynamic_import_error_is_a_fail_even_with_a_blocked_fetch(self):
        step = self.ref("check.md", 5)
        self.assertIn("The error of a dynamic import that did not load is a `FAIL` too: its text holds the same words, but a blocked "
                      "`fetch` is not what stops a script from loading.", step)

    def test_compare_does_not_compare_the_first_sentence_across_the_0_4_1_change(self):
        text = self.ref("compare.md")
        self.assertIn("A changed keyword is a new test. When one side was read before 0.4.1 and the other by 0.4.1 or later, the "
                      "first-sentence line is not compared, because 0.4.1 reads the first sentence differently.", text)

    def test_a_page_the_form_moves_on_to_is_waited_for_and_a_frame_is_not(self):
        step = self.ref("form.md", 7)
        self.assertIn("The script watches the form until its text has stood still, or until the end of the wait when the form shows no "
                      "change of its own.", step)
        self.assertIn("A page the form moves on to in that time, or at any time before the answer has come, is waited for until the end "
                      "of the wait and then read; a frame that loads inside the page is not waited for.", step)
        self.assertIn("Once a changed text, for example \"Sending...\", has stood still, the script looks once more after the answer: a "
                      "move that begins in that look is waited for up to 3 seconds, and a move that begins after it is not waited for.", step)
        self.assertIn("The form is then read as it stood, so the status text can be the waiting text, which the report must not present "
                      "as the thank-you step.", step)

    def test_a_clean_result_does_not_rule_out_a_second_sending(self):
        step = self.ref("form.md", 7)
        self.assertIn("The script cannot see that second sending. When the retry is answered, the run reads as one clean send, so a "
                      "clean result does not rule out that the host received the submission twice: if the owner finds the test lead "
                      "twice, say that this is the likely cause.", step)

    def test_a_cancelled_consented_request_is_a_warn(self):
        step = self.ref("form.md", 7)
        self.assertIn("When the consented request was cancelled before an answer came, most likely by the page itself, it prints "
                      "`WARN ... SEND` with exit 0: whether the test lead arrived is not known, so check before any rerun.", step)

    def test_any_other_failed_consented_request_is_a_fail(self):
        step = self.ref("form.md", 7)
        self.assertIn("When the browser reports the consented request as failed in any other way, it prints `FAIL ... SEND` with exit 1 "
                      "and the browser's failure text: whether the request reached the form's host is not known, so check before any "
                      "rerun.", step)

    def test_the_report_says_the_time_can_read_late(self):
        step = self.ref("form.md", 8)
        self.assertIn("The time can read up to 0.4 seconds late when the form shows its change before its request starts.", step)


class OpenSourceFilesTests(unittest.TestCase):
    """The open-source file set: it exists and carries what a public project needs."""

    FORMS = ("bug_report", "feature_idea", "niche_not_covered")

    def text(self, name):
        return (ROOT / name).read_text(encoding="utf-8")

    def top_keys(self, name):
        """Top-level keys of a YAML file, by a stdlib line scan: an unindented `key:` outside a block scalar."""
        return {m.group(1) for m in re.finditer(r"^([A-Za-z][\w-]*):", self.text(name), re.M)}

    def test_every_open_source_file_exists(self):
        for name in ("CHANGELOG.md", "CONTRIBUTING.md", "CONTRIBUTORS.md", "CODE_OF_CONDUCT.md", "CITATION.cff", "PRIVACY.md",
                     ".github/ISSUE_TEMPLATE/config.yml", "docs/ARCHITECTURE.md", "docs/COMMANDS.md", "docs/INSTALLATION.md",
                     "docs/TROUBLESHOOTING.md", "docs/MIGRATION-0.4-to-0.5.md",
                     *(".github/ISSUE_TEMPLATE/%s.yml" % f for f in self.FORMS)):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_citation_has_the_required_keys_by_line_scan(self):
        keys = self.top_keys("CITATION.cff")
        for key in ("cff-version", "message", "title", "authors", "license", "repository-code"):
            self.assertIn(key, keys)
        self.assertRegex(self.text("CITATION.cff"), r"(?m)^title:\s*[\"']?nca-conversion[\"']?\s*$")
        self.assertRegex(self.text("CITATION.cff"), r"(?m)^license:\s*MIT\s*$")

    def test_citation_version_matches(self):
        text = self.text("CITATION.cff")
        self.assertRegex(text, r'(?m)^version: "%s"$' % re.escape(VERSION))
        self.assertRegex(text, r'(?m)^date-released: "\d{4}-\d{2}-\d{2}"$')

    @unittest.skipUnless(yaml, "PyYAML not installed")
    def test_citation_parses_as_yaml(self):
        data = yaml.safe_load(self.text("CITATION.cff"))
        self.assertEqual(data["title"], "nca-conversion")
        self.assertEqual(data["license"], "MIT")
        self.assertTrue(data["authors"])
        self.assertEqual(data["version"], VERSION)
        self.assertRegex(str(data["date-released"]), r"^\d{4}-\d{2}-\d{2}$")

    def test_issue_forms_carry_name_description_body_by_line_scan(self):
        for form in self.FORMS:
            keys = self.top_keys(".github/ISSUE_TEMPLATE/%s.yml" % form)
            for key in ("name", "description", "body"):
                self.assertIn(key, keys, form)

    @unittest.skipUnless(yaml, "PyYAML not installed")
    def test_issue_forms_parse_as_yaml(self):
        for form in self.FORMS:
            data = yaml.safe_load(self.text(".github/ISSUE_TEMPLATE/%s.yml" % form))
            for key in ("name", "description", "body"):
                self.assertIn(key, data, form)
            for item in data["body"]:
                self.assertIn(item["type"], ("markdown", "input", "textarea", "dropdown", "checkboxes"), form)
        data = yaml.safe_load(self.text(".github/ISSUE_TEMPLATE/config.yml"))
        self.assertIn("blank_issues_enabled", data)

    def test_the_template_chooser_config_has_the_blank_issue_key(self):
        self.assertIn("blank_issues_enabled", self.top_keys(".github/ISSUE_TEMPLATE/config.yml"))

    def test_niche_form_asks_for_the_niche_the_page_type_and_an_example_site(self):
        text = self.text(".github/ISSUE_TEMPLATE/niche_not_covered.yml").lower()
        for word in ("niche", "page type", "example site"):
            self.assertIn(word, text)

    def test_changelog_has_a_heading_for_every_version(self):
        text = self.text("CHANGELOG.md")
        for version in (VERSION, "0.5.0", "0.4.1", "0.4.0", "0.3.0", "0.2.1", "0.2.0", "0.1.0"):
            self.assertRegex(text, r"(?m)^## \[%s\] - \d{4}-\d{2}-\d{2}$" % re.escape(version))

    def test_the_release_date_is_the_same_in_the_changelog_and_the_citation(self):
        dated = re.search(r"(?m)^## \[%s\] - (\S+)$" % re.escape(VERSION), self.text("CHANGELOG.md"))
        self.assertIsNotNone(dated)
        self.assertIn('date-released: "%s"' % dated.group(1), self.text("CITATION.cff"))

    def test_changelog_labels_saas_and_bookings_beta(self):
        entry = section_between(self.text("CHANGELOG.md"), "## [0.5.0]", "## [0.4.1]")
        self.assertIn("The SaaS and bookings layouts are a beta.", entry)
        self.assertIn("The SaaS and bookings checks are a beta.", entry)

    def test_the_docs_describe_a_released_version(self):
        for name in ("PRIVACY.md", "docs/ARCHITECTURE.md", "docs/INSTALLATION.md", "docs/MIGRATION-0.4-to-0.5.md"):
            text = self.text(name)
            for stale in ("unreleased", "still reads", "0.5.0 branch", "until 0.5.0 is released", "release 0.4.1"):
                with self.subTest(file=name, stale=stale):
                    self.assertNotIn(stale, text)

    def test_the_bug_form_shows_the_current_version(self):
        self.assertIn('placeholder: "%s"' % VERSION, self.text(".github/ISSUE_TEMPLATE/bug_report.yml"))

    def test_installation_says_the_typed_command_asks_nothing(self):
        text = self.text("docs/INSTALLATION.md")
        self.assertIn("installs at user scope without asking", text)
        self.assertIn("`/plugin install nca-conversion`", text)
        self.assertNotIn("Claude Code asks for an install scope", text)

    def test_sources_manifest_has_no_queued_row(self):
        rows = [split_cells(line) for line in self.text("docs/playbook/sources.md").splitlines() if line.startswith("| ")]
        statuses = [row[5] for row in rows if len(row) == 7]
        self.assertGreater(statuses.count("studied"), 50)
        self.assertNotIn("queued", statuses)

    def test_contributing_names_the_privacy_check_issues_and_the_test_command(self):
        text = self.text("CONTRIBUTING.md")
        self.assertIn("scripts/check_privacy.py", text)
        self.assertIn("GitHub Issues", text)
        self.assertIn("python3 -m unittest -v scripts.test_repo", text)

    def test_contributing_explains_overlap_check(self):
        text = self.text("CONTRIBUTING.md")
        self.assertIn("scripts/check_overlap.py", text)
        self.assertIn(".study", text)
        self.assertIn("maintainer's private", text)

    def test_privacy_names_every_outbound_host(self):
        text = self.text("PRIVACY.md")
        hosts, code = set(), ""
        for script in sorted(ROOT.glob("skills/*/scripts/*.py")):
            if script.name.startswith("test_"):
                continue
            source = script.read_text(encoding="utf-8")
            code += source
            # a module constant that is an address is a host the script calls
            hosts.update(re.findall(r'(?m)^[A-Z_]+ = "https?://([^/"]+)', source))
        self.assertGreaterEqual(len(hosts), 2, hosts)
        # hosts no script spells out, each with the line of code that reaches it
        for call, named in (('"pip", "install"', "Python package index"), ('"npx"', "npm registry"),
                            ('"playwright", "install"', "Playwright's download host")):
            with self.subTest(call=call):
                self.assertIn(call, code)
                hosts.add(named)
        for host in sorted(hosts):
            with self.subTest(host=host):
                self.assertIn(host, text)
        self.assertIn("googleapis.com", text)
        self.assertIn("PageSpeed Insights", text)
        self.assertIn("clarity.ms", text)
        self.assertIn("Microsoft Clarity", text)
        self.assertIn("~/.config/nca-conversion/pagespeed.key", text)

    def test_code_of_conduct_has_no_placeholder(self):
        text = self.text("CODE_OF_CONDUCT.md")
        self.assertNotRegex(text, r"\[(CONTACT|NOTE)\b")
        self.assertRegex(text, r"To report a possible violation, email \S+@\S+\.\w+\.")
        self.assertIn("Contributor Covenant", text)


BUYING_PATHS = ("On the spot", "Sign up alone", "Book a date", "Through a salesperson", "Tender or committee", "pending")


def assert_layout_entries(case, path, names):
    """Each `## <name>` entry of a per-model layout file holds LAYOUT_PARTS in order, numbered section lines and a source link."""
    for name in names:
        entry = md_section(path, "## " + name)
        with case.subTest(entry=name):
            case.assertTrue(entry, "no entry")
            positions = [entry.find(part) for part in LAYOUT_PARTS]
            case.assertNotIn(-1, positions, "a part is missing")
            case.assertEqual(positions, sorted(positions), "parts out of order")
            case.assertRegex(section(entry, "Sections"), r"(?m)^1\. \*\*")
            for line in re.findall(r"(?m)^\d+\. .*$", section(entry, "Sections")):
                case.assertRegex(line, r"register (low|medium|high)\b")
            case.assertRegex(section(entry, "Sources"), r"\]\([^)]*docs/playbook/")
            case.assertRegex(section(entry, "Buying-path variants"), r"(?m)^- \*\*`(%s)`\*\*" % "|".join(BUYING_PATHS))


def github_slug(heading):
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading.strip().lower())
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


class B2BLayoutTests(unittest.TestCase):
    """The B2B services layout file, the index that routes to it, and the guards every layout and check file shares."""

    LAYOUT = BUILD_REFERENCES / "page-types-b2b-services.md"

    def test_entries_have_every_part(self):
        assert_layout_entries(self, self.LAYOUT, ("Homepage", "Service page", "About", "Pricing or packages", "Case study", "Contact"))

    def test_homepage_has_no_guarantee_or_value_stack(self):
        lines = re.findall(r"(?m)^\d+\. .*$", section(md_section(self.LAYOUT, "## Homepage"), "Sections"))
        self.assertTrue(lines)
        for line in lines:
            head = line.split("). ")[0].lower()
            self.assertNotIn("guarantee", head)
            self.assertNotIn("value stack", head)

    def test_deck_pages_have_a_role(self):
        s = flat(self.LAYOUT.read_text(encoding="utf-8"))
        self.assertIn("`page.role` is `homepage` for the homepage and `service` for every other page", s)

    def test_homepage_sets_no_count_of_value_blocks(self):
        home = flat(md_section(self.LAYOUT, "## Homepage"))
        self.assertTrue(home)
        self.assertNotRegex(home, r"(?i)\b(four|eight|[48])\b[^.]*\bblocks\b")

    def test_layout_file_is_within_the_size_cap(self):
        self.assertLessEqual(self.LAYOUT.stat().st_size, PAGE_ARCHITECTURE_BYTES)

    def test_index_links_the_layout(self):
        self.assertIn("](page-types-b2b-services.md)", PAGE_TYPES.read_text(encoding="utf-8"))

    def test_cro_page_step_2_takes_the_model_layout(self):
        step = next(l for l in read("skills", "cro", "references", "page.md").splitlines() if l.startswith("2. "))
        self.assertIn("names a business model other than `pending`", step)
        self.assertIn("For every other page", step)
        self.assertIn("conversion-page-build/references/page-types-<model>.md", step)
        self.assertIn("take the sections and their order from the page's entry there", step)
        self.assertIn("proof and pain still ordered by awareness", step)
        self.assertIn("`## Business model and buying path`", step)
        self.assertIn("name the row you followed: its business model, its buying path and the layout file", step)
        self.assertIn("the variant for the row's buying path", step)
        self.assertIn('take the order from "The long-form order" in page-architecture.md', step)

    def test_layout_and_check_files_open_with_the_reader_line(self):
        layouts = sorted((ROOT / "skills").glob("*/references/page-types-*.md"))
        self.assertTrue(layouts)
        for path in layouts + sorted((ROOT / "skills").glob("*/references/checks-*.md")):
            with self.subTest(file=path.name):
                rest = path.read_text(encoding="utf-8").partition("\n")[2]
                paragraphs = [flat(p) for p in re.split(r"\n\s*\n", rest) if p.strip()]
                if paragraphs[0].startswith("**Beta (0.5.0).**"):
                    paragraphs = paragraphs[1:]
                self.assertEqual(paragraphs[0], READER_LINE)
                self.assertLessEqual(path.stat().st_size, PAGE_ARCHITECTURE_BYTES)

    def test_playbook_links_resolve(self):
        for path in sorted((ROOT / "skills").rglob("*.md")):
            for target in re.findall(r"\]\(([^)\s]*docs/playbook/[^)\s]*)\)", path.read_text(encoding="utf-8")):
                with self.subTest(file=path.name, link=target):
                    name, _, anchor = target.partition("#")
                    topic = (path.parent / name).resolve()
                    self.assertTrue(topic.is_file())
                    if anchor:
                        headings = re.findall(r"(?m)^### (.+)$", topic.read_text(encoding="utf-8"))
                        self.assertIn(anchor, [github_slug(h) for h in headings])

    def test_skills_do_not_link_per_source_notes(self):
        for path in sorted((ROOT / "skills").rglob("*.md")):
            for target in re.findall(r"\]\(([^)]*)\)", path.read_text(encoding="utf-8")):
                self.assertNotIn("docs/playbook/sources/", target, path.name)

    def test_skills_do_not_name_sources(self):
        names = ("Thrill" + "X", "Thrill" + " X", r"\bAr" + r"sh\b", "Sanwar" + "wala",
                 "Tio" + "zon", r"\bEr" + r"rol\b",
                 r"(?-i:\bDirect" + r"ive\b)", "Direct" + "ive ?Consult" + "ing", "Hawk" + "SEM",
                 "Marketing" + "Sherpa", "Website " + "Architect", "Kurz" + "weg", "Bur" + "stein", "Ingham" + "-Smith")
        pattern = re.compile("|".join(names), re.I)
        for path in sorted((ROOT / "skills").rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                found = pattern.search(path.read_text(encoding="utf-8", errors="ignore"))
                self.assertIsNone(found, str(path.relative_to(ROOT)))

    def test_skills_do_not_load_the_playbook(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            self.assertNotIn("docs/playbook", path.read_text(encoding="utf-8"), path.parent.name)


class EcommerceLayoutTests(unittest.TestCase):
    """The e-commerce layout file and the two skeletons that route to it; B2BLayoutTests guards what every layout shares."""

    LAYOUT = BUILD_REFERENCES / "page-types-ecommerce.md"

    def entry(self, name):
        return flat(md_section(self.LAYOUT, "## " + name))

    def test_entries_have_every_part(self):
        assert_layout_entries(self, self.LAYOUT, (
            "Store homepage", "Collection page", "Product page", "Cart", "Checkout", "Thank-you and post-purchase",
            "About", "Contact", "Ad-to-landing-page match"))

    def section_line(self, entry, deck):
        """The entry's section line for one deck section."""
        return flat(next(l for l in md_section(self.LAYOUT, "## " + entry).splitlines() if f"(deck `{deck}`" in l))

    def test_the_match_entry_covers_the_paid_ad_landing_page(self):
        s = self.entry("Ad-to-landing-page match")
        self.assertIn("the paid-ad landing page below, a deck with no site menu", s)
        self.assertIn("An ad that must land on the store's own product page uses the Product page entry", s)

    def test_checkout_says_where_the_platform_locks_the_page(self):
        s = self.entry("Checkout")
        self.assertIn("platform locks", s)
        self.assertIn("need Shopify Plus", s)
        self.assertIn("Where the plan allows it, seals", s)

    def test_the_buy_button_shows_delivery_cost_and_extra_charges(self):
        for entry in ("Product page", "Ad-to-landing-page match"):
            with self.subTest(entry=entry):
                hero = self.section_line(entry, "hero")
                self.assertIn("delivery cost", hero)
                self.assertIn("any extra charge", hero)

    def test_long_deck_pages_aim_for_the_block_range(self):
        self.assertIn("The product page and the paid-ad landing page aim for that range",
                      flat(self.LAYOUT.read_text(encoding="utf-8")))

    def test_index_routes_the_model_to_the_layout(self):
        self.assertIn("- `D2C e-commerce`: [page-types-ecommerce.md](page-types-ecommerce.md)",
                      page_types("Pick the layout by business model"))

    def test_the_skeletons_need_the_model_row(self):
        for name in ("**The e-commerce homepage.**", "**The e-commerce product page.**"):
            with self.subTest(skeleton=name):
                bullet = next(b for b in page_types("The four skeletons").split("\n- ") if name in b)
                self.assertIn("With a `D2C e-commerce` row, its sections are in", flat(bullet))
        step = next(l for l in read("skills", "cro", "references", "page.md").splitlines() if l.startswith("2. "))
        self.assertIn("with a `D2C e-commerce` row, the two e-commerce ones take their sections from "
                      "`page-types-ecommerce.md`", step)

    def test_deck_pages_have_a_role(self):
        s = flat(self.LAYOUT.read_text(encoding="utf-8"))
        self.assertIn("`page.role` is `homepage` for the store homepage, `landing` for the paid-ad landing page, "
                      "`service` for the product page, About and Contact", s)

    def test_both_skeletons_link_the_layout(self):
        bullets = page_types("The four skeletons").split("\n- ")
        for name in ("**The e-commerce homepage.**", "**The e-commerce product page.**"):
            bullet = next(b for b in bullets if name in b)
            self.assertIn("](page-types-ecommerce.md)", bullet)

    def test_index_calls_no_shape_not_scored(self):
        self.assertNotIn("not scored", flat(PAGE_TYPES.read_text(encoding="utf-8")).lower())


class ModelCheckTests(unittest.TestCase):
    """The per-model audit check sets, and the procedures that read them only when the page's row names a model."""

    REFS = ROOT / "skills/conversion-page-audit/references"
    MODELS = {"checks-b2b-services.md": "B2B services and lead-gen", "checks-ecommerce.md": "D2C e-commerce",
              "checks-saas.md": "SaaS and sign-up", "checks-bookings.md": "Bookings and enrolments"}
    HEADER = "| Check | Page type | Priority (Impact/Cost) | Report section | Source |"
    REPORT_SECTIONS = ("Fix now", "Test, don't guess", "Not a problem", "Could not check")

    def text(self, name):
        return (self.REFS / name).read_text(encoding="utf-8")

    def rows(self, name):
        lines = self.text(name).splitlines()
        rows = []
        for line in lines[lines.index(self.HEADER) + 2:]:
            if not line.startswith("|"):
                break
            rows.append(split_cells(line))
        self.assertTrue(rows, name)
        return rows

    def test_check_sets_have_the_row_shape(self):
        self.assertEqual({p.name for p in self.REFS.glob("checks-*.md")}, set(self.MODELS))
        for name, model in self.MODELS.items():
            with self.subTest(file=name):
                lines = self.text(name).splitlines()
                self.assertEqual(lines[0], "# Checks: " + model)
                self.assertEqual(lines.count(self.HEADER), 1)
                table = [l for l in lines if l.startswith("|")]
                self.assertEqual(len(table) - 2, len(self.rows(name)), "a row stands outside the table")
                for row in self.rows(name):
                    self.assertEqual(len(row), 5, row)
                    check, _, priority, _, source = row
                    self.assertTrue(check.endswith("."), check)
                    self.assertRegex(priority, r"^[123]/[123]\*?$", check)
                    self.assertRegex(source, r"^\[[^\]]+\]\(\.\./\.\./\.\./docs/playbook/[a-z-]+\.md#[^)]+\)$", check)

    def test_check_sets_use_the_four_report_sections(self):
        for name in self.MODELS:
            for row in self.rows(name):
                with self.subTest(file=name, check=row[0]):
                    self.assertIn(row[3], self.REPORT_SECTIONS)

    def test_ecommerce_checks_cover_every_checklist_page(self):
        types = {row[1] for row in self.rows("checks-ecommerce.md")}
        self.assertEqual(types, {"General", "Store homepage", "Collection", "Product", "Cart", "Checkout", "Thank-you",
                                 "Ad-to-landing alignment", "Paid-ad landing page", "About", "Contact"})
        top = flat(self.text("checks-ecommerce.md").split(self.HEADER)[0])
        self.assertIn("Read the General rows and the rows for the page's type", top)

    def test_b2b_checks_cover_every_layout_page(self):
        types = {row[1] for row in self.rows("checks-b2b-services.md")}
        self.assertEqual(types, {"General", "Homepage", "Service page", "About", "Pricing or packages", "Case study",
                                 "Contact"})

    def test_general_rows_spare_the_pages_without_exits(self):
        top = flat(self.text("checks-ecommerce.md").split(self.HEADER)[0])
        self.assertIn("The checkout and the paid-ad landing page have no exits: skip the General rows on", top)

    def test_a_fault_found_twice_is_reported_once(self):
        said = "is reported once: it keeps its section"
        for name in self.MODELS:
            with self.subTest(file=name):
                self.assertIn(said, flat(self.text(name).split(self.HEADER)[0]))
        self.assertIn(said, audit_step(8))

    def test_audit_loads_check_sets_only_with_a_model(self):
        listed = flat(section(cpa_skill(), "What each reference file is for"))
        for name, model in self.MODELS.items():
            with self.subTest(file=name):
                self.assertTrue((self.REFS / name).is_file())
                self.assertIn("`references/%s`" % name, listed)
                self.assertIn("names `%s`" % model, listed)
        self.assertIn("only when the page's row names `%s`" % self.MODELS["checks-b2b-services.md"], listed)
        self.assertIn("only when it names `%s`" % self.MODELS["checks-ecommerce.md"], listed)
        self.assertIn("the third (beta) only when it names `%s`" % self.MODELS["checks-saas.md"], listed)
        self.assertIn("the fourth (beta) only when it names `%s`" % self.MODELS["checks-bookings.md"], listed)
        self.assertIn("Model checks run only when the row names a business model other than `pending`", flat(cpa_skill()))
        self.assertIn("A row that names a business model other than `pending` also loads that model's check set", audit_step(1))
        self.assertIn("With no check set loaded, no output says anything about model checks", audit_step(8))

    def test_model_checks_are_findings_not_scores(self):
        bullet = next(l for l in cpa_skill().splitlines() if l.startswith("- **Model checks.**"))
        for where, s in (("SKILL.md", bullet), ("audit.md", audit_step(8))):
            with self.subTest(file=where):
                for part in ("is a finding", "Impact/Cost priority", "adjusts no factor score",
                             "cited in that factor's evidence"):
                    self.assertIn(part, s)
        for name in self.MODELS:
            with self.subTest(file=name):
                top = flat(self.text(name).split(self.HEADER)[0])
                self.assertIn("becomes one finding", top)
                self.assertIn("changes no factor score", top)

    def test_both_audit_files_say_the_same_roles(self):
        said = ("`landing` for a shop's product page, for a checkout, and for a sign-up, trial or booking page that is only its form, "
                "and `service` for every other page outside the three roles that keeps its menu, such as a B2B About, "
                "Pricing or packages, Case study or Contact page")
        for where, text in (("SKILL.md", cpa_skill()), ("audit.md", read("skills", "cro", "references", "audit.md"))):
            with self.subTest(file=where):
                self.assertIn(said, flat(text))

    def test_hero_and_page_read_the_model_layout(self):
        hero_step = step_of(read("skills", "cro", "references", "hero.md"), 2)
        for part in ("`## Business model and buying path`", "names a business model other than `pending`",
                     "conversion-page-build/references/page-types-<model>.md",
                     "When the model is `pending`, the page has no row", "conversion-page-build/references/page-types.md`"):
            self.assertIn(part, hero_step)
        self.assertIn("That wins over the type above", hero_step)
        page_text = read("skills", "cro", "references", "page.md")
        page_step = step_of(page_text, 2)
        for part in ("names a business model other than `pending`", "page-types-<model>.md", "For every other page",
                     "as page-types.md says"):
            self.assertIn(part, page_step)
        self.assertIn("a homepage's links to its segments or categories go to their own pages", step_of(page_text, 5))

    def test_audit_without_model_matches_0_4_1(self):
        golden = ROOT / "evals/0.5.0/golden"
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "facts.json"
            subprocess.run([sys.executable, "-I", "skills/conversion-page-audit/scripts/page_facts.py",
                            "evals/manual/fixtures/planted.html", "--out", str(out)],
                           cwd=ROOT, check=True, capture_output=True)
            self.assertEqual(out.read_bytes(), (golden / "planted.page_facts.json").read_bytes())
        for name in ("audit-after", "audit-before", "audit-old-a", "audit-old-b", "audit-search"):
            with self.subTest(sheet=name):
                run = subprocess.run([sys.executable, "-I", "skills/cro/scripts/score.py",
                                      "skills/cro/scripts/fixtures/%s/score.json" % name, "--json"],
                                     cwd=ROOT, check=True, capture_output=True)
                self.assertEqual(run.stdout, (golden / ("score-%s.json" % name)).read_bytes())

    def test_score_anchors_keep_every_0_4_1_line(self):
        now = set(read("skills", "cro", "references", "score-anchors.md").splitlines())
        for line in read("evals/0.5.0/golden/score-anchors-0.4.1.md").splitlines():
            if line.strip():
                self.assertIn(line, now)


class BetaModelTests(unittest.TestCase):
    """The two beta business models: each has a layout file and a check set that say they are beta."""

    SAAS_ENTRIES = ("Homepage", "Product or features", "Pricing", "Customer stories", "Sign-up or trial start",
                    "About", "Contact")
    BOOKING_ENTRIES = ("Homepage", "Offer page", "Rates", "Reviews", "Booking or enrolment page", "About", "Contact")
    CHECK_REFS = ROOT / "skills/conversion-page-audit/references"
    LAYOUTS = (BUILD_REFERENCES / "page-types-saas.md", BUILD_REFERENCES / "page-types-bookings.md")
    SAAS, BOOKINGS = LAYOUTS
    CHECKS = (CHECK_REFS / "checks-saas.md", CHECK_REFS / "checks-bookings.md")

    def paragraphs(self, path):
        rest = path.read_text(encoding="utf-8").partition("\n")[2]
        return [flat(p) for p in re.split(r"\n\s*\n", rest) if p.strip()]

    def rows(self, path):
        lines = path.read_text(encoding="utf-8").splitlines()
        rows = []
        for line in lines[lines.index(ModelCheckTests.HEADER) + 2:]:
            if not line.startswith("|"):
                break
            rows.append(split_cells(line))
        return rows

    def checks_of(self, path, page_type):
        return flat(" ".join(r[0] for r in self.rows(path) if r[1] == page_type)).lower()

    def entry(self, path, name):
        return flat(md_section(path, "## " + name))

    def part(self, path, name, heading):
        return section(md_section(path, "## " + name), heading)

    def test_beta_files_open_with_the_beta_line(self):
        for path in self.LAYOUTS + self.CHECKS:
            with self.subTest(file=path.name):
                first, second = self.paragraphs(path)[:2]
                self.assertTrue(first.startswith("**Beta (0.5.0).**"), first)
                self.assertEqual(second, READER_LINE)

    def test_beta_files_say_what_is_thin(self):
        said = {"page-types-saas.md": (r"page plan and in your reply that this layout is a beta", "Customer stories"),
                "page-types-bookings.md": (r"page plan and in the reply that this layout is a beta", "hotels"),
                "checks-saas.md": (r"Say in the report .*are a beta", "Customer stories"),
                "checks-bookings.md": (r"Say in the report .*are a beta", "hotels")}
        for path in self.LAYOUTS + self.CHECKS:
            with self.subTest(file=path.name):
                first = self.paragraphs(path)[0]
                told, thin = said[path.name]
                self.assertRegex(first, told)
                self.assertRegex(first, r"thinnest|thin material|little was studied")
                self.assertIn(thin, first)

    def test_saas_entries_have_every_part(self):
        assert_layout_entries(self, self.SAAS, self.SAAS_ENTRIES)
        self.assertEqual(tuple(h for h in re.findall(r"(?m)^## (.+)$", self.SAAS.read_text(encoding="utf-8"))
                               if h in self.SAAS_ENTRIES), self.SAAS_ENTRIES)

    def test_bookings_entries_have_every_part(self):
        assert_layout_entries(self, self.BOOKINGS, self.BOOKING_ENTRIES)
        self.assertEqual(tuple(h for h in re.findall(r"(?m)^## (.+)$", self.BOOKINGS.read_text(encoding="utf-8"))
                               if h in self.BOOKING_ENTRIES), self.BOOKING_ENTRIES)

    def test_index_links_both_beta_layouts(self):
        index = page_types("Pick the layout by business model").splitlines()
        for model, path in (("SaaS and sign-up", self.SAAS), ("Bookings and enrolments", self.BOOKINGS)):
            with self.subTest(model=model):
                self.assertIn("- `%s`: [%s](%s) (beta)" % (model, path.name, path.name), index)

    def test_beta_checks_cover_every_layout_page(self):
        for checks, entries in zip(self.CHECKS, (self.SAAS_ENTRIES, self.BOOKING_ENTRIES)):
            with self.subTest(file=checks.name):
                self.assertEqual({r[1] for r in self.rows(checks)}, {"General", *entries})

    def test_no_skill_says_a_model_file_is_missing(self):
        for path in sorted((ROOT / "skills").rglob("*.md")):
            text = flat(path.read_text(encoding="utf-8"))
            for phrase in ("no file here", "does not exist yet", "until that file exists", "have no file yet"):
                with self.subTest(file=str(path.relative_to(ROOT)), phrase=phrase):
                    self.assertNotIn(phrase, text)

    def test_saas_every_button_states_the_terms_and_self_serve_meets_no_sales_call(self):
        top = self.SAAS.read_text(encoding="utf-8").split("## Homepage")[0]
        rule = top.partition("**Terms under the button.**")[2].split("\n- ")[0]
        for word in ("free", "price", "card", "leave"):
            self.assertIn(word, rule)
        self.assertRegex(top, r"\| `Sign up alone` \|[^\n]*\| A sales call before the trial \|")

    def test_saas_sign_up_page_is_a_form_and_plan_buttons_stay_one_action(self):
        sections = self.part(self.SAAS, "Sign-up or trial start", "Sections")
        self.assertIn("No menu", sections)
        self.assertNotIn("(deck ", sections)
        pricing = self.entry(self.SAAS, "Pricing")
        for said in ("same words", "that plan chosen", "how it is billed"):
            self.assertIn(said, pricing)

    def test_saas_no_check_asks_for_false_urgency(self):
        found = [r[0] for r in self.rows(self.CHECKS[0]) if re.search(r"crossed|countdown|timer", r[0], re.I)]
        self.assertTrue(any("countdown" in c.lower() for c in found), found)
        for check in found:
            self.assertRegex(check, r"\b(is|are) (real|true)\b", check)

    NEVER_FOR_A_COMMITTEE = {"page-types-b2b-services.md": "A cold call booking",
                             "page-types-ecommerce.md": "A cold call booking",
                             "page-types-saas.md": "A cold demo booking",
                             "page-types-bookings.md": "Places-left pressure on the buyer"}

    def test_every_layout_has_the_path_table(self):
        layouts = sorted(BUILD_REFERENCES.glob("page-types-*.md"))
        self.assertEqual({p.name for p in layouts}, set(self.NEVER_FOR_A_COMMITTEE))
        for path in layouts:
            table = section(path.read_text(encoding="utf-8"), "What the page asks for, by buying path")
            rows = {r[0].strip("`"): r for r in table_rows(table)}
            for value in BUYING_PATHS:
                with self.subTest(file=path.name, value=value):
                    self.assertIn(value, rows)
            with self.subTest(file=path.name, cell="Never"):
                self.assertEqual(rows.get("Tender or committee", [""])[-1], self.NEVER_FOR_A_COMMITTEE[path.name])

    def test_beta_layouts_have_the_page_roles(self):
        for path in self.LAYOUTS:
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                self.assertIn("`page.role` is `homepage` for the homepage and `service` for every other page", flat(text))

    def test_saas_sign_up_screen_offers_log_in_and_the_privacy_notice(self):
        sections = self.part(self.SAAS, "Sign-up or trial start", "Sections").lower()
        for said in ("log in", "privacy"):
            self.assertIn(said, sections)

    def test_saas_rules_a_later_edit_could_lose(self):
        rows = self.rows(self.CHECKS[0])
        self.assertTrue([r for r in rows if "qualifying question" in r[0] and r[3] == "Not a problem"])
        rating = [r[0] for r in rows if "rating" in r[0]]
        self.assertTrue(any("Where no card is needed" in c for c in rating), rating)
        self.assertIn("both sold", self.part(self.SAAS, "Pricing", "Sections"))

    def test_bookings_layout_serves_dates_stays_and_open_times(self):
        text = flat(self.BOOKINGS.read_text(encoding="utf-8"))
        for said in ("**fixed dates**", "**open times**", "**stays**", "a stay asks for arrival and departure",
                     "Where payment is taken now", "Where a person delivers the offer"):
            with self.subTest(said=said):
                self.assertIn(said, self.BOOKINGS.read_text(encoding="utf-8") if said.startswith("**") else text)

    def test_bookings_checks_ask_no_person_where_none_delivers(self):
        offer = [r for r in self.rows(self.CHECKS[1]) if r[1] == "Offer page"]
        self.assertTrue([r for r in offer if r[0].startswith("Where a person delivers the offer")])
        self.assertTrue([r for r in offer if r[0] == "Where the price is public, it stands beside the booking button."])

    def test_sign_up_form_rule_does_not_cite_marketingsherpa(self):
        text = read("docs", "playbook", "homepage.md")
        rule = text.partition("### Put the sign-up form in the hero with one-click login")[2].partition("\n### ")[0]
        self.assertTrue(rule)
        self.assertNotIn("MarketingSherpa", rule)

    def test_the_skills_say_the_two_layouts_are_a_beta(self):
        for parts in (("skills", "cro", "references", "page.md"), ("skills", "conversion-page-build", "SKILL.md"),
                      ("skills", "conversion-page-audit", "SKILL.md")):
            with self.subTest(file="/".join(parts)):
                said = [t for t in re.split(r"(?<=\.)\s", flat(read(*parts))) if "are a beta" in t]
                self.assertTrue([t for t in said if "saas" in t.lower() and "booking" in t.lower()], said)

    def test_bookings_first_screen_and_booking_order(self):
        home = self.entry(self.BOOKINGS, "Homepage").lower()
        for word in ("what", "where", "for whom", "next date", "without scrolling"):
            self.assertIn(word, home)
        first_screen = next(l for l in self.part(self.BOOKINGS, "Homepage", "Sections").splitlines()
                            if "**First screen**" in l)
        self.assertIn("button to the dates", first_screen)
        sections = self.part(self.BOOKINGS, "Booking or enrolment page", "Sections")
        names = [n.lower() for n in re.findall(r"(?m)^\d+\. \*\*([^*]+)\*\*", sections)]
        at = [next((i for i, n in enumerate(names) if w in n), -1) for w in ("date", "people", "details", "pay")]
        self.assertNotIn(-1, at, names)
        self.assertEqual(at, sorted(at))

    def test_bookings_terms_and_full_dates_stand_at_the_button(self):
        hero = next(l for l in self.part(self.BOOKINGS, "Offer page", "Sections").splitlines() if "(deck `hero`" in l)
        self.assertIn("cancel", hero.lower())
        booking = self.entry(self.BOOKINGS, "Booking or enrolment page").lower()
        for said in ("cancel", "beside", "no account", "waiting list", "next date"):
            self.assertIn(said, booking)
        self.assertRegex(self.entry(self.BOOKINGS, "Rates").lower(), r"compulsory [^.]*(inside|in) the (shown )?price")

    def test_bookings_checks_hold_the_rules_that_matter(self):
        for page_type, said in (("Homepage", "next date"), ("Offer page", "cancel"), ("Rates", "compulsory"),
                                ("Booking or enrolment page", "cancel"), ("Booking or enrolment page", "account"),
                                ("Booking or enrolment page", "can still be booked")):
            with self.subTest(page=page_type, said=said):
                self.assertIn(said, self.checks_of(self.CHECKS[1], page_type))


class BranchReviewTests(unittest.TestCase):
    """What the review of the whole 0.5.0 branch found: the buying path on any page, pages without a deck, small gaps."""

    CHECK_REFS = ModelCheckTests.REFS

    def step(self, name, n):
        return step_of(read("skills", "cro", "references", name), n)

    def bookings_line(self, entry, start):
        sections = section(md_section(BetaModelTests.BOOKINGS, "## " + entry), "Sections")
        return next(l for l in sections.splitlines() if start in l)

    def check_cells(self, name):
        return [r[0] for r in table_rows(read("skills", "conversion-page-audit", "references", name))]

    def test_step_1_takes_the_action_from_the_buying_path(self):
        for name in ("hero.md", "page.md"):
            with self.subTest(file=name):
                step = self.step(name, 1)
                self.assertIn("Business model and buying path, where the brief has it", step)
                self.assertIn("the one action the page asks for, unless the page's row names a buying path other than "
                              "`pending`: the path sets it then, as the model's layout says, or, with the model "
                              "`pending`, as the defaults table in `${CLAUDE_PLUGIN_ROOT}/skills/audience-research/"
                              "assets/conversion-brief-template.md` says", step)

    def test_hero_step_2_reads_the_variant_line_and_the_ask_table(self):
        step = self.step("hero.md", 2)
        for said in ("its section line for the deck's `hero`, and its Buying-path variants line for the row's path, say "
                     "what the hero holds and whether it holds a form",
                     "unless one of these two lines puts a form in the hero, the page gets no form hero",
                     "says what the button asks for, also on a page without an entry of its own, such as a landing page",
                     "Where the entry gives the button another job, as on a contact page or a shop's homepage, the entry "
                     "wins",
                     'a shop\'s paid-ad landing page takes the "Ad-to-landing-page match" entry',
                     "the file has no entry for the page type,", "page-types.md` says what the hero holds"):
            with self.subTest(said=said):
                self.assertIn(said, step)

    def test_page_step_2_keeps_the_ask_on_pages_without_an_entry(self):
        step = self.step("page.md", 2)
        other = step.partition("For every other page")[2]
        self.assertIn("The row's buying path still sets what the button asks for there.", other)

    def test_screen_entries_name_no_deck_section(self):
        screens = {"page-types-ecommerce.md": ("Collection page", "Cart", "Checkout", "Thank-you and post-purchase"),
                   "page-types-saas.md": ("Sign-up or trial start",),
                   "page-types-bookings.md": ("Booking or enrolment page",)}
        for path in sorted(BUILD_REFERENCES.glob("page-types-*.md")):
            for name in re.findall(r"(?m)^## (.+)$", path.read_text(encoding="utf-8")):
                lines = re.findall(r"(?m)^\d+\. .*$", section(md_section(path, "## " + name), "Sections"))
                if not lines:
                    continue
                with self.subTest(file=path.name, entry=name):
                    with_deck = sum("(deck `" in l for l in lines)
                    self.assertEqual(with_deck, 0 if name in screens.get(path.name, ()) else len(lines))

    def test_page_writes_a_page_plan_where_there_is_no_deck(self):
        step = self.step("page.md", 2)
        for said in ("When none of that entry's lines names a deck section",
                     "write a page plan from those lines instead",
                     "`<project folder>/<Page> \u2014 Page Plan \u2014 <YYYY-MM-DD>.md`", "skip steps 3 to 12"):
            with self.subTest(said=said):
                self.assertIn(said, step)
        self.assertLess(step.find("take the sections and their order"), step.find("When none of that entry's lines"))
        self.assertIn("page plan and no copy deck", flat(section(read("docs", "COMMANDS.md"), "`page <brief>`")))

    def test_page_step_2_names_the_shop_landing_entry(self):
        self.assertIn('a shop\'s paid-ad landing page takes the "Ad-to-landing-page match" entry',
                      self.step("page.md", 2))

    def test_not_a_problem_rows_stay(self):
        pinned = {"checks-b2b-services.md": ("A technical or conservative page", "A second hero button",
                                             "A quieter push to act", "For a sale through a salesperson",
                                             "A qualifying question"),
                  "checks-ecommerce.md": ("Express payment buttons", "A second hero button", "Many routes into",
                                          "A product page with no cross-sells", "A product page with no separate")}
        for name, starts in pinned.items():
            rows = [r for r in table_rows(read("skills", "conversion-page-audit", "references", name))
                    if len(r) == 5 and r[3] == "Not a problem"]
            for start in starts:
                with self.subTest(file=name, row=start):
                    self.assertTrue([r for r in rows if r[0].startswith(start)])

    def test_tender_page_may_offer_its_file_without_a_form(self):
        self.assertIn("Unless the button leads to a calendar, a checkout or a download, warm or search visitors find a "
                      "short form in the first screen.", self.check_cells("checks-b2b-services.md"))

    def test_the_defaults_table_has_its_place(self):
        template_path = "skills/audience-research/assets/conversion-brief-template.md"
        for path, link in (("skills/conversion-page-audit/SKILL.md",
                            "../audience-research/assets/conversion-brief-template.md"),
                           ("skills/conversion-page-audit/references/audit-framework.md",
                            "../../audience-research/assets/conversion-brief-template.md"),
                           ("skills/cro/references/audit.md", "${CLAUDE_PLUGIN_ROOT}/" + template_path)):
            with self.subTest(file=path):
                self.assertIn("the defaults table in `%s`" % link, flat(read(path)))
                if not link.startswith("$"):
                    self.assertEqual(((ROOT / path).parent / link).resolve(), (ROOT / template_path).resolve())

    def test_kickoff_asks_a_pending_value_again(self):
        self.assertIn("Skipped for a page whose brief row already holds a business model and a buying path; a `pending` "
                      "value is asked again.", flat(read("skills", "cro", "references", "kickoff.md")))

    def test_compare_explains_the_model_layout_change(self):
        lines = read("skills", "cro", "references", "compare.md").splitlines()
        at = next(i for i, l in enumerate(lines) if "`Anchors changed in 0.3.0`" in l)
        self.assertIn("Not printed by the script: a homepage whose brief row names a business model, or a D2C product "
                      "page audited as `landing`, with a before from 0.4.x or from before the page had that row;",
                      lines[at + 1])
        self.assertIn("so read the two side by side, never as a change.", lines[at + 1])

    def test_bookings_layout_small_points(self):
        text = BetaModelTests.BOOKINGS.read_text(encoding="utf-8")
        self.assertNotIn("booking window may be named", text)
        dates = self.bookings_line("Offer page", "**Dates**")
        self.assertIn("Open times and stays give the opening days or seasons and the price, per night for a stay, and "
                      "how long it lasts where that is fixed.", dates)
        self.assertNotIn("opens the calendar", dates)
        self.assertIn("Each price shown without a click, or a price from where it changes by date",
                      self.bookings_line("Rates", "**The price list**"))
        self.assertIn("Each group ends in a text link to its dates, term or voucher.",
                      self.bookings_line("Reviews", "**Reviews by offer**"))

    def test_saas_layout_small_points(self):
        text = flat(BetaModelTests.SAAS.read_text(encoding="utf-8"))
        self.assertIn("**Product on view.** A real screen (for a developer tool, real code counts as one) or a short "
                      "silent clip, never stock or an invented screen.", text)
        self.assertIn("the form asks only what is needed to prepare this buyer's item; data sheets are links.", text)

    def test_beta_check_rows_small_points(self):
        rows = {"checks-bookings.md": (
                    "Photos of the place and the people are the business's own, not stock pictures.",
                    "Where the price is public, it stands beside the booking button.",
                    "Where the booking has a price, the total with any deposit shows before the visitor commits."),
                "checks-saas.md": (
                    "Where no card is needed, the note saying so has the true rating or user count beside it, if the "
                    "business has one.",
                    "Where there are several plans, one is marked as recommended and looks different.",
                    "Where a shorter and a yearly plan are both sold, both are in view or one switch away.",
                    "The page says who reads the form and when the sender hears back.")}
        for name, checks in rows.items():
            for check in checks:
                with self.subTest(file=name, check=check):
                    self.assertIn(check, self.check_cells(name))
        self.assertIn("[no stock team](../../../docs/playbook/about.md#replace-stock-photos-with-your-real-staff)",
                      read("skills", "conversion-page-audit", "references", "checks-saas.md"))

    def test_build_skill_layout_paragraph_is_wrapped(self):
        text = read("skills", "conversion-page-build", "SKILL.md")
        paragraph = "**The brief's row" + text.partition("**The brief's row")[2].partition("\n\n")[0]
        for line in paragraph.splitlines():
            self.assertLessEqual(len(line), 110, line)


class Release051SkillTextTests(unittest.TestCase):
    """0.5.1: what the procedures, skills, layouts and check sets now say."""

    def said(self, *parts):
        return flat(read("skills", *parts))

    def step(self, name, n):
        return step_of(read("skills", "cro", "references", name), n)

    def layout(self, model, entry):
        return flat(md_section(BUILD_REFERENCES / ("page-types-%s.md" % model), "## " + entry))

    def check_rows(self, model):
        return table_rows(read("skills", "conversion-page-audit", "references", "checks-%s.md" % model))

    def test_wireframe_takes_the_hero_type_from_the_deck(self):
        layout = self.step("wireframe.md", 3)
        self.assertIn("unless the section's job says otherwise. Say in the output which of the two was used. On either "
                      "route the hero follows its visual line in the deck, which opens with the hero type: `Form hero:` "
                      "gets `form-split`, and `Image hero:` or `Video hero:` gets `split-media`. Awareness decides only "
                      "when that line names no type: cold visitors get `split-media`, warm visitors `form-split`.", layout)
        self.assertNotIn("awareness decides the hero, so", layout)
        notes = self.step("wireframe.md", 8)
        self.assertIn("the hero type the deck names", notes)
        self.assertNotIn("the awareness that picked the hero", notes)

    def test_wireframe_draws_a_shot_nobody_has_yet(self):
        first = self.step("wireframe.md", 1)
        self.assertIn("A named gap in the deck becomes a hole in every frame. One FAIL does not stop you: `PLACEHOLDER` "
                      "on a `visual` line, a photo or capture nobody has yet. The figure's box shows the missing shot in "
                      "the deck's words, and the report lists it as open.", first)

    def test_hero_stops_on_a_page_without_a_deck(self):
        self.assertIn("the entry wins. When none of the entry's lines names a deck section, as on a cart, a checkout, a "
                      "collection page, a sign-up screen or a booking page, the page has no hero and no copy deck: write "
                      "nothing, say so, and name `/cro page`, which writes its page plan.", self.step("hero.md", 2))

    def test_page_and_hero_read_the_offer_file(self):
        self.assertIn("When `Offer — <Name>.md` sits beside the brief, as `offer-architect` saves it, read it too: the "
                      "value, guarantee and button texts take its stack, its terms and its first ask. Confirm with the user "
                      "anything it marks as a recommendation or `NOT ESTABLISHED` before you write it.",
                      self.step("page.md", 1))
        self.assertIn("When `Offer — <Name>.md` sits beside the brief, read it too: the promise and the button take its "
                      "result, its terms and its first ask, and anything it marks as a recommendation or `NOT ESTABLISHED` "
                      "is confirmed with the user first.", self.step("hero.md", 1))

    def test_hero_asks_nothing_for_a_page_without_one(self):
        self.assertTrue(self.step("hero.md", 1).endswith(
            "A page with no hero (step 2) needs none of these questions: ask nothing and go to step 2."))

    def test_a_search_page_plan_keeps_the_keyword(self):
        self.assertIn("say so, and skip steps 3 to 12. On a Search page the plan also gives the six placements in "
                      "`${CLAUDE_PLUGIN_ROOT}/skills/cro/references/modes.md`: the title, the meta description, the "
                      "address, the H1, the first sentence (on a collection page it opens the category text) and an H2.",
                      self.step("page.md", 2))
        self.assertTrue(self.step("page.md", 1).endswith(
            "A page that gets a page plan instead of a deck (step 2) needs no awareness and no page role, so leave those "
            "questions out."))

    def test_the_layout_entry_names_the_playbooks(self):
        self.assertIn("Write each section through its playbooks. Where step 2 took a model's layout, the section's own "
                      "line there names them. Otherwise the \"Playbooks that write it\" cell of the section's row in the "
                      "order table does. They live in `${CLAUDE_PLUGIN_ROOT}/skills/conversion-page-build/references/"
                      "section-playbooks.md`.", self.step("page.md", 4))

    def test_a_layout_may_send_the_button_elsewhere(self):
        self.assertIn("on a page with a form that place is the form. A layout entry that names another place for the button "
                      "wins: on a bookings Contact page where people book, buy or enrol online, the button leads there, and "
                      "only the question form's own button sends the form. That send button belongs to the form and gets no "
                      "key in the deck. Where the entry makes the form the enquiry, the button leads to the form.",
                      self.step("page.md", 5))
        repeat = flat(section(read("skills", "conversion-page-build", "references", "section-playbooks.md"),
                              "Repeating the action"))
        self.assertIn("is a second action. One layout is an exception: on a bookings contact page with online booking the "
                      "button books, and a question form with its own send button sits below it for people who are not ready.",
                      repeat)

    def test_the_build_skill_yields_to_the_layout_file(self):
        build = self.said("conversion-page-build", "SKILL.md")
        self.assertIn("Where a layout file applies, its entry's sections and their order replace the eleven below. Write "
                      "that page as `../cro/references/page.md` says: a copy deck, or a page plan for a screen such as a "
                      "cart, which has no section specs. In a section spec, `section_type` is then the deck section's name "
                      "(`header`, `team`, `closer` and so on).", build)
        self.assertIn("section_type: <one of the eleven, or the deck section's name where a layout file applies>", build)
        self.assertNotIn("across all eleven sections", build)
        self.assertIn("Where a layout file applies, the page goes where `../cro/references/page.md` files it.",
                      flat(section(read("skills", "conversion-page-build", "SKILL.md"), "Where the page goes")))
        cell = next(l for l in read("skills", "design-handoff", "references", "section-to-component.md").splitlines()
                    if l.startswith("| `section_type` |"))
        self.assertIn("A deck section name picks its row in \"Layout families by section\" below, whose last column says "
                      "which of the eleven it stands for. Where it says new in v2 (`header`, `compare`, `team`), the components "
                      "come from the section's copy and its layout family", cell)

    def test_a_missing_runtime_stops_only_without_a_way_round(self):
        self.assertIn("In any other command, report that the runtime is missing and say to run `/cro setup`. Then go on "
                      "only where the procedure says how to go on without it; otherwise stop.",
                      self.said("cro", "SKILL.md"))
        self.assertIn("When the venv python does not exist, leave out the rendered look, say so and that `/cro setup` adds "
                      "it, and answer from the facts file.", self.step("research.md", 3))

    def test_a_plain_request_takes_its_command(self):
        self.assertIn("- No argument: read `references/kickoff.md` and follow it. When a plain request brought you here "
                      "instead of the typed command, take the command it names: \"audit this page\" is `audit`.",
                      read("skills", "cro", "SKILL.md").splitlines())

    def test_sweeps_edit_a_copy_deck_in_place(self):
        out = flat(section(read("skills", "copy-sweeps", "SKILL.md"), "Output"))
        self.assertTrue(out.endswith(
            "A copy deck from `/cro page` is edited in place instead, because the next commands read that one file. Keep "
            "its keys, its button labels and its quotes word for word, hand back a label or a quote you would change as a "
            "question, and run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/cro/scripts/deck_check.py \"<deck>\"` on it again."),
            out)

    def test_check_runs_the_site_gate_once_per_deck(self):
        self.assertIn("for `PARITY` and `FAQ_SCHEMA`. When the pages have different decks, run the site gate once per "
                      "deck, each time with the `--map` lines of that deck's pages. A page then reads SKIPPED for "
                      "`PARITY` in the other decks' runs, and its own deck's run is the one that counts.", self.step("check.md", 2))

    def test_check_reads_one_target_and_a_page_without_a_form(self):
        self.assertIn("`ONE_TARGET` is a WARN when the targets differ only after the `?`, as plan buttons do that open one "
                      "sign-up with the plan chosen: check that each opens the right plan.", self.step("check.md", 5))
        self.assertIn("A page with no form is SKIPPED here, and the row names the page's action.", self.step("check.md", 8))

    def test_two_pages_keep_an_ask_of_their_own(self):
        self.assertIn("the finding is for an ask the path rules out. Two pages keep an ask of their own, as their layout "
                      "entries say, and are no mismatch: a contact page whose button sends the question, and a shop's "
                      "homepage whose button leads to the products.", self.said("conversion-page-audit", "SKILL.md"))
        for text in (self.said("conversion-page-audit", "SKILL.md"), self.step("audit.md", 1)):
            self.assertIn("A mismatch is a finding only and changes no factor score.", text)
        short = ("A contact page whose button sends the question and a shop's homepage whose button leads to the products "
                 "are no mismatch either.")
        self.assertIn("is not a mismatch. " + short, self.step("audit.md", 1))
        self.assertIn("is not a mismatch. " + short,
                      self.said("conversion-page-audit", "references", "audit-framework.md"))

    def test_offer_asks_about_a_page_with_no_row(self):
        self.assertIn("Where the path is `pending`, write `NOT ESTABLISHED` for the goal and do not assume leads. Where the "
                      "page has no row, ask how its customers buy before you write that. Where the site's rows differ, ask "
                      "which page the offer is for.", self.said("offer-architect", "SKILL.md"))

    def test_the_brief_template_row_holds_the_goal(self):
        template = read("skills", "audience-research", "assets", "conversion-brief-template.md")
        self.assertIn("| <the goal the table above gives for the path> |", template)
        self.assertNotIn("<the ask>", template)
        row = next(l for l in template.splitlines() if l.startswith("| Plant-manager outreach landing page | B2B"))
        self.assertEqual(split_cells(row)[5], "Book a call")
        traffic = flat(section(template, "Traffic and awareness"))
        self.assertIn("a short, free first step, such as a stockout-risk review of one product line", traffic)

    def test_research_names_the_kickoff_item(self):
        text = self.said("audience-research", "SKILL.md")
        first = text.index("kickoff's business-and-buying-path question")
        self.assertTrue(text[first:].startswith("kickoff's business-and-buying-path question (item 3 of "
                                                "`../cro/references/kickoff.md`)"))

    def test_the_success_measure_is_not_always_leads(self):
        kickoff = self.said("cro", "references", "kickoff.md")
        self.assertIn("how the page performs today (leads, sales, sign-ups or bookings, whichever the business counts)",
                      kickoff)
        self.assertNotIn("performs in leads", kickoff)
        rules = section(read("skills", "cro", "references", "client-version.md"), "Rules")
        self.assertIn("- `Why it costs leads` is the usual label. When the page's row in the brief has another success "
                      "measure, name that one: `Why it costs sales`, `Why it costs sign-ups`, `Why it costs bookings`, or "
                      "`Why it costs reach` on a tender row.", rules.splitlines())

    def test_a_model_page_is_not_marked_down_for_what_its_entry_leaves_out(self):
        self.assertIn("An About, Pricing, Case study or Contact page audited as `service` on such a row is read with its "
                      "entry too: a section the entry leaves out, such as an ordered process on a Pricing page, costs no "
                      "points. A page with no such row is scored by the lines as they stand.", flat(how_to_score()))

    def test_compare_reads_the_row_and_both_headers(self):
        self.assertIn("Read the page's row in the brief too, where there is one, and the header line of both reports, "
                      "because step 3 asks whether the row named a business model at each audit.",
                      self.step("compare.md", 1))
        self.assertIn("a homepage whose brief row names a business model, or a D2C product page audited as `landing`, with "
                      "a before from 0.4.x or from before the page had that row; and an About, Pricing, Case study or "
                      "Contact page audited as `service` on such a row, with a before from 0.5.0 or older, or from before the "
                      "page had that row.",
                      self.step("compare.md", 3))

    def test_the_report_header_names_the_row(self):
        said = ("When the page's row names a business model or a buying path other than `pending`, the line ends with "
                "` · **Business model:** [model] · **Buying path:** [path]`; without such a row nothing is added.")
        self.assertIn("**Register:** [archetype]`. " + said, self.step("audit.md", 12))
        self.assertIn("**Register:** [archetype] [" + said + "]",
                      self.said("conversion-page-audit", "references", "report-template.md"))

    def test_the_consent_command_comes_with_the_rest_of_the_fill(self):
        send = self.step("form.md", 7)
        said = ("Under the command, list what else the script fills in, from `forms[0].filled` in "
                "`<folder>/simulated-success/form.json`, with each field's label from `forms[0].fields`: each choice in a "
                "list, each ticked box by its label, above all a terms or consent box, and each test value such as the phone "
                "number. Text fields get the line `Test submission, consented by <owner>, <date>` in the real send. On that "
                "yes the user runs the command")
        self.assertIn(said, send)
        self.assertLess(send.index("Always print the exact command"), send.index("Under the command"))

    def test_b2b_hero_form_and_contact(self):
        service = self.layout("b2b-services", "Service page")
        self.assertIn("With no checkout, calendar or download behind the button, warm and search visitors get a short hero "
                      "form.", service)
        self.assertNotIn("beside the image or in its place", service)
        self.assertIn("- **`Book a date`**: every button opens the calendar. Fed by paid ads, every button leads to a short "
                      "hero form that opens it, as the table says.", service)
        self.assertIn("as benefit lines (Direct pages only), three or four short points",
                      self.layout("b2b-services", "Contact"))

    def test_shop_layout_proof_truth_header_and_pay(self):
        home = self.layout("ecommerce", "Store homepage")
        self.assertIn("A compact strip so products stay close: rating with count and platform, named buyer reviews, "
                      "photos, press.", home)
        whole = flat(read("skills", "conversion-page-build", "references", "page-types-ecommerce.md"))
        self.assertIn("- **Truth.** Stock counts and countdowns only when true; an old price only as the law allows (EU: "
                      "the 30-day low).", whole)
        self.assertIn("- **Gaps.** `[NEEDED: <what>]`, never made up.", whole)
        self.assertIn("**Header** (deck `header`; playbook Header; register low). Store-wide offer, menu, search, cart and "
                      "breadcrumbs", self.layout("ecommerce", "Product page"))
        checkout = self.layout("ecommerce", "Checkout")
        self.assertIn("The pay button says the order must be paid.", checkout)
        self.assertNotIn("places the order", checkout)

    def test_saas_contact_calendar_takes_the_forms_place(self):
        contact = self.layout("saas", "Contact")
        self.assertIn("- **`Book a date`**: the calendar takes the form's place.", contact)
        self.assertNotIn("the calendar is a text link", contact)

    def test_bookings_layout_proofs_about_and_tender(self):
        home = self.layout("bookings", "Homepage")
        self.assertIn("two proofs, the price from and a button to the dates.", home)
        about = self.layout("bookings", "About")
        self.assertIn("5. **The people and the place** (deck `team`; playbook Team; register medium). Names, faces, what "
                      "each one teaches or does, qualifications a reader can check; photos of the rooms and surroundings, "
                      "and the address. 6. **FAQ**", about)
        self.assertIn("7. **Closer**", about)
        self.assertNotIn("8. **", about)
        self.assertIn("leave out places left; add a text link to one printable sheet with content, price and terms for the "
                      "people who approve it.", self.layout("bookings", "Offer page"))

    def test_b2b_and_shop_checks_match_their_layouts(self):
        self.assertIn("Unless the button leads to a calendar, a checkout or a download, warm or search visitors find a "
                      "short form in the first screen.", [r[0] for r in self.check_rows("b2b-services")])
        self.assertIn("Every crossed-out price is one the shop really charged; in the EU, the lowest price of the 30 days "
                      "before the cut.", [r[0] for r in self.check_rows("ecommerce")])

    def test_shop_checks_cover_about_and_contact(self):
        rows = self.check_rows("ecommerce")
        playbook = "](../../../docs/playbook/"
        expected = (("The button leads on to the products, or to the item the buying path asks for.", "About", "3/1*",
                     "about.md#build-the-about-page-like-your-other-pages-with-a-lighter-push-to-convert)"),
                    ("The people behind the store appear with names and real photos.", "About", "3/2*",
                     "about.md#add-a-team-section-with-real-photos)"),
                    ("The form asks only for what an answer needs.", "Contact", "3/1*",
                     "contact-and-forms.md#cut-every-form-field-that-does-not-earn-its-place)"),
                    ("The page says when a reply comes.", "Contact", "2/1*",
                     "contact-and-forms.md#list-three-to-five-benefits-and-next-steps-beside-the-form)"))
        for (check, page_type, priority, source), row in zip(expected, rows[-4:]):
            with self.subTest(check=check):
                self.assertEqual(row[:4], [check, page_type, priority, "Fix now"])
                self.assertTrue(row[4].endswith(playbook + source), row[4])

    def test_saas_and_bookings_checks_match_their_layouts(self):
        rows = self.check_rows("saas")
        at = next(i for i, r in enumerate(rows) if r[0].startswith("Where a shorter and a yearly plan"))
        self.assertEqual(rows[at + 1][:4], ["The price shown says how it is billed, and a yearly price shows its yearly "
                                            "total.", "Pricing", "3/1*", "Fix now"])
        self.assertIn(["The page gives a way on to the dates or to a quote.", "About"],
                      [r[:2] for r in self.check_rows("bookings")])


class ReadmeCreditsTests(unittest.TestCase):
    """The README tells a newcomer what 0.5.0 adds, and ATTRIBUTION.md credits who it came from."""

    MODELS = ("B2B services and lead-gen", "D2C e-commerce", "SaaS and sign-up", "Bookings and enrolments")
    PATHS = (("On the spot", "Buy now"), ("Sign up alone", "Start a trial or sign up"), ("Book a date", "Book or enrol"),
             ("Through a salesperson", "Book a call"),
             ("Tender or committee", "A low-commitment item the buyer can take to the committee"))

    def under(self, heading):
        body = md_section(ROOT / "README.md", heading)
        self.assertTrue(body, "no section %s" % heading)
        return flat(body)

    def test_readme_has_the_new_sections(self):
        for heading in ("## Business models", "## The buying question", "## The playbook"):
            self.under(heading)
        self.assertIn("### SaaS and bookings are a beta", md_section(ROOT / "README.md", "## Business models"))

    def test_readme_names_every_model_and_path(self):
        for model in self.MODELS:
            self.assertIn("| %s |" % model, self.under("## Business models"))
        for path, goal in self.PATHS:
            self.assertIn("| %s | %s |" % (path, goal), self.under("## The buying question"))

    def test_readme_states_the_limits(self):
        question = self.under("## The buying question")
        for said in ("the buying path is recorded as `pending`", "changes no factor score",
                     "An older brief without this section keeps working"):
            self.assertIn(said, question)
        playbook = self.under("## The playbook")
        for said in ("None of the authors wrote, reviewed or endorsed it", "the skills do not open it during a run"):
            self.assertIn(said, playbook)

    def test_readme_beta_note_says_what_is_thin(self):
        note = self.under("### SaaS and bookings are a beta")
        for said in ("SaaS and sign-up", "Bookings and enrolments", "thin", "sign-up or trial", "rates, reviews, booking", "cancelling"):
            self.assertIn(said, note)

    def test_readme_playbook_count_matches(self):
        counted = re.search(r"holds (\d+) rules", read("docs", "playbook", "README.md"))
        self.assertIsNotNone(counted)
        said = re.findall(r"(\d+) rules", self.under("## The playbook"))
        self.assertEqual(said, [counted.group(1)])

    def test_readme_evals_section_is_current(self):
        evals = self.under("## Evals")
        self.assertNotRegex(evals, r"gated|early access")
        self.assertIn("evals/0.5.0/", evals)
        self.assertIn("https://code.claude.com/docs/en/plugin-evals", evals)

    def test_attribution_credits_both_creators(self):
        sources = section_between(read("ATTRIBUTION.md"), "## 1. Sources", "## 2. Statement of changes")
        rows = [r for r in sources.splitlines() if r.startswith("| [")]
        creators = (
            ("Ar" + "sh " + "Sanwar" + "wala", ["https://www.youtube.com/@ar" + "sh-sanwar" + "wala"]),
            ("Er" + "rol " + "Tio" + "zon", ["https://www.youtube.com/c/Er" + "rol" + "Tio" + "zon",
                                        "https://er" + "rol" + "tio" + "zon.notion.site/300-cro-checklist"]),
        )
        for name, links in creators:
            row = [r for r in rows if "| %s |" % name in r]
            self.assertEqual(len(row), 1, name)
            for link in links:
                self.assertIn("(%s)" % link, row[0])

    def test_attribution_credits_the_first_screen_questions(self):
        text, lesson = read("ATTRIBUTION.md"), '"3 Questions to Ask When Designing a Sales Page"'
        sources = section_between(text, "## 1. Sources", "## 2. Statement of changes")
        row = [r for r in sources.splitlines() if "| %s |" % ("Er" + "rol " + "Tio" + "zon") in r]
        self.assertEqual(len(row), 1)
        self.assertIn("four first-screen questions in `/cro audit` follow his lesson " + lesson, row[0])
        audit = [r for r in text.splitlines() if r.startswith("| `skills/cro/references/audit.md` |")]
        self.assertEqual(len(audit), 1)
        self.assertIn(lesson, audit[0])

    def test_every_model_file_has_a_derivation_row(self):
        derivation = read("ATTRIBUTION.md").split("## 3. Derivation map", 1)[1]
        files = sorted(f for pattern in ("page-types-*.md", "checks-*.md") for f in (ROOT / "skills").rglob(pattern))
        self.assertEqual(len(files), 8)
        for path in files:
            self.assertIn("\n| `%s` |" % path.relative_to(ROOT).as_posix(), derivation)


class SettledConflictTests(unittest.TestCase):
    """The three questions the maintainer settled before 0.5.0: each entry is closed and states the rule in force."""

    RULES = {
        "Two buttons for two audiences on a homepage": (
            "A homepage the plugin builds has one main button, and each group's block links to that group's page.",
            "A live homepage that serves two distinct groups may have two, each leading to its own page"),
        "No button near the top of a long copy page": ("Keep the plugin's rule.",),
        "Placing the price low on the page": (
            "The price stays visible beside the button.",
            "A shop whose brief records a price objection may test it lower"),
    }

    def test_each_settled_question_is_closed_and_states_its_rule(self):
        for heading, rules in self.RULES.items():
            entry = md_section(ROOT / "docs/playbook/conflicts.md", "### " + heading)
            with self.subTest(entry=heading):
                self.assertIn("\n- Still open: no", entry)
                self.assertNotIn("Until this is settled", entry)
                for rule in rules:
                    self.assertIn(rule, entry)


class Release051DocsTests(unittest.TestCase):
    """0.5.1: the public documents and the playbook say what the plugin does."""

    def doc(self, name):
        return flat((ROOT / name).read_text(encoding="utf-8"))

    def has(self, name, *parts):
        text = self.doc(name)
        for part in parts:
            with self.subTest(doc=name, part=part):
                self.assertIn(part, text)

    def lacks(self, name, *parts):
        text = self.doc(name)
        for part in parts:
            with self.subTest(doc=name, part=part):
                self.assertNotIn(part, text)

    def test_real_test_send_is_described_in_full(self):
        self.has("PRIVACY.md", "Your email address, the line `Test submission, consented by <owner>, <date>` in the text fields",
                 "required boxes ticked, and whatever the form already holds in hidden or pre-filled fields.")
        self.lacks("PRIVACY.md", "The values shown to you before you agreed.")
        self.has("README.md", "lists what else the script will fill in, such as test values, list choices and ticked boxes")

    def test_readme_front_door_and_first_run(self):
        self.has("README.md", "## The front door The eighth skill, `cro`, sits in front of the seven.",
                 "Then run `/nca-conversion:cro setup` once, and `/nca-conversion:cro audit https://your-page.example/` for a first result. You need Python 3.10 or later.")
        self.lacks("README.md", "Version 2")

    def test_privacy_names_every_other_receiver_and_read(self):
        self.has("PRIVACY.md", "| Other hosts the audited page loads from |", "show your IP address to those hosts",
                 "local Lighthouse writes no such log", "The same holds for NotebookLM, which gets your research questions, and for Paper",
                 "| Your list of installed Claude plugins and npm's global folder |")

    def test_standard_library_claims_name_playwright(self):
        said = "The scripts use the standard library, and the four browser scripts also need Playwright."
        for name in ("PRIVACY.md", "CONTRIBUTING.md"):
            self.has(name, said)
        self.has("CONTRIBUTING.md", "the checks need no packages")
        self.lacks("CONTRIBUTING.md", "the scripts need no packages")

    def test_privacy_says_what_is_kept(self):
        self.has("PRIVACY.md", "reports, copy decks, screenshots, page text, `network-log.json`, `form.json` and `clarity.json`",
                 "Three downloads stay outside both places", "`~/.cache/pip` on Linux", "`~/.cache/ms-playwright` on Linux")
        self.lacks("PRIVACY.md", "Nothing is kept anywhere else.")

    def test_privacy_says_what_the_guard_lets_through(self):
        self.has("PRIVACY.md", "Hosts on the block list are stopped. In the rendered checks and the form test only GET, HEAD and "
                 "OPTIONS requests leave the browser, apart from the one test submission you agreed to")
        self.lacks("PRIVACY.md", "Only hosts on the block list are stopped")

    def test_installation_says_how_to_install_and_remove(self):
        self.has("docs/INSTALLATION.md", "installs at user scope without a confirmation step; the guide says this requires v2.1.339 or later",
                 "`claude plugin uninstall nca-conversion@nca-conversion --scope local`, with the scope you installed at.",
                 "Uninstalling the last copy also deletes the plugin's data folder, unless you add `--keep-data`.")
        self.lacks("docs/INSTALLATION.md", "Installing by name from inside a session needs")

    def test_migration_covers_allow_rules_and_new_pairs(self):
        self.has("docs/MIGRATION-0.4-to-0.5.md", "If you pasted allow rules from `setup --permissions`, run it again, because the rules name the version's folder.",
                 "Since 0.5.1 the same goes for an About, Pricing, Case study or Contact page whose row names a business model, with a before from 0.5.0 or older.")

    def test_own_words_check_reads_saved_answers(self):
        self.has("docs/playbook/sources.md", "--sources .study/transcripts --sources <saved answers folder>",
                 "Take citation markers such as [1] out of saved answers first, because they break the eight-word runs.")

    def test_conflicts_cover_carousels_bookings_and_old_prices(self):
        path = ROOT / "docs/playbook/conflicts.md"
        self.assertEqual(len(re.findall(r"^### ", path.read_text(encoding="utf-8"), re.M)), 40)
        entry = md_section(path, "### Carousels and sliders")
        self.assertEqual([line.split(":")[0] for line in entry.splitlines() if line.startswith("- ")],
                         ["- The sources", "- The plugin", "- Default", "- Still open"])
        self.assertIn("Show the items in a grid or a list. A product photo gallery the shopper swipes is the store template's own control "
                      "and may stay. A carousel is at most a split test on a live page. No buying path or register changes this.", entry)
        self.assertIn("A bookings contact page with online booking is the exception: its button books, and a question form with its own send button sits below.",
                      md_section(path, "### Where a button on a landing page should lead"))
        price = md_section(path, "### A raised compare-at price to make the saving look larger")
        self.assertIn("has to show, as a rule, the lowest price of at least the 30 days before it", price)
        self.assertIn("https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:01998L0006-20220528", price)

    def test_short_form_rules_do_not_claim_bookings(self):
        for name, heading in (("contact-and-forms.md", "### Use a short form, not a calendar booking, for paid ad traffic"),
                              ("landing-page.md", "### Ask for simple details in a short form before a calendar booking")):
            entry = md_section(ROOT / "docs/playbook" / name, heading)
            with self.subTest(doc=name):
                self.assertTrue(entry)
                self.assertNotIn("Also applies to Bookings", entry)

    def test_playbook_rule_wording(self):
        self.has("docs/playbook/design-hierarchy.md", "whole-page redesigns, copy included, brought 80 percent more conversions")
        self.has("docs/playbook/cart-and-checkout.md", "One checklist advises a grey background so the fields feel more trustworthy.")
        self.has("docs/playbook/pricing.md", "Do not copy that part: use real former prices only ([why](conflicts.md#a-raised-compare-at-price-to-make-the-saving-look-larger)).")
        self.has("docs/playbook/README.md", "Advice that bears on several topics appears in each of their files, so the count of 951 includes repeats.")
        self.has("docs/playbook/testing.md", "Split test it only where traffic and conversions are sufficient.")

    def test_manual_evals_stand_without_unseen_documents(self):
        self.lacks("evals/manual/audit-could-not-check.md", "Fixture location note", "the brief specified", "the brief singles out",
                   "git mv evals/manual/fixtures")
        self.lacks("evals/manual/register-fidelity.md", "spec §", "§")


if __name__ == "__main__":
    unittest.main()
