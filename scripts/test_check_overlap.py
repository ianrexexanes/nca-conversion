import contextlib
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_overlap  # noqa: E402

# Ten made-up words. Every fixture is built from them, never from real source text.
WORDS = "zephyr quartz lantern meadow copper violin harbor saffron tundra marble".split()
RUN8 = " ".join(WORDS[:8])
RUN7 = " ".join(WORDS[:7])
OTHER8 = "orchid velvet canyon ember lagoon prism falcon juniper"


class OverlapTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_overlap.main([str(a) for a in argv])
        self.stderr = err.getvalue()
        return code, out.getvalue()

    def gate(self, published, source_text="", checklist_text="x y z", extra=()):
        """Run main over one published file against one source file and one checklist file."""
        self.write("src/a.txt", source_text or "unrelated words that match nothing here at all")
        self.write("chk/a.md", checklist_text)
        pub = self.write("pub/p.md", published)
        code, out = self.run_main([*extra, "--sources", self.dir / "src", "--checklist", self.dir / "chk", pub])
        return code, out, pub


class NormaliseTests(OverlapTestCase):
    def test_normalise_lowercases_and_strips_punctuation(self):
        text = "Hello, WORLD! It’s a well-known (fact)... 2 and 3.5"
        self.assertEqual(check_overlap.normalise(text),
                         ["hello", "world", "it's", "a", "well", "known", "fact", "2", "and", "3", "5"])

    def test_normalise_drops_table_pipes_and_separator_rows(self):
        self.assertEqual(check_overlap.normalise("| a | --- |\n| :-: | b |"), ["a", "b"])


class VttTextTests(OverlapTestCase):
    def test_vtt_text_drops_timestamps_cues_and_tags(self):
        path = self.write("c.vtt", "WEBVTT\nKind: captions\nLanguage: en\n\n"
                                   "1\n00:00:00.000 --> 00:00:02.000 align:start position:0%\n"
                                   "alpha<00:00:00.500><c> beta &amp; gamma</c>\n\n"
                                   "2\n00:00:02.000 --> 00:00:04.000\ndelta <i>epsilon</i>\n")
        self.assertEqual(check_overlap.vtt_text(path), "alpha beta & gamma\ndelta epsilon")

    def test_vtt_text_collapses_rolling_caption_lines(self):
        # YouTube shape: a cue repeats the previous line, then adds the next one; a 10 ms cue repeats it again.
        youtube = ("WEBVTT\nKind: captions\nLanguage: en\n\n"
                   "00:00:00.000 --> 00:00:02.000 align:start position:0%\n \n"
                   "rivet<00:00:00.500><c> cobalt</c><00:00:01.000><c> thistle</c>\n\n"
                   "00:00:02.000 --> 00:00:02.010 align:start position:0%\nrivet cobalt thistle\n \n\n"
                   "00:00:02.010 --> 00:00:04.000 align:start position:0%\n"
                   "rivet cobalt thistle\nsorrel<00:00:02.500><c> pebble</c><00:00:03.000><c> ripple</c>\n\n"
                   "00:00:04.000 --> 00:00:04.010 align:start position:0%\nsorrel pebble ripple\n \n\n"
                   "00:00:04.010 --> 00:00:06.000 align:start position:0%\n"
                   "sorrel pebble ripple\nwillow<00:00:04.500><c> sparrow</c><00:00:05.000><c> glacier</c>\n")
        wanted = "rivet cobalt thistle\nsorrel pebble ripple\nwillow sparrow glacier"
        self.assertEqual(check_overlap.vtt_text(self.write("y.vtt", youtube)), wanted)
        # The same captions with an empty line (not a space) after each timing line.
        bare = youtube.replace("align:start position:0%\n \n", "align:start position:0%\n\n")
        self.assertEqual(check_overlap.vtt_text(self.write("b.vtt", bare)), wanted)

    def test_vtt_text_keeps_a_line_that_comes_back_later(self):
        path = self.write("r.vtt", "WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nno\n\n"
                                   "00:00:01.000 --> 00:00:02.000\nyes\n\n00:00:02.000 --> 00:00:03.000\nno\n")
        self.assertEqual(check_overlap.vtt_text(path), "no\nyes\nno")


