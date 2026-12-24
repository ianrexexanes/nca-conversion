import contextlib
import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_privacy  # noqa: E402

# Every needle is built from pieces, so this file never holds one whole.
LINUX_HOME = "/ho" + "me/someone/x"
MAC_HOME = "/Us" + "ers/a/"
WINDOWS_HOME = "C:\\Us" + "ers\\a\\"
ADDRESS = "someone@" + "nowhere.invalid"


def vault_names():
    return ["00 In" + "box", "03 Pro" + "jects", "07 AI" + "OS", "[" + "C] "]


class PrivacyCheckTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)

    def write(self, name, text):
        path = self.dir / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def allowlist(self, text):
        return check_privacy.load_allowlist(self.write("allow.txt", text))

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check_privacy.main(argv)
        self.stderr = err.getvalue()
        return code, out.getvalue()


class ScanTests(PrivacyCheckTestCase):
    def test_flags_linux_home_path(self):
        path = self.write("a.md", "see " + LINUX_HOME + " for it\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: HOME_PATH: {LINUX_HOME}"])

    def test_flags_mac_and_windows_home(self):
        path = self.write("a.md", "ok\nat " + MAC_HOME + "x\nor " + WINDOWS_HOME + "x\n")
        hits = check_privacy.scan([path], self.allowlist(""))
        self.assertEqual(hits, [f"{path}:2: HOME_PATH: {MAC_HOME}x", f"{path}:3: HOME_PATH: {WINDOWS_HOME}x"])

    def assert_one_hit(self, text, rule, match, allow=""):
        path = self.write("h.md", text)
        self.assertEqual(check_privacy.scan([path], self.allowlist(allow)), [f"{path}:1: {rule}: {match}"])

    def test_flags_wsl_home(self):
        self.assert_one_hit("cp /mn" + "t/c/Us" + "ers/bob/x .", "HOME_PATH", "/mn" + "t/c/Us" + "ers/bob/x")

    def test_flags_var_home(self):
        self.assert_one_hit("in /va" + "r/ho" + "me/bob/x", "HOME_PATH", "/va" + "r/ho" + "me/bob/x")

    def test_flags_volumes_home_with_a_space_in_the_volume_name(self):
        self.assert_one_hit("in /Vol" + "umes/Macintosh HD/Us" + "ers/bob/x", "HOME_PATH",
                            "/Vol" + "umes/Macintosh HD/Us" + "ers/bob/x")

    def test_flags_home_without_a_trailing_slash(self):
        self.assert_one_hit("cd /ho" + "me/bob.", "HOME_PATH", "/ho" + "me/bob")
        self.assert_one_hit("cd /Us" + "ers/bob", "HOME_PATH", "/Us" + "ers/bob")

    def test_flags_lowercase_windows_home(self):
        self.assert_one_hit("c:\\us" + "ers\\bob\\x", "HOME_PATH", "c:\\us" + "ers\\bob\\x")

    def test_url_and_relative_paths_named_home_are_not_hits(self):
        path = self.write("a.md", "see https://example.com/ho" + "me/page and docs/ho" + "me/page/x.md and /Us" + "ers/\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])

    def test_flags_vault_folder_names(self):
        for name in vault_names() + ["01 Comm" + "and Center"]:
            with self.subTest(name=name):
                path = self.write("v.md", "in " + name + "x\n")
                self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: VAULT_FOLDER: {name}"])

    def test_flags_email_not_allowlisted(self):
        path = self.write("a.md", "write to " + ADDRESS + ".\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: EMAIL: {ADDRESS}"])

    def test_version_like_tokens_are_not_emails(self):
        path = self.write("a.md", "uses actions/checkout@" + "v4.1.1 and pkg@" + "1.2.3 and name@" + "v4.1.1\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])

    def test_dotted_quad_domain_is_still_an_email(self):
        path = self.write("a.md", "http://user@" + "127.0.0.1/x\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: EMAIL: user@" + "127.0.0.1"])
        self.assertEqual(check_privacy.scan([path], self.allowlist("EMAIL @" + "127.0.0.1")), [])

    def test_allows_allowlisted_domain_and_address(self):
        allow = self.allowlist("EMAIL @example.com\nEMAIL noreply@github.com\n")
        path = self.write("a.md", "me@" + "example.com ME@" + "Example.com noreply@" + "github.com\n")
        self.assertEqual(check_privacy.scan([path], allow), [])
        other = self.write("b.md", "other@" + "github.com\nme@" + "sub.example.com\n")
        self.assertEqual([hit.split(": ", 2)[2] for hit in check_privacy.scan([other], allow)],
                         ["other@" + "github.com", "me@" + "sub.example.com"])

    def test_allows_allowlisted_home_prefix(self):
        allow = self.allowlist("HOME_PATH /home/u/\n")
        path = self.write("a.md", "/ho" + "me/u/.claude/x\n" + LINUX_HOME + "\ncd /ho" + "me/u\nand /ho" + "me/ubuntu/x\n")
        self.assertEqual(check_privacy.scan([path], allow),
                         [f"{path}:2: HOME_PATH: {LINUX_HOME}", f"{path}:4: HOME_PATH: /ho" + "me/ubuntu/x"])

    def test_clean_file_returns_no_hits(self):
        path = self.write("a.md", "Nothing private here: ~/.config/tool/key, docs/x.md, docs/home/page/x.md and 3 projects.\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])

    def test_skips_its_own_three_files(self):
        here = Path(check_privacy.__file__).resolve().parent
        own = [here / name for name in ("check_privacy.py", "test_check_privacy.py", "privacy_allowlist.txt")]
        self.assertEqual(check_privacy.scan(own, self.allowlist("")), [])

    def test_a_file_with_one_of_those_names_elsewhere_is_scanned(self):
        for name in ("check_privacy.py", "test_check_privacy.py", "privacy_allowlist.txt"):
            with self.subTest(name=name):
                path = self.write("other/" + name, ADDRESS + "\n")
                self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: EMAIL: {ADDRESS}"])

    def test_flags_home_after_an_escaped_newline_tab_or_return(self):
        for escape in ("\\n", "\\t", "\\r"):
            with self.subTest(escape=escape):
                self.assert_one_hit('"log": "line' + escape + LINUX_HOME + '"', "HOME_PATH", LINUX_HOME)

    def test_flags_home_after_a_one_letter_compiler_flag(self):
        for flag in ("-I", "-L"):
            with self.subTest(flag=flag):
                self.assert_one_hit("cc " + flag + LINUX_HOME, "HOME_PATH", LINUX_HOME)

    def test_flags_git_bash_home(self):
        path = "/c/Us" + "ers/bob/x"
        self.assert_one_hit("cd " + path, "HOME_PATH", path)

    def test_longer_words_before_home_are_still_not_hits(self):
        text = ("see https://example.com/ho" + "me/word src/ho" + "me/word ~/ho" + "me/word x-I/ho" + "me/word "
                "https://example.com/c/Us" + "ers/word\n")
        self.assertEqual(check_privacy.scan([self.write("a.md", text)], self.allowlist("")), [])

    def test_flags_the_folder_slug_of_a_home(self):
        for slug in ("-ho" + "me-bob-", "-Us" + "ers-bob-", "C--Us" + "ers-bob-", "c--us" + "ers-bob-"):
            with self.subTest(slug=slug):
                self.assert_one_hit("in projects/" + slug + "Documents", "HOME_PATH", slug)

    def test_a_hyphenated_word_is_not_a_folder_slug(self):
        text = "a stay-at-ho" + "me-mum-blog, the --ho" + "me-dir-x flag and Power-Us" + "ers-and-more\n"
        self.assertEqual(check_privacy.scan([self.write("a.md", text)], self.allowlist("")), [])

    def test_a_very_long_line_is_scanned_quickly(self):
        path = self.write("long.md", "a" * 200000 + "\n" + "a" * 100000 + "@" + "a" * 100000 + "\n")
        start = time.monotonic()
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])
        self.assertLess(time.monotonic() - start, 2)

    def test_skips_a_file_with_a_nul_byte_in_its_first_8_kb(self):
        path = self.dir / "nul.bin"
        path.write_bytes(b"\x00" + ADDRESS.encode() + b"\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])

    def test_scans_text_with_a_nul_byte_after_the_first_8_kb(self):
        path = self.dir / "late.txt"
        path.write_bytes(b"ok\n" + b"x" * 9000 + b"\x00\n" + ADDRESS.encode() + b"\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:3: EMAIL: {ADDRESS}"])

    def test_scans_latin1_text(self):
        path = self.dir / "latin.txt"
        path.write_bytes(b"caf\xe9\nwrite to " + ADDRESS.encode() + b"\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:2: EMAIL: {ADDRESS}"])

    def test_scans_utf16_text_with_a_bom(self):
        path = self.dir / "utf16.txt"
        path.write_bytes(("caf\u00e9\n" + ADDRESS + "\n").encode("utf-16"))
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:2: EMAIL: {ADDRESS}"])


