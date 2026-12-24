"""Fail when published text shares a run of 8 or more words with a private source.

The maintainer keeps video transcripts, saved answers and a checklist in a private folder.
Text in this repository has to be in our own words, so this check compares each published
file with those sources and reports every place where 8 or more consecutive words (case and
punctuation ignored) are the same.

    python3 scripts/check_overlap.py --sources <dir> [--sources <dir> ...] --checklist <dir> <files or dirs...>

Named terms listed in overlap_terms.txt (next to this script) are not counted: a shared run that
lies wholly inside one occurrence of a listed term is skipped. A run that reaches past the term is
still a hit.

Video titles are not counted where they are quoted as titles: in a note's front matter, in a table
column headed Title, and in a source line (the channel, the title in quotes, a timestamp link) when
docs/playbook/sources.md lists that exact title.

In .html files tags are dropped and entities decoded; the quoted attribute values are checked too. In .json
files the string values are read, or the raw text when the file is not valid JSON.

Exit 0 when clean, 1 when there are hits, 2 on a usage error (a missing folder, nothing to read, a file
that cannot be read or is not UTF-8). A missing list of titles is allowed and exempts no title.
"""
import argparse
import html
import json
import os
import re
import sys
from pathlib import Path

RUN = 8
TERMS_FILE = Path(__file__).resolve().parent / "overlap_terms.txt"
TITLES_FILE = Path(__file__).resolve().parent.parent / "docs" / "playbook" / "sources.md"
SOURCE_SUFFIXES = {".vtt", ".txt", ".md"}
CHECKLIST_SUFFIXES = {".md", ".csv"}
PUBLISHED_SUFFIXES = {".md", ".yml", ".json", ".cff", ".html"}

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
LINK_TARGET = re.compile(r"\]\([^)\s]*\)")
URL = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
CUE_TAG = re.compile(r"<[^>]*>")
# A tag, quoted attribute values included; comments are left in, their text is published too.
HTML_TAG = re.compile(r"""<(?!!--)[A-Za-z/!?](?:[^<>"']|"[^"]*"|'[^']*')*>""")
INLINE_TAG = re.compile(r"</?(?:a|abbr|b|code|em|i|mark|s|small|span|strong|sub|sup|u)(?![\w-])", re.IGNORECASE)
ATTRIBUTE_VALUE = re.compile(r"""=\s*("[^"]*"|'[^']*')""")
JSON_STRING = re.compile(r'"(?:[^"\\\n]|\\.)*"')
UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
SEPARATOR_CELL = re.compile(r"\s*:?-+:?\s*")
CITED_TITLE = re.compile(r'- [^"]*, "(?P<title>.+)": \[\d+:\d\d\]\(')


class UsageError(Exception):
    """The command line asked for something the check cannot do; main turns it into exit 2."""


def _tokens(text: str) -> list[tuple[str, int]]:
    """Every word of `text` in order, lowercased, with the 1-based line it sits on."""
    found = []
    for number, line in enumerate(text.splitlines(), 1):
        line = URL.sub(" ", LINK_TARGET.sub(" ", line)).replace("’", "'").replace("‘", "'")
        found.extend((match.group(), number) for match in WORD.finditer(line.lower()))
    return found


def normalise(text: str) -> list[str]:
    """The words of `text`: lowercase, without punctuation, URLs, link targets or table pipes."""
    return [word for word, _ in _tokens(text)]


def _read(path: Path) -> str:
    """The file's text; a file that cannot be read or is not UTF-8 is a usage error, never a silent pass."""
    try:
        return Path(path).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise UsageError(f"cannot read {path}: {error}") from error


def vtt_text(path: Path) -> str:
    """The spoken text of a WebVTT caption file, one spoken line per line.

    Drops the header, cue numbers, timings, and inline timing and style tags. YouTube's
    auto-captions are rolling: each cue repeats the previous line and adds the next, and a
    10 ms cue repeats it once more. A line equal to the one just before it is therefore dropped.
    """
    raw = _read(path).splitlines()
    first_cue = next((i for i, line in enumerate(raw) if "-->" in line), len(raw))
    kept = []
    for i in range(first_cue, len(raw)):
        if "-->" in raw[i]:
            continue
        starts_a_block = i == 0 or not raw[i - 1].strip()
        if starts_a_block and i + 1 < len(raw) and "-->" in raw[i + 1]:
            continue  # a cue number or name
        line = " ".join(html.unescape(CUE_TAG.sub("", raw[i])).split())
        if line and (not kept or kept[-1] != line):
            kept.append(line)
    return "\n".join(kept)


def _shingles(words: list[str], n: int):
    for start in range(len(words) - n + 1):
        yield start, " ".join(words[start:start + n])