class OverlapsTests(OverlapTestCase):
    def test_overlap_flags_eight_word_run(self):
        published = "Our own intro.\nMore of our own words.\nThen " + RUN8 + " and we end."
        found = check_overlap.overlaps(published, "something else first " + RUN8 + " then more")
        self.assertEqual(found, [RUN8])
        code, out, pub = self.gate(published, "something else first " + RUN8 + " then more")
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith(f"{pub}:3:"), lines[0])
        self.assertIn(RUN8, lines[0])
        self.assertIn("a.txt", lines[0])
        self.assertIn("1 hit", self.stderr)

    def test_overlap_reports_a_longer_run_once_with_every_word(self):
        run10 = " ".join(WORDS)
        self.assertEqual(check_overlap.overlaps("so " + run10 + " ok", run10), [run10])
        code, out, _ = self.gate(run10, run10)
        self.assertEqual((code, len(out.splitlines())), (1, 1))
        self.assertIn(run10, out)

    def test_overlap_ignores_case_and_punctuation_differences(self):
        shouted = ", ".join(w.upper() for w in WORDS[:8]) + "!"
        self.assertEqual(check_overlap.overlaps(shouted, RUN8), [RUN8])

    def test_overlap_ignores_seven_word_run(self):
        self.assertEqual(check_overlap.overlaps("before " + RUN7 + " after", "x " + RUN7 + " y"), [])
        code, out, _ = self.gate("before " + RUN7 + " after", "x " + RUN7 + " y")
        self.assertEqual((code, out), (0, ""))
        # n is a parameter: the same seven words are a hit at n=7.
        self.assertEqual(check_overlap.overlaps(RUN7, RUN7, n=7), [RUN7])

    def test_overlap_ignores_urls_and_table_pipes(self):
        slug = "-".join(WORDS[:8])
        for published in ("See https://example.com/" + slug + " for more.",
                          "See www.example.com/" + slug + "/ for more.",
                          "Read [the page](../docs/playbook/" + slug + ".md#" + slug + ") now."):
            with self.subTest(published=published):
                self.assertEqual(check_overlap.overlaps(published, RUN8), [])
        # A pipe is not a word: a run split across two cells is still the same run.
        self.assertEqual(check_overlap.overlaps("| a | " + " ".join(WORDS[:4]) + " | " + " ".join(WORDS[4:8]) + " |\n| --- | --- |",
                                                RUN8), [RUN8])

    def test_overlap_skips_front_matter_and_title_cells(self):
        front = "---\ntitle: \"" + RUN8 + "\"\n---\n\n# Note\n\nOwn words.\n"
        self.assertEqual(self.gate(front, RUN8)[:2], (0, ""))
        title_cell = "| Title | Note |\n| --- | --- |\n| " + RUN8 + " | own words |\n"
        self.assertEqual(self.gate(title_cell, RUN8)[:2], (0, ""))
        other_cell = "| Title | Note |\n| --- | --- |\n| own words | " + RUN8 + " |\n"
        code, out, pub = self.gate(other_cell, RUN8)
        self.assertEqual(code, 1)
        self.assertTrue(out.startswith(f"{pub}:3:"), out)
        # Only a block at the very top is front matter; the same block further down is text.
        later = "Own words first.\n\n---\ntitle: \"" + RUN8 + "\"\n---\n"
        self.assertEqual(self.gate(later, RUN8)[0], 1)
        # Only the Title column is skipped, and only inside its own table.
        after_table = "| Title |\n| --- |\n| own |\n\n" + RUN8 + "\n"
        self.assertEqual(self.gate(after_table, RUN8)[0], 1)

    def test_overlap_finds_a_run_that_spans_rolling_caption_cues(self):
        captions = ("WEBVTT\n\n00:00:00.000 --> 00:00:02.000\n\n" + " ".join(WORDS[:3]) + "\n\n"
                    "00:00:02.000 --> 00:00:04.000\n" + " ".join(WORDS[:3]) + "\n" + " ".join(WORDS[3:6]) + "\n\n"
                    "00:00:04.000 --> 00:00:06.000\n" + " ".join(WORDS[3:6]) + "\n" + " ".join(WORDS[6:9]) + "\n")
        self.write("src/c.vtt", captions)
        pub = self.write("pub/p.md", "Intro. " + RUN8 + ".\n")
        self.write("chk/a.md", "x y z")
        code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", pub])
        self.assertEqual(code, 1, out)
        self.assertIn("c.vtt", out)


