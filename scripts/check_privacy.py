"""Flag home-directory paths, private notes-folder names and email addresses in every tracked file.

Run `python3 scripts/check_privacy.py` from anywhere inside the repo: it scans each file `git ls-files`
lists and exits 0 when clean, 1 when it prints hits, one per line as `<file>:<line>: <RULE>: <match>`.
Or pass file paths to scan just those. Files that are not UTF-8 text are skipped.

Rules: HOME_PATH (/home/<name>/, /Users/<name>/, C:\\Users\\<name>\\), VAULT_FOLDER (the eight
numbered top-level folder names of a private notes system, and a "[C] " file prefix), EMAIL.

`scripts/privacy_allowlist.txt` lists what is allowed, one typed line each: `EMAIL @<domain>`,
`EMAIL <address>` or `HOME_PATH <prefix>`. `#` starts a comment. The script's own three files
(this one, its tests and the allowlist) are never scanned, since they have to name what they look for.
"""
import re
import subprocess
import sys
from pathlib import Path

ALLOWLIST = Path(__file__).resolve().parent / "privacy_allowlist.txt"
OWN_FILES = ("check_privacy.py", "test_check_privacy.py", "privacy_allowlist.txt")

_PATH_TAIL = r"""[^\s"'`<>)\]]*"""
_VAULT_FOLDERS = ("00 Inbox", "01 Command Center", "02 Daily Logs", "03 Projects", "04 Projects Archive",
                  "05 Templates", "06 Learning", "07 AIOS")
RULES = (
    ("HOME_PATH", re.compile(
        r"(?<![\w.~$-])/(?:home|Users)/[\w.-]+/" + _PATH_TAIL
        + r"|\b[A-Za-z]:\\{1,2}Users\\{1,2}[\w.-]+\\{1,2}" + _PATH_TAIL)),
    ("VAULT_FOLDER", re.compile(
        r"(?<!\d)(?:" + "|".join(re.escape(name) for name in _VAULT_FOLDERS) + r")|\[C\] ")),
    ("EMAIL", re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")),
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
        allow[kind].add(value.lower() if kind == "EMAIL" else value)
    return allow


def _allowed(rule: str, match: str, allow: dict[str, set[str]]) -> bool:
    if rule == "HOME_PATH":
        return any(match.startswith(prefix) for prefix in allow["HOME_PATH"])
    if rule == "EMAIL":
        address = match.lower()
        return address in allow["EMAIL"] or "@" + address.split("@", 1)[1] in allow["EMAIL"]
    return False


def scan(paths: list[Path], allow: dict[str, set[str]]) -> list[str]:
    hits = []
    for path in paths:
        path = Path(path)
        if path.name in OWN_FILES or not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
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


def main(argv: list[str]) -> int:
    allow = load_allowlist(ALLOWLIST)
    prefix = ""
    if argv:
        paths = [Path(arg) for arg in argv]
    else:
        try:
            root, paths = _tracked_files()
        except (OSError, subprocess.CalledProcessError):
            print("check_privacy: run it inside the repo's git checkout, or pass file paths", file=sys.stderr)
            return 2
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