def load_terms(path: Path) -> list[list[str]]:
    """The listed named terms as normalised word lists; blank lines and # comments are skipped."""
    terms = []
    for line in _read(path).splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            terms.append(normalise(line))
    return [term for term in terms if term]


def _marked(words: list[str], terms) -> set[int]:
    """Every word position of `words` that lies inside an occurrence of one of `terms`."""
    marked = set()
    for term in terms:
        size = len(term)
        for start in range(len(words) - size + 1):
            if words[start:start + size] == term:
                marked.update(range(start, start + size))
    return marked


def _runs(words: list[str], known, n: int, marked=frozenset()) -> list[tuple[int, int]]:
    """(start, stop) word positions of each maximal run of at least `n` words that `known` holds.

    A window whose positions are all in `marked` (inside a listed term) does not count.
    """
    runs, start, last = [], None, None
    for position, shingle in _shingles(words, n):
        if shingle in known and not all(i in marked for i in range(position, position + n)):
            if start is None:
                start = position
            last = position
        elif start is not None:
            runs.append((start, last + n))
            start = None
    if start is not None:
        runs.append((start, last + n))
    return runs


def overlaps(published: str, source: str, n: int = RUN, terms=()) -> list[str]:
    """Each maximal run of `n` or more consecutive words (normalised) that both texts hold."""
    words = normalise(published)
    known = {shingle for _, shingle in _shingles(normalise(source), n)}
    return [" ".join(words[start:stop]) for start, stop in _runs(words, known, n, _marked(words, terms))]