class ListedTermTests(OverlapTestCase):
    TERM = " ".join(WORDS[:8])

    def test_overlap_skips_a_run_inside_a_listed_term(self):
        published = "Our own intro.\n- " + self.TERM.replace(" ", "?\n- ") + "\nOur own outro."
        terms = [check_overlap.normalise(self.TERM)]
        self.assertEqual(check_overlap.overlaps(published, self.TERM, terms=terms), [])
        self.assertEqual(check_overlap.overlaps(published, self.TERM), [self.TERM])

    def test_overlap_flags_a_run_that_extends_past_a_listed_term(self):
        published = self.TERM + " " + WORDS[8]
        source = " ".join(WORDS[1:9])  # the last 8-word window holds a word outside the term
        terms = [check_overlap.normalise(self.TERM)]
        self.assertEqual(check_overlap.overlaps(published, source, terms=terms), [" ".join(WORDS[1:9])])

    def test_shipped_terms_file_loads(self):
        path = Path(check_overlap.__file__).resolve().parent / "overlap_terms.txt"
        terms = check_overlap.load_terms(path)
        self.assertGreaterEqual(len(terms), 1)
        for term in terms:
            self.assertGreaterEqual(len(term), check_overlap.RUN)


class CitedTitleTests(OverlapTestCase):
    """A playbook source line quotes the video's title in front of its timestamp link."""

    LINK = ": [01:02](https://youtu.be/abcdefghijk?t=62)"

    def cited(self, line, *titles):
        """Exit code for one source line, with `titles` in the Title column of the list of sources."""
        rows = "".join(f"| Channel | abcdefghijk | {title} | studied |\n" for title in titles)
        listed = self.write("sources.md", "# Sources\n\n| Channel | Video id | Title | Status |\n"
                                          "| --- | --- | --- | --- |\n" + rows)
        with mock.patch.object(check_overlap, "TITLES_FILE", listed, create=True):
            return self.gate("Sources:\n\n" + line + "\n", RUN8)[0]

    def test_overlap_skips_a_listed_title_in_a_source_line(self):
        self.assertEqual(self.cited(f'- Channel, "{RUN8}"' + self.LINK, RUN8), 0)

    def test_overlap_skips_a_listed_title_that_holds_a_pipe(self):
        title = f"{RUN7} | {WORDS[7]}"
        self.assertEqual(self.cited(f'- Channel, "{title}"' + self.LINK, title.replace("|", "\\|")), 0)

    def test_overlap_flags_a_title_that_is_not_listed(self):
        self.assertEqual(self.cited(f'- Channel, "{RUN8}"' + self.LINK, OTHER8), 1)

    def test_overlap_flags_copied_words_added_to_a_listed_title(self):
        self.assertEqual(self.cited(f'- Channel, "{OTHER8} {RUN8}"' + self.LINK, OTHER8), 1)

    def test_overlap_flags_a_listed_title_without_its_timestamp_link(self):
        self.assertEqual(self.cited(f'- Channel, "{RUN8}" is worth a look', RUN8), 1)

    def test_overlap_reads_the_rest_of_a_source_line(self):
        self.assertEqual(self.cited(f'- {RUN8}, "{OTHER8}"' + self.LINK, OTHER8), 1)

    def test_a_missing_list_of_sources_exempts_no_title(self):
        with mock.patch.object(check_overlap, "TITLES_FILE", self.dir / "none.md", create=True):
            self.assertEqual(self.gate(f'- Channel, "{RUN8}"' + self.LINK + "\n", RUN8)[0], 1)


