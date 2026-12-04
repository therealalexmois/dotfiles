"""Measure Flesch Reading Ease for UTF-8 Markdown and plain text documents."""

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from itertools import pairwise
from pathlib import Path
from typing import Literal

from markdown_it import MarkdownIt
from markdown_it.token import Token
from nltk import data as nltk_data
from textstat import textstat

Language = Literal["ru", "en"]
LanguageOption = Literal["auto", "ru", "en"]
LANGUAGES = ("auto", "ru", "en")
MARKDOWN_SUFFIXES = {".md", ".markdown"}
DOCUMENT_SUFFIXES = MARKDOWN_SUFFIXES | {".txt"}
MARKDOWN = MarkdownIt("commonmark").enable(["table", "strikethrough"])
FRONT_MATTER = re.compile(
    r"\A---[ \t]*\n.*?^(?:---|\.\.\.)[ \t]*(?:\n|\Z)", re.DOTALL | re.MULTILINE
)
URL = re.compile(r"\b(?:[a-z][a-z0-9+.-]*://|www\.|mailto:)[^\s<>]+", re.IGNORECASE)
INLINE_TERM = re.compile(r"[\w-]+(?: +[\w-]+)*")


@dataclass(frozen=True)
class ReadingEase:
    """Represent the result for one path in a JSONL report.

    Language and measurements are populated when the document has a score.
    """

    path: str
    status: Literal["ok", "no_prose", "language_unknown", "no_syllables"]
    language: Language | None = None
    score: float | None = None
    words: int | None = None
    sentences: int | None = None
    syllables: int | None = None


def _inline_prose(tokens: list[Token]) -> str:
    """Keep the rendered words of one paragraph, including simple inline terms."""
    parts = []
    in_autolink = False

    for token in tokens:
        if token.type == "link_open":
            in_autolink = token.markup == "autolink"
        elif token.type == "link_close":
            in_autolink = False
        elif token.type == "text" and not in_autolink:
            parts.append(token.content)
        elif token.type == "code_inline":
            parts.append(token.content if INLINE_TERM.fullmatch(token.content) else " ")
        elif token.type in {"softbreak", "hardbreak"}:
            parts.append(" ")

    return "".join(parts)


def _clean_prose(source: str, *, is_markdown: bool) -> str:
    """Extract prose paragraphs and remove URL text while keeping sentence punctuation."""
    if is_markdown:
        tokens = MARKDOWN.parse(FRONT_MATTER.sub("", source, count=1))
        paragraphs = []

        for marker, token in pairwise(tokens):
            if marker.type == "paragraph_open" and token.children:
                paragraphs.append(_inline_prose(token.children))

        source = "\n\n".join(paragraphs)

    def ending(match: re.Match[str]) -> str:
        url = match.group()
        return " " + url[len(url.rstrip(".,;:!?)]}\"'")) :]

    return " ".join(URL.sub(ending, source).split())


def _detect_language(text: str) -> Language | None:
    """Choose the language by the more common of the Russian and English alphabets."""
    russian_letters = len(re.findall(r"[А-Яа-яЁё]", text))
    english_letters = len(re.findall(r"[A-Za-z]", text))

    if russian_letters == english_letters:
        return None

    return "ru" if russian_letters > english_letters else "en"


def _require_english_dictionary() -> None:
    """Report a missing corpus before textstat can start its implicit download."""
    try:
        nltk_data.find("corpora/cmudict")
    except LookupError as error:
        raise ValueError(
            "English analysis requires NLTK's cmudict corpus. "
            "Install it explicitly with python -m nltk.downloader cmudict "
            "or set NLTK_DATA to the installed corpus directory."
        ) from error


def _measure(path: Path, label: str, language_option: LanguageOption) -> ReadingEase:
    """Read one document and measure it with the chosen language variant."""
    source = path.read_text(encoding="utf-8-sig")
    prose = _clean_prose(source, is_markdown=path.suffix.lower() in MARKDOWN_SUFFIXES)

    if not any(character.isalpha() for character in prose):
        return ReadingEase(label, "no_prose")

    language = _detect_language(prose) if language_option == "auto" else language_option

    if language is None:
        return ReadingEase(label, "language_unknown")

    if language == "en":
        _require_english_dictionary()

    textstat.set_lang({"ru": "ru_RU", "en": "en_US"}[language])
    words = textstat.lexicon_count(prose)
    sentences = textstat.sentence_count(prose)
    syllables = textstat.syllable_count(prose)

    if not syllables:
        return ReadingEase(
            label,
            "no_syllables",
            language,
            words=words,
            sentences=sentences,
            syllables=syllables,
        )

    score = textstat.flesch_reading_ease(prose)
    return ReadingEase(label, "ok", language, score, words, sentences, syllables)


def _documents(source: Path) -> tuple[Path, list[Path]]:
    """List the supported files and select the base for relative JSONL paths."""
    if source.is_file() and source.suffix.lower() in DOCUMENT_SUFFIXES:
        return source.parent, [source]

    if not source.is_dir():
        raise ValueError(
            f"{source} must be a Markdown file, a .txt file, or a directory"
        )

    def fail_on_scan_error(error: OSError) -> None:
        raise error

    documents = []

    for folder, _, names in os.walk(source, onerror=fail_on_scan_error):
        for name in names:
            path = Path(folder) / name

            if (
                path.suffix.lower() in DOCUMENT_SUFFIXES
                and not path.is_symlink()
                and path.is_file()
            ):
                documents.append(path)

    if not documents:
        raise ValueError(f"no Markdown or .txt documents found in {source}")

    return source, sorted(documents)


def main() -> None:
    """Write JSONL to stdout or the selected file after all documents have been read."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source",
        type=Path,
        help="Markdown or text file, or a directory to scan recursively",
    )
    parser.add_argument(
        "--language",
        choices=LANGUAGES,
        default="auto",
        help="formula variant (default: auto)",
    )
    parser.add_argument("--output", type=Path, help="JSONL file (default: stdout)")
    args = parser.parse_args()

    try:
        root, documents = _documents(args.source)

        if (
            args.output is not None
            and args.output.exists()
            and any(args.output.samefile(path) for path in documents)
        ):
            raise ValueError(
                "the JSONL output must be separate from the analyzed documents"
            )

        rows = []

        for path in documents:
            try:
                result = _measure(
                    path, path.relative_to(root).as_posix(), args.language
                )
            except (UnicodeError, ValueError, LookupError) as error:
                raise ValueError(f"{path}: {error}") from error

            rows.append(json.dumps(asdict(result), ensure_ascii=False))

        report = "\n".join(rows) + "\n"

        if args.output is None:
            sys.stdout.write(report)
        else:
            args.output.write_text(report, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
