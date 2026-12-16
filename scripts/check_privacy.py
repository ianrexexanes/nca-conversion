"""Flag home-directory paths, private notes-folder names and email addresses in every tracked file.

Run `python3 scripts/check_privacy.py` from anywhere inside the repo: it scans each file `git ls-files`
lists (tracked files only, so `git add` a new file first) and exits 0 when clean, 1 when it prints hits,
one per line as `<file>:<line>: <RULE>: <match>`, and 2 on an error (a message on stderr). Or pass file
or folder paths to scan just those; a folder is scanned recursively, skipping `.git`.

Rules: HOME_PATH (/home/<name>, /Users/<name>, C:\\Users\\<name> in any case, and the /mnt/<letter>/Users,
/var/home and /Volumes/<volume>/Users forms), VAULT_FOLDER (the eight numbered top-level folder names of a
private notes system, and a "[C] " file prefix), EMAIL. A file with a NUL byte in its first 8 KB is skipped
as binary unless it starts with a UTF-16 byte order mark; other text is decoded as UTF-8 with replacement
characters, so one stray accented character never hides a leak.

`scripts/privacy_allowlist.txt` lists what is allowed, one typed line each: `EMAIL @<domain>`,
`EMAIL <address>` or `HOME_PATH <prefix>` (a prefix ends in / or \\). `#` starts a comment. The script's own
three files (this one, its tests and the allowlist) are never scanned, since they have to name what they
look for.
"""
import codecs
import re
import subprocess
import sys
from pathlib import Path

ALLOWLIST = Path(__file__).resolve().parent / "privacy_allowlist.txt"
OWN_FILES = ("check_privacy.py", "test_check_privacy.py", "privacy_allowlist.txt")
BINARY_PROBE = 8192

_PATH_TAIL = r"""[^\s"'`<>)\]]*"""
_NAME = r"[\w.-]+"
_VAULT_FOLDERS = ("00 Inbox", "01 Command Center", "02 Daily Logs", "03 Projects", "04 Projects Archive",
                  "05 Templates", "06 Learning", "07 AIOS")
RULES = (
    ("HOME_PATH", re.compile(
        r"(?<![\w.~$-])(?:/home|/Users|/var/home|/mnt/[A-Za-z]/Users|/Volumes/[^/\r\n]+/Users)/" + _NAME
        + r"(?:/" + _PATH_TAIL + r")?"
        + r"|\b[A-Za-z]:\\{1,2}(?i:Users)\\{1,2}" + _NAME + r"(?:\\{1,2}" + _PATH_TAIL + r")?")),
    ("VAULT_FOLDER", re.compile(
        r"(?<!\d)(?:" + "|".join(re.escape(name) for name in _VAULT_FOLDERS) + r")|\[C\] ")),
    # An address ends in a name that starts with a letter, or in a dotted-quad IP, so name@v4.1.1 and pkg@1.2.3 are not emails.
    ("EMAIL", re.compile(
        r"[\w.+-]+@(?:(?:[A-Za-z0-9-]+\.)+[A-Za-z][A-Za-z0-9-]*|\d{1,3}(?:\.\d{1,3}){3}(?!\.?\d))")),
)


def load_allowlist(path: Path) -> dict[str, set[str]]:
    allow = {"EMAIL": set(), "HOME_PATH": set()}
    for number, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        kind, _, value = line.partition(" ")
        value = value.strip()
        if kind not in allow or not value:
            raise ValueError(f"{path}: line {number}: expected 'EMAIL @domain', 'EMAIL address' or "
                             f"'HOME_PATH prefix', got {raw.strip()!r}")
        if kind == "HOME_PATH" and not value.endswith(("/", "\\")):
            raise ValueError(f"{path}: line {number}: a HOME_PATH prefix must end in / or \\, got {value!r}")
        allow[kind].add(value.lower() if kind == "EMAIL" else value)
    return allow


def _allowed(rule: str, match: str, allow: dict[str, set[str]]) -> bool:
    if rule == "HOME_PATH":
        return any(candidate.startswith(prefix) for prefix in allow["HOME_PATH"]
                   for candidate in (match, match + "/", match + "\\"))
    if rule == "EMAIL":
        address = match.lower()
        return address in allow["EMAIL"] or "@" + address.split("@", 1)[1] in allow["EMAIL"]
    return False


def _read_text(path: Path) -> str | None:
    """The file's text, or None for a binary file."""
    data = path.read_bytes()
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return data.decode("utf-16", errors="replace")
    if b"\0" in data[:BINARY_PROBE]:
        return None
    return data.decode("utf-8", errors="replace")


def scan(paths: list[Path], allow: dict[str, set[str]]) -> list[str]:
    hits = []
    for path in paths:
        path = Path(path)
        if path.name in OWN_FILES or not path.is_file():
            continue
        text = _read_text(path)
        if text is None:
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for rule, pattern in RULES:
                for found in pattern.finditer(line):
                    match = found.group().rstrip(".,;:") if rule != "VAULT_FOLDER" else found.group()
                    if not _allowed(rule, match, allow):
                        hits.append(f"{path}:{number}: {rule}: {match}")
    return hits


def _tracked_files() -> tuple[Path, list[Path]]:
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
    root = Path(top.stdout.strip())
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, text=True, check=True)
    return root, [root / name for name in listed.stdout.split("\0") if name]


def _expand(args: list[str]) -> list[Path]:
    """The given files, with each folder replaced by every file under it (never inside .git)."""
    paths = []
    for arg in args:
        path = Path(arg)
        if path.is_dir():
            paths.extend(sorted(p for p in path.rglob("*") if p.is_file() and ".git" not in p.relative_to(path).parts))
        else:
            paths.append(path)
    return paths


def _fail(message: str) -> int:
    print(f"check_privacy: {message}", file=sys.stderr)
    return 2


def main(argv: list[str]) -> int:
    try:
        allow = load_allowlist(ALLOWLIST)
    except (OSError, ValueError) as error:
        return _fail(f"cannot use the allowlist: {error}")
    prefix = ""
    if argv:
        missing = [arg for arg in argv if not Path(arg).exists()]
        if missing:
            return _fail(f"no such path: {missing[0]}")
        paths = _expand(argv)
    else:
        try:
            root, paths = _tracked_files()
        except (OSError, subprocess.CalledProcessError):
            return _fail("run it inside the repo's git checkout, or pass file paths")
        prefix = f"{root}/"
    hits = scan(paths, allow)
    for hit in hits:
        print(hit.removeprefix(prefix))
    if hits:
        print(f"check_privacy: {len(hits)} hit(s); fix the file, or allow a test fixture in scripts/privacy_allowlist.txt",
              file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