class FolderTests(OverlapTestCase):
    def test_sources_repeat_and_folders_are_read_recursively(self):
        self.write("one/deep/er/a.vtt", "WEBVTT\n\n00:00:00.000 --> 00:00:02.000\n" + RUN8 + "\n")
        self.write("two/b.txt", OTHER8 + "\n")
        self.write("two/ignored.json", "mistral tern cinder aspen fjord garnet heron ivory\n")
        self.write("chk/c.md", "x y z")
        pub = self.write("pub/p.md", "A " + RUN8 + " B.\n\nC " + OTHER8 + " D.\n\nE mistral tern cinder aspen fjord garnet heron ivory F.\n")
        code, out = self.run_main(["--sources", self.dir / "one", "--sources", self.dir / "two",
                                   "--checklist", self.dir / "chk", pub])
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(len(lines), 2, out)
        self.assertTrue(lines[0].startswith(f"{pub}:1:") and "a.vtt" in lines[0], lines[0])
        self.assertTrue(lines[1].startswith(f"{pub}:3:") and "b.txt" in lines[1], lines[1])

    def test_checklist_read_recursively(self):
        self.write("src/a.txt", "unrelated words that match nothing here at all")
        self.write("chk/x/y/items_all.csv", "Name,Impact\n\"" + RUN8 + "\",3\n")
        self.write("chk/x/page.md", "# Item\n\n" + OTHER8 + "\n")
        self.write("chk/x/skipped.json", "mistral tern cinder aspen fjord garnet heron ivory\n")
        pub = self.write("pub/p.md", RUN8 + "\n\n" + OTHER8 + "\n\nmistral tern cinder aspen fjord garnet heron ivory\n")
        code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", pub])
        self.assertEqual(code, 1)
        lines = out.splitlines()
        self.assertEqual(len(lines), 2, out)
        self.assertIn("items_all.csv", lines[0])
        self.assertIn("page.md", lines[1])

    def test_source_folders_are_read_through_symlinks_without_looping(self):
        real = self.dir / "real"
        self.write("real/sub/a.txt", RUN8 + "\n")
        os.symlink(real, self.dir / "link")
        os.symlink(real, real / "sub" / "back")
        self.write("chk/c.md", "x y z")
        pub = self.write("pub/p.md", RUN8 + "\n")
        for source in (self.dir / "link", real):
            with self.subTest(source=source.name):
                code, out = self.run_main(["--sources", source, "--checklist", self.dir / "chk", pub])
                self.assertEqual(code, 1)
                self.assertEqual(len(out.splitlines()), 1, out)
                self.assertEqual(len(check_overlap._files(source, {".txt"})), 1)

    def test_a_symlinked_folder_inside_a_source_folder_is_read(self):
        self.write("elsewhere/a.txt", RUN8 + "\n")
        self.write("src/own.txt", "unrelated words that match nothing here at all")
        os.symlink(self.dir / "elsewhere", self.dir / "src" / "study")
        self.write("chk/c.md", "x y z")
        pub = self.write("pub/p.md", RUN8 + "\n")
        code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", pub])
        self.assertEqual(code, 1, out)

    def test_published_folder_reads_nested_text_files_only(self):
        self.write("src/a.txt", RUN8 + "\n")
        self.write("chk/c.md", "x y z")
        self.write("pub/deep/er/one.yml", "k: " + RUN8 + "\n")
        self.write("pub/page.html", "<p>" + RUN8 + "</p>\n")
        self.write("pub/notes.txt", RUN8 + "\n")
        code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", self.dir / "pub"])
        self.assertEqual(code, 1)
        self.assertEqual(sorted(Path(line.split(":")[0]).name for line in out.splitlines()), ["one.yml", "page.html"])


class MarkupTests(OverlapTestCase):
    def check(self, name, text):
        self.write("src/a.txt", RUN8 + " and then it is over & done")
        self.write("chk/a.md", "x y z")
        pub = self.write("pub/" + name, text)
        code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", pub])
        return code, out, pub

    def test_html_tags_do_not_split_a_run(self):
        text = "<p>\n" + " ".join(WORDS[:3]) + " <em class=\"x\">" + WORDS[3] + "</em>\n" + " ".join(WORDS[4:8]) + "</p>\n"
        code, out, pub = self.check("p.html", text)
        self.assertEqual(code, 1, out)
        self.assertIn(f"{pub}:2: 8 shared words", out)

    def test_a_tag_inside_a_word_keeps_the_word_whole(self):
        word = WORDS[3]
        text = "<p>" + " ".join(WORDS[:3]) + " " + word[:2] + "<em>" + word[2:] + "</em> " + " ".join(WORDS[4:8]) + "</p>\n"
        code, out, _ = self.check("p.html", text)
        self.assertEqual(code, 1, out)

    def test_html_entities_are_unescaped(self):
        code, out, _ = self.check("p.html", "<p>" + " ".join(WORDS[5:8]) + " and then it&#32;is over &amp; done</p>\n")
        self.assertEqual(code, 1, out)
        code, out, _ = self.check("p.html", "<p>" + "&#32;".join(WORDS[:8]) + "</p>\n")
        self.assertEqual(code, 1, out)

    def test_html_attribute_text_is_still_read(self):
        code, out, pub = self.check("p.html", "<p>x</p>\n<img alt=\"" + RUN8 + "\">\n")
        self.assertEqual(code, 1, out)
        self.assertIn(f"{pub}:2:", out)

    def test_json_string_values_are_decoded(self):
        value = " ".join(WORDS[:4]) + "\\n" + " ".join(WORDS[4:8])
        code, out, pub = self.check("p.json", '{\n  "id": 1,\n  "prompt": "' + value + '"\n}\n')
        self.assertEqual(code, 1, out)
        self.assertIn(f"{pub}:3: 8 shared words", out)

    def test_a_file_that_is_not_valid_json_is_read_as_text(self):
        code, out, pub = self.check("p.json", "{ not json\n" + RUN8 + "\n")
        self.assertEqual(code, 1, out)
        self.assertIn(f"{pub}:2:", out)


