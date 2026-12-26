#!/usr/bin/env python3
"""Check an Obsidian vault against the rules in its CLAUDE.md.

Read-only: it reports problems and never changes a file.

    python tools/vault_lint.py vault
    python tools/vault_lint.py path/to/vault --rules my-rules.json --json

Exit code: 0 no errors, 1 errors found, 2 wrong use.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import yaml

FRONTMATTER = re.compile(r"\A---\n(.*?)\n---(?:\n|\Z)", re.S)
CODE = re.compile(r"```.*?```|~~~.*?~~~|`[^`\n]*`", re.S)
LINK = re.compile(r"!?\[\[([^\[\]]+)\]\]")
LOG_LINE = re.compile(r"(\d{4}-\d{2}-\d{2}) \S.*")
IN_FOLDER = re.compile(r"""file\.inFolder\(\s*(["'])(.+?)\1\s*\)""")
CONFLICT = re.compile(r"^(<{7} |>{7} )", re.M)
SECRETS = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "API key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
}
# Only a warning: saved articles often hold example keys. "?token=" in a web address is skipped.
MAYBE_SECRET = re.compile(r"(?i)(?<![?&])\b(?:password|api[_ -]?key|secret|token)\s*[:=]\s*[^\s|{<`]{8,}")


@dataclass(frozen=True)
class Problem:
    level: str  # "error" or "warning"
    check: str
    path: str
    message: str


def nfc(text: str) -> str:
    """macOS and Linux can store the same accented name in two ways."""
    return unicodedata.normalize("NFC", text)


def is_iso_date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def starts_with_emoji(name: str) -> bool:
    # Keycap emoji such as 1️⃣ start with a digit and hold U+20E3.
    return unicodedata.category(name[0]) in {"So", "Sk"} or "\u20e3" in name[:3]


def split_note(text: str) -> tuple[dict | None, str]:
    """Return (frontmatter, body). Frontmatter is None when missing or broken."""
    match = FRONTMATTER.match(text)
    if not match:
        return None, text
    try:
        # BaseLoader keeps every value as text, so dates stay as written.
        data = yaml.load(match.group(1), Loader=yaml.BaseLoader)
    except yaml.YAMLError:
        return None, text[match.end():]
    return (data if isinstance(data, dict) else None), text[match.end():]


def link_target(raw: str) -> str:
    """'Note#Heading|Label' becomes 'Note'. In tables the pipe is escaped."""
    return nfc(re.split(r"[#|]", raw.replace("\\|", "|"), maxsplit=1)[0].strip())


class Vault:
    def __init__(self, root: Path, rules: dict):
        self.root = root
        self.rules = rules
        self.problems: list[Problem] = []
        self.files = sorted(
            p for p in root.rglob("*")
            if p.is_file() and not any(part.startswith(".") for part in p.relative_to(root).parts)
        )
        self.notes = [
            p for p in self.files
            if p.suffix == ".md" and self.rel(p) not in rules["ignore_files"]
        ]
        self.known = set()
        for path in self.files:
            rel = self.rel(path)
            self.known |= {rel, nfc(path.name)}
            if path.suffix == ".md":
                self.known |= {rel[:-3], nfc(path.stem)}

    def rel(self, path: Path) -> str:
        return nfc(path.relative_to(self.root).as_posix())

    def add(self, level: str, check: str, path: str, message: str) -> None:
        self.problems.append(Problem(level, check, path, message))

    def run(self) -> list[Problem]:
        for path in self.notes:
            text = path.read_text(encoding="utf-8")
            self.check_frontmatter(path, text)
            if self.rel(path) != self.rules["log"]:  # old names in the log are history
                self.check_links(path, text)
        for path in self.files:
            self.check_file(path)
        self.check_names()
        self.check_index()
        self.check_log()
        self.check_bases()
        return sorted(self.problems, key=lambda p: (p.level, p.check, p.path, p.message))

    def check_frontmatter(self, path: Path, text: str) -> None:
        rel = self.rel(path)
        data, _ = split_note(text)
        if data is None:
            self.add("error", "frontmatter", rel, "missing or not valid YAML")
            return
        for field in self.rules["required_fields"]:
            if not data.get(field):
                self.add("error", "frontmatter", rel, f"field '{field}' is missing or empty")
        for field, allowed in (("type", self.rules["types"]), ("status", self.rules["statuses"])):
            value = data.get(field)
            if value and value not in allowed:
                self.add("error", "frontmatter", rel, f"{field} '{value}' is not allowed")
        title = data.get("title")
        if isinstance(title, str) and title and nfc(title) != nfc(path.stem):
            self.add("error", "frontmatter", rel, f"title '{title}' is not the file name")
        created = data.get("created")
        if created and not (isinstance(created, str) and is_iso_date(created)):
            self.add("error", "frontmatter", rel, f"created '{created}' is not a YYYY-MM-DD date")

    def check_links(self, path: Path, text: str) -> None:
        for raw in LINK.findall(CODE.sub("", text)):
            target = link_target(raw)
            if target and target not in self.known:
                self.add("error", "links", self.rel(path), f"[[{target}]] does not exist")

    def check_file(self, path: Path) -> None:
        size = path.stat().st_size / 1_000_000
        if size > self.rules["max_file_mb"]:
            self.add("warning", "size", self.rel(path), f"{size:.1f} MB")
        if path.suffix not in {".md", ".base", ".json", ".canvas", ".txt"}:
            return
        text = path.read_text(encoding="utf-8", errors="replace")
        for kind, pattern in SECRETS.items():
            if pattern.search(text):  # never print the value itself
                self.add("error", "secrets", self.rel(path), f"looks like a {kind}")
        if MAYBE_SECRET.search(text):
            self.add("warning", "secrets", self.rel(path), "may hold a password or key, check by hand")
        if CONFLICT.search(text):
            self.add("error", "conflict", self.rel(path), "Git merge marker inside the file")

    def check_names(self) -> None:
        plain = set(self.rules["plain_name_folders"])
        names = {self.rel(p) for p in self.notes}
        for path in self.files:
            for parent in path.relative_to(self.root).parents:
                if parent != Path("."):
                    names.add(nfc(parent.as_posix()))
        for rel in sorted(names):
            parts = rel.split("/")
            if not plain & set(parts) and not starts_with_emoji(parts[-1]):
                self.add("error", "names", rel, "name does not start with an emoji")

    def check_index(self) -> None:
        index = self.root / self.rules["index"]
        if not index.is_file():
            self.add("error", "index", self.rules["index"], "file is missing")
            return
        _, body = split_note(index.read_text(encoding="utf-8"))
        listed = {link_target(raw) for raw in LINK.findall(body)}
        for folder in self.rules["indexed_folders"]:
            for path in self.notes:
                rel = self.rel(path)
                if rel.startswith(nfc(folder) + "/") and not {nfc(path.stem), rel[:-3]} & listed:
                    self.add("error", "index", rel, "note is not listed in the index")

    def check_log(self) -> None:
        rel = self.rules["log"]
        log = self.root / rel
        if not log.is_file():
            self.add("error", "log", rel, "file is missing")
            return
        _, body = split_note(log.read_text(encoding="utf-8"))
        previous = ""
        for line in filter(None, map(str.strip, body.splitlines())):
            match = LOG_LINE.fullmatch(line)
            if not match or not is_iso_date(match.group(1)):
                self.add("error", "log", rel, f"line is not 'YYYY-MM-DD what was done': {line[:50]}")
                continue
            if match.group(1) < previous:
                self.add("error", "log", rel, f"date goes backwards at {match.group(1)}")
            previous = match.group(1)

    def check_bases(self) -> None:
        for path in self.files:
            if path.suffix != ".base":
                continue
            text = path.read_text(encoding="utf-8")
            try:
                yaml.safe_load(text)
            except yaml.YAMLError:
                self.add("error", "bases", self.rel(path), "not valid YAML")
                continue
            for _, folder in IN_FOLDER.findall(text):
                if not (self.root / folder).is_dir():
                    self.add("error", "bases", self.rel(path), f"filters on missing folder '{folder}'")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check an Obsidian vault. Changes nothing.")
    parser.add_argument("vault", type=Path)
    parser.add_argument("--rules", type=Path, default=Path(__file__).with_name("rules.json"))
    parser.add_argument("--json", action="store_true", help="print the problems as JSON")
    args = parser.parse_args(argv)
    if not args.vault.is_dir():
        parser.error(f"{args.vault} is not a folder")

    vault = Vault(args.vault, json.loads(args.rules.read_text(encoding="utf-8")))
    problems = vault.run()
    errors = sum(p.level == "error" for p in problems)
    if args.json:
        print(json.dumps([asdict(p) for p in problems], ensure_ascii=False, indent=2))
    else:
        for p in problems:
            print(f"{p.level:7}  {p.check:11}  {p.path}: {p.message}")
        print(f"{len(vault.notes)} notes checked: {errors} errors, {len(problems) - errors} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
