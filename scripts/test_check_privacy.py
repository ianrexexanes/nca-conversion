import contextlib
import io
import os
import subprocess
import sys
import tempfile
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
        return code, out.getvalue()


class ScanTests(PrivacyCheckTestCase):
    def test_flags_linux_home_path(self):
        path = self.write("a.md", "see " + LINUX_HOME + " for it\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: HOME_PATH: {LINUX_HOME}"])

    def test_flags_mac_and_windows_home(self):
        path = self.write("a.md", "ok\nat " + MAC_HOME + "x\nor " + WINDOWS_HOME + "x\n")
        hits = check_privacy.scan([path], self.allowlist(""))
        self.assertEqual(hits, [f"{path}:2: HOME_PATH: {MAC_HOME}x", f"{path}:3: HOME_PATH: {WINDOWS_HOME}x"])

    def test_flags_vault_folder_names(self):
        for name in vault_names() + ["01 Comm" + "and Center"]:
            with self.subTest(name=name):
                path = self.write("v.md", "in " + name + "x\n")
                self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: VAULT_FOLDER: {name}"])

    def test_flags_email_not_allowlisted(self):
        path = self.write("a.md", "write to " + ADDRESS + ".\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [f"{path}:1: EMAIL: {ADDRESS}"])

    def test_allows_allowlisted_domain_and_address(self):
        allow = self.allowlist("EMAIL @example.com\nEMAIL noreply@github.com\n")
        path = self.write("a.md", "me@" + "example.com ME@" + "Example.com noreply@" + "github.com\n")
        self.assertEqual(check_privacy.scan([path], allow), [])
        other = self.write("b.md", "other@" + "github.com\nme@" + "sub.example.com\n")
        self.assertEqual([hit.split(": ", 2)[2] for hit in check_privacy.scan([other], allow)],
                         ["other@" + "github.com", "me@" + "sub.example.com"])

    def test_allows_allowlisted_home_prefix(self):
        allow = self.allowlist("HOME_PATH /home/u/\n")
        path = self.write("a.md", "/ho" + "me/u/.claude/x\n" + LINUX_HOME + "\n")
        self.assertEqual(check_privacy.scan([path], allow), [f"{path}:2: HOME_PATH: {LINUX_HOME}"])

    def test_clean_file_returns_no_hits(self):
        path = self.write("a.md", "Nothing private here: ~/.config/tool/key, docs/x.md, docs/home/page/x.md and 3 projects.\n")
        self.assertEqual(check_privacy.scan([path], self.allowlist("")), [])

    def test_skips_its_own_three_files(self):
        own = [self.write(name, ADDRESS + "\n") for name in ("check_privacy.py", "test_check_privacy.py", "privacy_allowlist.txt")]
        other = self.write("other.md", ADDRESS + "\n")
        self.assertEqual(check_privacy.scan(own + [other], self.allowlist("")), [f"{other}:1: EMAIL: {ADDRESS}"])

    def test_skips_files_that_are_not_utf8_text(self):
        nul = self.dir / "nul.bin"
        nul.write_bytes(b"\x00" + ADDRESS.encode() + b"\n")
        latin = self.dir / "latin.txt"
        latin.write_bytes(b"\xff\xfe " + ADDRESS.encode() + b"\n")
        self.assertEqual(check_privacy.scan([nul, latin], self.allowlist("")), [])


class AllowlistTests(PrivacyCheckTestCase):
    def test_reads_typed_lines_and_skips_comments_and_blanks(self):
        allow = self.allowlist("# a comment\n\nEMAIL @example.com\nEMAIL a@b.test  # trailing note\nHOME_PATH /home/u/\n")
        self.assertEqual(allow, {"EMAIL": {"@example.com", "a@b.test"}, "HOME_PATH": {"/home/u/"}})

    def test_untyped_allowlist_line_is_an_error(self):
        for text in ("# ok\nexample.com\n", "# ok\nPHONE 123\n", "# ok\nEMAIL\n"):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, "line 2"):
                    self.allowlist(text)


class MainTests(PrivacyCheckTestCase):
    def test_main_exit_codes(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        dirty = self.write("dirty.md", ADDRESS + "\n")
        self.assertEqual(self.run_main([str(clean)]), (0, ""))
        code, out = self.run_main([str(dirty)])
        self.assertEqual((code, out), (1, f"{dirty}:1: EMAIL: {ADDRESS}\n"))

    def test_main_lets_a_broken_allowlist_surface(self):
        clean = self.write("clean.md", "Nothing private here.\n")
        broken = self.write("broken.txt", "example.com\n")
        with mock.patch.object(check_privacy, "ALLOWLIST", broken):
            with self.assertRaisesRegex(ValueError, "line 1"):
                self.run_main([str(clean)])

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
