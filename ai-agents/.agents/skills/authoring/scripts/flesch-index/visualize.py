"""Plot Flesch Reading Ease against word count in a standalone HTML report."""

import argparse
import json
import math
from dataclasses import dataclass
from html import escape
from pathlib import Path

import plotly.graph_objects as go

STATUS_MESSAGES = {
    "no_prose": "No prose to measure",
    "language_unknown": "Language could not be determined",
    "no_syllables": "No syllables could be counted",
}


@dataclass(frozen=True)
class ScorePoint:
    """Represent one scored document in the plot."""

    path: str
    language: str
    score: float
    words: int


def _parse_row(line: str) -> ScorePoint | tuple[str, str]:
    """Return one plot point or a path and reason for an omitted score."""
    row = json.loads(line)

    if not isinstance(row, dict) or not isinstance(row.get("path"), str):
        raise TypeError("expected an object with a string path")

    status = row.get("status")
    score = row.get("score")

    if isinstance(status, str) and status in STATUS_MESSAGES and score is None:
        return row["path"], STATUS_MESSAGES[status]

    language = row.get("language")
    words = row.get("words")

    if (
        status != "ok"
        or language not in ("ru", "en")
        or type(score) not in (int, float)
        or not math.isfinite(score)
        or type(words) is not int
        or words < 1
    ):
        raise ValueError(
            "expected a scored Russian or English document, or a skip status"
        )

    return ScorePoint(row["path"], language, score, words)


def _read_scores(path: Path) -> tuple[list[ScorePoint], list[tuple[str, str]]]:
    """Read scores and explain omissions using the analyzer's JSONL."""
    points = []
    skipped = []

    with path.open(encoding="utf-8-sig") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue

            try:
                row = _parse_row(line)
            except (TypeError, ValueError, OverflowError) as error:
                raise ValueError(f"{path}, line {line_number}: {error}") from error

            if isinstance(row, ScorePoint):
                points.append(row)
            else:
                skipped.append(row)

    if not points and not skipped:
        raise ValueError(f"{path} contains no JSONL records")

    return points, skipped


def _chart(points: list[ScorePoint]) -> str:
    """Render the scatter plot and embed the JavaScript needed to open it offline."""
    if not points:
        return "<p>No documents have a score.</p>"

    figure = go.Figure()

    for language, label in (("ru", "Russian"), ("en", "English")):
        documents = [point for point in points if point.language == language]

        if not documents:
            continue

        figure.add_scatter(
            name=label,
            mode="markers",
            x=[document.words for document in documents],
            y=[document.score for document in documents],
            text=[escape(document.path) for document in documents],
            hovertemplate="%{text}<br>Words: %{x}<br>Flesch Reading Ease: %{y:.2f}<extra></extra>",
        )

    figure.update_layout(
        xaxis_title="Words",
        yaxis_title="Flesch Reading Ease",
        margin={"l": 70, "r": 30, "t": 25, "b": 60},
    )

    return figure.to_html(
        full_html=False, include_plotlyjs=True, config={"displaylogo": False}
    )


def _render(points: list[ScorePoint], skipped: list[tuple[str, str]]) -> str:
    """Return a self-contained HTML document with a chart and any skip reasons."""
    chart = _chart(points)
    skipped_section = ""

    if skipped:
        items = "\n".join(
            f"<li>{escape(path)}: {escape(reason)}</li>" for path, reason in skipped
        )
        skipped_section = f"<h2>Documents without a score</h2>\n<ul>\n{items}\n</ul>"

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Flesch Reading Ease</title>
  <style>
    body {{ font: 1rem/1.5 system-ui, sans-serif; max-width: 70rem; margin: 2rem auto; padding: 0 1rem; }}
    li {{ overflow-wrap: anywhere; }}
  </style>
</head>
<body>
  <h1>Flesch Reading Ease</h1>
  <p>The formulas for Russian and English use different coefficients. Compare scores within the same language.
  Treat scores for short samples as rough estimates.</p>
  {chart}
  {skipped_section}
</body>
</html>
"""


def main() -> None:
    """Read JSONL and write the HTML report to the selected path."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSONL file produced by analyze.py")
    parser.add_argument("--output", type=Path, required=True, help="HTML report file")
    args = parser.parse_args()

    try:
        if args.output.exists() and args.output.samefile(args.source):
            raise ValueError("the JSONL input and HTML output must be separate files")

        points, skipped = _read_scores(args.source)
        args.output.write_text(_render(points, skipped), encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