class AllowlistTests(PrivacyCheckTestCase):
    def test_reads_typed_lines_and_skips_comments_and_blanks(self):
        allow = self.allowlist("# a comment\n\nEMAIL @example.com\nEMAIL a@b.test  # trailing note\nHOME_PATH /home/u/\n")
        self.assertEqual(allow, {"EMAIL": {"@example.com", "a@b.test"}, "HOME_PATH": {"/home/u/"}})

    def test_untyped_allowlist_line_is_an_error(self):
        for text in ("# ok\nexample.com\n", "# ok\nPHONE 123\n", "# ok\nEMAIL\n"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "line 2"):
                    self.allowlist(text)


    def test_home_path_prefix_must_end_in_a_separator(self):
        for text in ("# ok\nHOME_PATH /ho" + "me/u\n", "# ok\nHOME_PATH C:\\Us" + "ers\\u\n"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "line 2.*end in"):
                    self.allowlist(text)
        self.assertEqual(self.allowlist("HOME_PATH C:\\Us" + "ers\\u\\\n"), {"EMAIL": set(), "HOME_PATH": {"C:\\Us" + "ers\\u\\"}})


class MainTests(PrivacyCheckTestCase):
    def test_main_exit_codes(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        dirty = self.write("dirty.md", ADDRESS + "\n")
        self.assertEqual(self.run_main([str(clean)]), (0, ""))
        code, out = self.run_main([str(dirty)])
        self.assertEqual((code, out), (1, f"{dirty}:1: EMAIL: {ADDRESS}\n"))
        self.assertEqual(self.stderr, "check_privacy: 1 hit(s); fix the file\n")

    def test_main_exits_2_on_a_malformed_allowlist(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        broken = self.write("broken.txt", "example.com\n")
        with mock.patch.object(check_privacy, "ALLOWLIST", broken):
            code, out = self.run_main([str(clean)])
        self.assertEqual((code, out), (2, ""))
        self.assertRegex(self.stderr, r"^check_privacy: .*line 1.*\n$")

    def test_main_exits_2_on_a_missing_allowlist(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        with mock.patch.object(check_privacy, "ALLOWLIST", self.dir / "gone.txt"):
            code, out = self.run_main([str(clean)])
        self.assertEqual((code, out), (2, ""))
        self.assertRegex(self.stderr, r"^check_privacy: .*allowlist.*\n$")

    def test_main_exits_2_on_a_bad_home_path_prefix_in_the_allowlist(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        bad = self.write("bad.txt", "HOME_PATH /ho" + "me/u\n")
        with mock.patch.object(check_privacy, "ALLOWLIST", bad):
            code, _ = self.run_main([str(clean)])
        self.assertEqual(code, 2)
        self.assertIn("line 1", self.stderr)

    def test_main_exits_2_on_a_missing_path(self):
        dirty = self.write("dirty.md", ADDRESS + "\n")
        code, out = self.run_main([str(dirty), str(self.dir / "nope.md")])
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(self.stderr, f"check_privacy: no such path: {self.dir / 'nope.md'}\n")

    def test_main_scans_a_directory_argument_recursively_and_skips_dot_git(self):
        self.write("tree/clean.md", "Nothing private here.\n")
        self.write("tree/a/deep/b.md", ADDRESS + "\n")
        self.write("tree/.git/config", ADDRESS + "\n")
        code, out = self.run_main([str(self.dir / "tree")])
        self.assertEqual((code, out), (1, f"{self.dir / 'tree' / 'a' / 'deep' / 'b.md'}:1: EMAIL: {ADDRESS}\n"))

    def test_main_exits_2_outside_a_git_checkout(self):
        before = Path.cwd()
        os.chdir(self.dir)
        try:
            code, out = self.run_main([])
        finally:
            os.chdir(before)
        self.assertEqual((code, out), (2, ""))
        self.assertIn("git checkout", self.stderr)

    def test_main_exits_2_on_a_file_that_cannot_be_read(self):
        path = self.write("a.md", "Nothing private here.\n")
        with mock.patch.object(Path, "read_bytes", side_effect=PermissionError(13, "Permission denied", str(path))):
            code, out = self.run_main([str(path)])
        self.assertEqual((code, out), (2, ""))
        self.assertEqual(self.stderr, f"check_privacy: cannot read {path}: Permission denied\n")

    def test_main_checks_the_names_of_tracked_files(self):
        repo = self.make_repo()
        folder = vault_names()[1]
        note = vault_names()[3] + "Note.bin"
        (repo / folder).mkdir()
        (repo / folder / note).write_bytes(b"\x00")
        subprocess.run(["git", "-C", str(repo), "add", folder], check=True)
        code, out = self.run_main_in(repo)
        self.assertEqual(code, 1)
        self.assertIn(f"{folder}/{note}:0: VAULT_FOLDER: {folder}\n", out)
        self.assertIn(f"{folder}/{note}:0: VAULT_FOLDER: {vault_names()[3]}\n", out)

    def test_main_with_path_arguments_does_not_check_names(self):
        path = self.write(vault_names()[3] + "Note.md", "Nothing private here.\n")
        self.assertEqual(self.run_main([str(path)]), (0, ""))

    def make_repo(self):
        repo = self.dir / "repo"
        (repo / "sub" / "deep").mkdir(parents=True)
        (repo / "a.md").write_text("at " + LINUX_HOME + "\n", encoding="utf-8")
        (repo / "sub" / "deep" / "b.md").write_text(ADDRESS + "\n", encoding="utf-8")
        (repo / "untracked.md").write_text(ADDRESS + "\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "add", "a.md", "sub/deep/b.md"], check=True)
        return repo

    def run_main_in(self, folder):
        before = Path.cwd()
        os.chdir(folder)
        try:
            return self.run_main([])
        finally:
            os.chdir(before)

    def test_main_scans_from_repo_root_in_a_subfolder(self):
        repo = self.make_repo()
        from_root = self.run_main_in(repo)
        from_sub = self.run_main_in(repo / "sub" / "deep")
        self.assertEqual(from_root, from_sub)
        self.assertEqual(from_root, (1, f"a.md:1: HOME_PATH: {LINUX_HOME}\nsub/deep/b.md:1: EMAIL: {ADDRESS}\n"))

    def test_main_with_no_arguments_scans_only_tracked_files(self):
        code, out = self.run_main_in(self.make_repo())
        self.assertIn("sub/deep/b.md:1: EMAIL", out)
        self.assertNotIn("untracked.md", out)


if __name__ == "__main__":
    unittest.main()