class UnreadableInputTests(OverlapTestCase):
    def assert_usage_error(self, name, **patch):
        code, out, _ = self.gate("nothing shared")
        self.assertEqual(code, 0, out)
        with mock.patch.object(check_overlap, patch["constant"], patch["path"]):
            code, out, _ = self.gate("nothing shared")
        self.assertEqual((code, out), (2, ""), self.stderr)
        self.assertIn(name, self.stderr)

    def test_a_missing_terms_file_is_a_usage_error(self):
        self.assert_usage_error("gone.txt", constant="TERMS_FILE", path=self.dir / "gone.txt")

    def test_a_terms_file_that_is_not_utf_8_is_a_usage_error(self):
        path = self.dir / "bad.txt"
        path.write_bytes(b"caf\xe9\n")
        self.assert_usage_error("bad.txt", constant="TERMS_FILE", path=path)

    def test_a_titles_file_that_is_not_utf_8_is_a_usage_error(self):
        path = self.dir / "titles.md"
        path.write_bytes(b"caf\xe9\n")
        self.assert_usage_error("titles.md", constant="TITLES_FILE", path=path)

    def test_any_file_that_is_not_utf_8_is_a_usage_error(self):
        for name in ("src/a.txt", "src/c.vtt", "chk/a.md", "pub/p.md"):
            with self.subTest(name=name):
                self.write("src/a.txt", "some words here")
                self.write("chk/a.md", "some words here")
                self.write("pub/p.md", "some words here")
                (self.dir / "src/c.vtt").unlink(missing_ok=True)
                (self.dir / name).write_bytes(b"caf\xe9\n")
                code, out = self.run_main(["--sources", self.dir / "src", "--checklist", self.dir / "chk", self.dir / "pub"])
                self.assertEqual((code, out), (2, ""), self.stderr)
                self.assertIn(str(self.dir / name), self.stderr)


class MainExitCodeTests(OverlapTestCase):
    def test_main_exit_codes(self):
        self.assertEqual(self.gate("Words of our own about buttons and pages.")[:2], (0, ""))
        self.assertEqual(self.gate(RUN8, RUN8)[0], 1)
        pub, chk = self.dir / "pub/p.md", self.dir / "chk"
        code, _ = self.run_main(["--checklist", chk, pub])
        self.assertEqual(code, 2)

    def test_a_missing_folder_or_target_is_a_usage_error_not_a_pass(self):
        self.gate("own words")
        pub, src, chk = self.dir / "pub/p.md", self.dir / "src", self.dir / "chk"
        gone = self.dir / "gone"
        cases = {"sources": ["--sources", gone, "--checklist", chk, pub],
                 "second sources": ["--sources", src, "--sources", gone, "--checklist", chk, pub],
                 "checklist": ["--sources", src, "--checklist", gone, pub],
                 "target": ["--sources", src, "--checklist", chk, gone],
                 "no target": ["--sources", src, "--checklist", chk],
                 "no checklist flag": ["--sources", src, pub]}
        for name, argv in cases.items():
            with self.subTest(name):
                code, out = self.run_main(argv)
                self.assertEqual((code, out), (2, ""))
                self.assertNotEqual(self.stderr, "")

    def test_a_gate_that_reads_nothing_is_a_usage_error(self):
        self.write("chk/c.md", "x y z")
        pub = self.write("pub/p.md", "own words\n")
        empty = self.dir / "empty"
        empty.mkdir()
        self.write("onlyjson/a.json", "{}")
        for name, sources, target in (("empty sources", empty, pub), ("sources of other types", self.dir / "onlyjson", pub),
                                      ("empty target folder", self.write("src/a.txt", "one two three").parent, empty)):
            with self.subTest(name):
                code, out = self.run_main(["--sources", sources, "--checklist", self.dir / "chk", target])
                self.assertEqual((code, out), (2, ""))
                self.assertNotEqual(self.stderr, "")
        code, _ = self.run_main(["--sources", self.dir / "src", "--checklist", empty, pub])
        self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
