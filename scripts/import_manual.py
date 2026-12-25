"""Import the Actuate manual into the site.

    python scripts/import_manual.py <folder with NN-name.md>             into content/manual
    python scripts/import_manual.py <folder with NN-name.md> --preview   into .manual-preview

The import writes nothing and exits with 1 when the text holds something that must not be
public. With --preview it reports the same findings and writes the pages to .manual-preview,
which git ignores and the published site never reads.

Words that must not be public are listed in private-words.txt, one regular expression a line.
The file is not in the repository, since the repository is public. Without it nothing is
imported.

The manual's "Not verified here" notes say what was not tried while a chapter was written. They
are for its authors and are left out.
"""
import argparse
import ipaddress
import json
import re
import sys
import tomllib
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
CONTENT = SITE / "content" / "manual"
PREVIEW = SITE / ".manual-preview"
PARTS = SITE / "data" / "manual.toml"
WORDS = SITE / "private-words.txt"

# Example values the manual may use.
ALLOWED_IPS = {
    "192.168.125.1",  # the service port address of every ABB IRC5
    "192.168.1.50",   # an example camera
    "192.168.1.20",   # an example controller
}
DOCUMENTATION = ipaddress.ip_network("192.0.2.0/24")  # reserved for examples (RFC 5737)
ALLOWED_EMAILS = {"actuate@ajoshp.com"}  # the public contact address
ALLOWED_DRIVE_PATHS = ("c:/actuate", "c:/program files")

OWNER = "joshpolansky"
PUBLIC_OWNER = re.compile(
    rf"(?:https?://)?(?:www\.)?(?:{OWNER}\.github\.io|github\.com/{OWNER})(?![\w-])[^\s)>\]`\"']*", re.I)
PRIVATE_REPO = re.compile(rf"https?://(?:www\.)?github\.com/{OWNER}/actuate(?![\w-])[^\s)>\]`\"']*", re.I)

CHAPTER_FILE = re.compile(r"^(?:(\d\d)|(?:appendix-)?([A-Za-z]))-(.+)\.md$")
HOME_PATH = re.compile(r"(?:[A-Za-z]:)?[\\/]+(?:Users|home)[\\/]+[\w.-]+", re.I)
DRIVE_PATH = re.compile(r"(?<![A-Za-z])[A-Za-z]:[\\/]+(?:Program Files|[^\s\\/`\"'<>|)\]]*)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
IPV4 = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.]*\d)")
MENTION = re.compile(
    r"\b(?:docs|src|recipes)/[\w./-]+|\brepositor(?:y|ies)\b|\bfrom source\b"
    r"|\brelease (?:archive|package|download)s?\b", re.I)

FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.S)
IMAGE = re.compile(r"!\[([^\[\]]*)\]\(\s*<?([^()\s<>]+)>?(\s+\"[^\"]*\")?\s*\)")
LINK = re.compile(
    r"(?<!!)\[((?:[^\[\]]|!?\[[^\[\]]*\](?:\([^()]*\))?)*)\]\(\s*<?([^()\s<>]+)>?(\s+\"[^\"]*\")?\s*\)")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*\S+", re.M)
# A "Not verified here" note: a quote, or a paragraph that starts with the words in italics.
AUTHOR_NOTE = re.compile(
    r"^[ \t]*(?:>[ \t]*\*\*Not verified here\.\*\*.*(?:\n[ \t]*>.*)*|\*Not verified here:\*.*(?:\n[ \t]*\S.*)*)", re.M)
HTML_TAG = re.compile(r"</?[A-Za-z][\w-]*(?:\s[^<>]*)?/?>")


def mask_code(text):
    """The text with everything inside code replaced, character for character."""
    blank = lambda s: re.sub(r"[^\n]", "x", s)
    out, plain, fence = [], [], None

    def flush():
        out.append(CODE_SPAN.sub(lambda m: blank(m.group()), "".join(plain)))
        plain.clear()

    for line in text.splitlines(keepends=True):
        mark = FENCE.match(line)
        if fence is None and mark:
            flush()
            fence = mark.group(1)
            out.append(blank(line))
        elif fence is not None:
            out.append(blank(line))
            if mark and mark.group(1).startswith(fence) and not line.strip(" \t>`~\r\n"):
                fence = None
        else:
            plain.append(line)
    flush()
    return "".join(out)