def _row_cells(line: str):
    """The cells of a Markdown table row, or None when the line is not one."""
    stripped = line.strip()
    if not stripped.startswith("|"):
        return None
    body = stripped[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return UNESCAPED_PIPE.split(body)


def _is_separator(cells) -> bool:
    return bool(cells) and all(SEPARATOR_CELL.fullmatch(cell) for cell in cells)


def _blank_front_matter(lines: list[str]) -> None:
    """Empty the YAML front matter at the top of a note, keeping every line number."""
    if lines and lines[0].lstrip("\ufeff").rstrip() == "---":
        for end in range(1, len(lines)):
            if lines[end].rstrip() in ("---", "..."):
                lines[:end + 1] = [""] * (end + 1)
                return


def _title_cells(lines: list[str]):
    """(line index, cells, column) of each table row under a header with a column named Title."""
    title_column = None
    for i, line in enumerate(lines):
        cells = _row_cells(line)
        if cells is None:
            title_column = None
            continue
        following = _row_cells(lines[i + 1]) if i + 1 < len(lines) else None
        if following is not None and _is_separator(following) and not _is_separator(cells):
            names = [re.sub(r"[*_`\s]", "", cell).lower() for cell in cells]
            title_column = names.index("title") if "title" in names else None
        elif title_column is not None and title_column < len(cells) and not _is_separator(cells):
            yield i, cells, title_column


def _blank_title_cells(lines: list[str]) -> None:
    """Empty the cells under a table column headed Title, where video titles are quoted as titles."""
    for i, cells, column in _title_cells(lines):
        cells[column] = ""
        lines[i] = "|" + "|".join(cells) + "|"


def load_titles(path: Path) -> set[str]:
    """Every video title in the Title column of the list of sources; none when the file is missing."""
    if not path.exists():
        return set()
    lines = _read(path).splitlines()
    return {cells[column].strip().replace("\\|", "|") for _, cells, column in _title_cells(lines)}


def _blank_cited_titles(lines: list[str], titles) -> None:
    """Empty the quoted title in a source line, when `titles` holds that exact title."""
    for i, line in enumerate(lines):
        cited = CITED_TITLE.match(line)
        if cited and cited.group("title") in titles:
            lines[i] = line[:cited.start("title")] + line[cited.end("title"):]


def _unescape_lines(text: str) -> str:
    """`text` with HTML entities decoded, line by line, so that no line number moves."""
    return "\n".join(" ".join(html.unescape(line).splitlines()) for line in text.splitlines())


def _html_texts(text: str) -> list[str]:
    """The page text without its tags, and the attribute values, each with every line where it was."""
    def drop(tag):
        gap = "" if INLINE_TAG.match(tag.group()) else " "
        return gap + "\n" * tag.group().count("\n")

    values, line, last = [], 0, 0
    for tag in HTML_TAG.finditer(text):
        for value in ATTRIBUTE_VALUE.finditer(tag.group()):
            at = tag.start() + value.start(1)
            number = line + text.count("\n", last, at)
            values.extend([""] * (number + 1 - len(values)))
            values[number] += " " + value.group(1)[1:-1].replace("\n", " ")
            line, last = number, at
    return [_unescape_lines(HTML_TAG.sub(drop, text)), _unescape_lines("\n".join(values))]


def _json_text(text: str) -> str:
    """The string values of a JSON file, each on the line it starts on; the raw text if it is not valid JSON."""
    try:
        json.loads(text)
    except ValueError:
        return text
    lines = []
    for number, line in enumerate(text.split("\n")):
        values = []
        for found in JSON_STRING.finditer(line):
            if not line[found.end():].lstrip().startswith(":"):  # a key is not a value
                values.append(" ".join(json.loads(found.group()).splitlines()))
        lines.append(" ".join(values))
    return "\n".join(lines)


def _published_texts(path: Path, titles=frozenset()) -> list[str]:
    """What is compared for one published file; each text keeps the file's line numbers."""
    text = _read(path)
    suffix = path.suffix.lower()
    if suffix == ".html":
        return _html_texts(text)
    if suffix == ".json":
        return [_json_text(text)]
    lines = text.splitlines()
    if suffix == ".md":
        _blank_front_matter(lines)
        _blank_title_cells(lines)
        _blank_cited_titles(lines, titles)
    return ["\n".join(lines)]


def _source_text(path: Path) -> str:
    if path.suffix.lower() == ".vtt":
        return vtt_text(path)
    return _read(path)


def _files(folder: Path, suffixes: set[str]) -> list[Path]:
    """Every file under `folder` with one of `suffixes`, following symlinks and never looping."""
    found, seen = [], set()
    for root, dirs, names in os.walk(folder, followlinks=True):
        real = os.path.realpath(root)
        if real in seen:
            dirs[:] = []
            continue
        seen.add(real)
        dirs[:] = sorted(name for name in dirs if name != ".git")
        found.extend(Path(root) / name for name in sorted(names)
                     if Path(name).suffix.lower() in suffixes and os.path.isfile(os.path.join(root, name)))
    return found


def _index(folders: list[Path], suffixes: set[str], label: str, index: dict[str, Path]) -> None:
    """Add every `RUN`-word run in the folders' files to `index`, keyed to the first file that holds it."""
    for folder in folders:
        if not folder.is_dir():
            raise UsageError(f"no such {label} folder: {folder}")
        words_read = 0
        for path in _files(folder, suffixes):
            words = normalise(_source_text(path))
            words_read += len(words)
            for _, shingle in _shingles(words, RUN):
                index.setdefault(shingle, path)
        if not words_read:
            raise UsageError(f"found no text in the {label} folder {folder} (reads {', '.join(sorted(suffixes))})")


def _published_files(targets: list[Path]) -> list[Path]:
    files = []
    for target in targets:
        if target.is_dir():
            files.extend(_files(target, PUBLISHED_SUFFIXES))
        elif target.is_file():
            files.append(target)
        else:
            raise UsageError(f"no such file or folder to check: {target}")
    if not files:
        raise UsageError("found no files to check in " + ", ".join(str(target) for target in targets))
    return files


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="check_overlap.py",
        description=f"Fail when published text shares {RUN} or more consecutive words with a private source.")
    parser.add_argument("--sources", action="append", required=True, type=Path, metavar="DIR",
                        help="folder of transcripts or saved answers (.vtt, .txt, .md); repeat for more")
    parser.add_argument("--checklist", required=True, type=Path, metavar="DIR",
                        help="folder of the checklist export (.md, .csv)")
    parser.add_argument("targets", nargs="+", type=Path, metavar="PATH",
                        help="published files, or folders searched for .md, .yml, .json, .cff and .html files")
    return parser


def main(argv: list[str]) -> int:
    try:
        args = _parser().parse_args(argv)
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2
    index: dict[str, Path] = {}
    try:
        terms = load_terms(TERMS_FILE)
        titles = load_titles(TITLES_FILE)
        _index(args.sources, SOURCE_SUFFIXES, "sources", index)
        _index([args.checklist], CHECKLIST_SUFFIXES, "checklist", index)
        published = _published_files(args.targets)
        hits = []
        for path in published:
            for text in _published_texts(path, titles):
                tokens = _tokens(text)
                words = [word for word, _ in tokens]
                for start, stop in _runs(words, index, RUN, _marked(words, terms)):
                    shared = " ".join(words[start:stop])
                    source = index[" ".join(words[start:start + RUN])]
                    hits.append(f"{path}:{tokens[start][1]}: {stop - start} shared words, also in {source}: {shared}")
    except UsageError as error:
        print(f"check_overlap: {error}", file=sys.stderr)
        return 2
    for hit in hits:
        print(hit)
    if hits:
        print(f"check_overlap: {len(hits)} hit(s); rewrite each passage in your own words", file=sys.stderr)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