def sub_outside_code(pattern, replace, text):
    """pattern.sub on the text outside code. Lines never move, so numbers stay right."""
    out, end = [], 0
    for m in pattern.finditer(mask_code(text)):
        new = replace(m, lambda n: text[m.start(n):m.end(n)] if m.start(n) >= 0 else "")
        out += [text[end:m.start()], new]
        end = m.end()
    return "".join(out) + text[end:]


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def private_in(text, words):
    """(what, matched text, position) of everything that must not be public."""
    homes = [(m.start(), m.end()) for m in HOME_PATH.finditer(text)]
    for start, end in homes:
        yield "a person's folder", text[start:end], start
    for m in DRIVE_PATH.finditer(text):
        path = re.sub(r"[\\/]+", "/", m.group()).lower()
        if any(start <= m.start() < end for start, end in homes):
            continue
        if not any(path == p or path.startswith(p + "/") for p in ALLOWED_DRIVE_PATHS):
            yield "a drive path", m.group(), m.start()
    for m in EMAIL.finditer(text):
        if m.group().lower() not in ALLOWED_EMAILS:
            yield "an e-mail address", m.group(), m.start()
    for m in IPV4.finditer(text):
        try:
            ip = ipaddress.ip_address(m.group())
        except ValueError:
            continue
        local = ip.is_loopback or ip.is_unspecified or ip in DOCUMENTATION
        if not ip.is_global and not local and m.group() not in ALLOWED_IPS:
            yield "a private address", m.group(), m.start()
    public = PUBLIC_OWNER.sub(lambda m: " " * len(m.group()), text)
    for m in re.finditer(OWNER, public, re.I):
        yield "a user name", m.group(), m.start()
    for word in words:
        for m in word.finditer(text):
            yield "a private word", m.group(), m.start()


def plain(markdown):
    text = LINK.sub(r"\1", IMAGE.sub("", markdown))
    return " ".join(re.sub(r"[*`]", "", text).split())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = argparse.ArgumentParser(description="Import the Actuate manual into the site.")
    args.add_argument("folder", type=Path, help="the folder with the chapters, NN-name.md")
    args.add_argument("--preview", action="store_true",
                      help="report private text instead of refusing, and write to .manual-preview")
    args = args.parse_args()
    source = args.folder.resolve()
    if not source.is_dir():
        sys.exit(f"No such folder: {source}")
    if not WORDS.is_file():
        sys.exit(f"{WORDS} is missing. It lists the words that must not be public, one regular "
                 "expression a line, and is not in the repository. Nothing was imported.")
    words = [re.compile(w.strip(), re.I) for w in WORDS.read_text("utf-8").splitlines()
             if w.strip() and not w.startswith("#")]
    if not words:
        sys.exit(f"{WORDS} lists no words. Nothing was imported.")

    chapters, slugs, skipped = {}, {}, []
    for path in sorted(source.glob("*.md")):
        m = CHAPTER_FILE.match(path.name)
        if not m:
            skipped.append(path.name)
            continue
        key, slug = str(int(m[1])) if m[1] else m[2].upper(), m[3].lower()
        if key in [k for k, _ in chapters.values()] or slug in slugs:
            sys.exit(f"{path.name}: another chapter has the number {key} or the name {slug}")
        chapters[path.name], slugs[slug] = (key, slug), path.name
    if not chapters:
        sys.exit(f"No chapters (NN-name.md) in {source}. Nothing was imported.")

    refused, dropped, waiting, mentions, notes, files = [], [], [], [], [], {}

    for name, (key, slug) in chapters.items():
        text = (source / name).read_text("utf-8-sig").replace("\r\n", "\n")
        text = AUTHOR_NOTE.sub(lambda m: "\n" * m.group().count("\n"), text)  # line numbers stay right
        for m in re.finditer("not verified here", text, re.I):
            refused.append((name, line_of(text, m.start()), "a note for the authors", m.group()))
        for what, found, pos in private_in(name, words):
            refused.append((name, 0, what, found))
        for what, found, pos in private_in(text, words):
            refused.append((name, line_of(text, pos), what, found))
        for m in MENTION.finditer(text):
            mentions.append((name, line_of(text, m.start()), m.group()))
        for m in re.finditer(r"\{\{[<%]", text):
            refused.append((name, line_of(text, m.start()), "a Hugo shortcode", m.group()))
        masked = mask_code(text)
        for m in HTML_TAG.finditer(masked):
            notes.append(f"{name}:{line_of(text, m.start())}: HTML tag outside code: {m.group()}")
        for m in REFERENCE.finditer(masked):
            refused.append((name, line_of(text, m.start()), "a reference link (write it inline)", m.group().strip()))

        def image(m, group):
            target, line = group(2), line_of(current, m.start())
            if re.match(r"https?://", target):
                return m.group()
            file = (source / target).resolve()
            if not file.is_relative_to(source / "images") or not file.is_file():
                refused.append((name, line, "a picture that is not in images/", target))
                return group(1)
            place = file.relative_to(source).as_posix()
            if place not in files:
                data = files[place] = file.read_bytes()
                for word in [*words, re.compile(OWNER, re.I)]:
                    if word.search(place) or word.search(data.decode("latin-1")):
                        refused.append((name, line, "a private word in a picture's name or data", place))
            return f"![{group(1)}](../{place}{group(3)})"

        def link(m, group):
            label, target, line = group(1), group(2), line_of(current, m.start())
            if PRIVATE_REPO.match(target):
                dropped.append((name, line, target))
                return label
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.I):
                return f"[{label}]({target}{group(3)})"
            file, _, anchor = target.partition("#")
            anchor = "#" + anchor if anchor else ""
            file = re.sub(r"^\./", "", file)
            if not file:
                return f"[{label}]({anchor}{group(3)})"
            if file in chapters:
                return f"[{label}](../{chapters[file][1]}/{anchor}{group(3)})"
            if file == "README.md":
                return f"[{label}](../{group(3)})"
            if CHAPTER_FILE.match(file):
                waiting.append((name, line, target))
            elif file.startswith("images/") and (source / file).is_file():
                notes.append(f"{name}:{line}: link to a picture dropped: {target}")
            else:
                dropped.append((name, line, target))
            return label

        def bare(m, group):
            dropped.append((name, line_of(current, m.start()), m.group().strip("<>")))
            return "`" + m.group().strip("<>") + "`"

        current = text
        current = sub_outside_code(IMAGE, image, current)
        current = sub_outside_code(LINK, link, current)
        current = sub_outside_code(re.compile(f"<{PRIVATE_REPO.pattern}>|{PRIVATE_REPO.pattern}", re.I), bare, current)

        head = re.match(r"\s*# +(?:(?:Appendix +)?(\d+|[A-Z])[.:] +)?(.+?) *#*\n", current)
        if not head:
            sys.exit(f"{name}: the first line is not a heading. Nothing was imported.")
        if head[1] and head[1] != key:
            notes.append(f"{name}: the heading says {head[1]}")
        body = current[head.end():].strip("\n") + "\n"
        first = next((p for p in body.split("\n\n") if re.match(r"[A-Za-z*`]", p)), "")
        first = plain(first)
        if len(first) > 160:
            first = first[:157].rsplit(" ", 1)[0].rstrip(",;:") + "..."
        front = {"title": plain(head[2]), "description": first, "chapter": key,
                 "weight": int(key) if key.isdigit() else 1000 + ord(key)}
        files[slug + ".md"] = ("---\n" + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n"
                               for k, v in front.items()) + "---\n\n" + body).encode("utf-8")

    parts = tomllib.loads(PARTS.read_text("utf-8"))["parts"]
    placed = {str(c) for part in parts for c in part["chapters"]}
    for name, (key, _) in chapters.items():
        if key not in placed:
            notes.append(f"{name}: in no part of data/manual.toml; listed under Other Chapters")

    def show(title, rows):
        if rows:
            print(f"\n{title}")
            for name, line, *rest in sorted(rows, key=lambda r: (r[0], r[1])):
                print(f"  {source / name}:{line}: {': '.join(rest)}")

    show("Links to files of the private repository, kept as text:", dropped)
    show("Links to chapters that do not exist yet, kept as text:", waiting)
    show("Mentions of the repository, its files or its releases:", mentions)
    if notes:
        print("\nNotes:", *notes, sep="\n  ")
    if skipped:
        print("\nNot imported: " + ", ".join(skipped))
    show("MUST NOT BE PUBLIC:", refused)

    if refused and not args.preview:
        sys.exit(f"\nRefused: {len(refused)} finding(s) above. Nothing was imported.")

    out = PREVIEW if args.preview else CONTENT
    if args.preview:
        files["_index.md"] = (CONTENT / "_index.md").read_bytes()
    out.mkdir(exist_ok=True)
    written = removed = 0
    for old in sorted(out.rglob("*"), reverse=True):
        place = old.relative_to(out).as_posix()
        if old.is_dir():
            if not any(old.iterdir()):
                old.rmdir()
        elif place not in files and place != "_index.md":
            old.unlink()
            removed += 1
    for place, data in files.items():
        file = out / place
        if not file.is_file() or file.read_bytes() != data:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(data)
            written += 1
    print(f"\n{len(chapters)} chapters in {out}: {written} files written, {removed} removed.")
    if args.preview:
        print("Preview only. Show it with: hugo server --config config.toml,manual-preview.toml")


if __name__ == "__main__":
    main()
