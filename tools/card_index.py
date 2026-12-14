"""Build the critical thinking guide tables from the cards"""

import argparse
import json
import re
import sys
from pathlib import Path


REFERENCES = Path(__file__).resolve().parents[1] / "skills" / "critical-thinking" / "references"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
METADATA = re.compile(r"<!-- card-index: (.+) -->")
MARKER = re.compile(r"^<!-- card-index: generated -->$", re.MULTILINE)
TABLE = "| Observation | Read |\n|---|---|\n"


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate metadata key: {key}")
        fields[key] = value
    return fields


def table_text(value):
    return (
        isinstance(value, str) and value and value.strip() == value
        and all(char.isprintable() for char in value)
        and not any(token in value for token in ("|", "<!--", "-->"))
    )


def card_entry(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    title = lines[0].removeprefix("# ") if lines and lines[0].startswith("# ") else ""
    if not table_text(title) or any(char in title for char in "[]\\"):
        raise ValueError(f"{path}: expected a level-one title for the guide table")
    blocks = [line for line in lines if line.startswith("<!-- card-index:")]
    match = METADATA.fullmatch(blocks[0]) if len(blocks) == 1 else None
    if match is None:
        raise ValueError(f"{path}: expected one card-index metadata line")
    try:
        fields = json.loads(match[1], object_pairs_hook=unique_fields)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc
    if not isinstance(fields, dict) or fields.keys() != {"observation", "order"}:
        raise ValueError(f"{path}: metadata must contain observation and order")
    observation, order = fields["observation"], fields["order"]
    if not table_text(observation):
        raise ValueError(f"{path}: observation must fit one guide table cell")
    if type(order) is not int or order < 1:
        raise ValueError(f"{path}: order must be a positive integer")
    return title, observation, order


def guide_updates(references):
    guides = {}
    rows = {}
    for path in sorted(references.glob("guide-*.md")):
        topic = path.stem.removeprefix("guide-")
        if not SLUG.fullmatch(topic):
            raise ValueError(f"{path}: invalid guide ID")
        guides[topic] = path
        rows[topic] = {}
    if not guides:
        raise ValueError(f"{references}: no guides found")

    ids = {}
    for path in sorted(references.rglob("*.md")):
        if path in guides.values():
            continue
        relative = path.relative_to(references)
        if len(relative.parts) != 2 or relative.parts[0] not in guides:
            raise ValueError(f"{relative}: expected a card in a directory with a guide")
        if not SLUG.fullmatch(path.stem):
            raise ValueError(f"{relative}: invalid card ID")
        if path.stem in ids:
            raise ValueError(f"{relative}: duplicate card ID; also in {ids[path.stem]}")
        ids[path.stem] = relative
        title, observation, order = card_entry(path)
        group = rows[relative.parts[0]]
        if order in group:
            raise ValueError(f"{relative}: duplicate order {order}; also in {group[order][0]}")
        group[order] = relative, f"| {observation} | [{title}]({relative.as_posix()}) |\n"

    for topic, path in guides.items():
        if not rows[topic]:
            raise ValueError(f"{path}: no cards for this guide")
        content = path.read_bytes().decode("utf-8")
        markers = list(MARKER.finditer(content))
        if len(markers) != 1:
            raise ValueError(f"{path}: expected one generated marker")
        table = TABLE + "".join(row for _, row in (rows[topic][key] for key in sorted(rows[topic])))
        expected = content[:markers[0].end()] + "\n\n" + table
        if content != expected:
            yield path, expected


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            'Put each card in the topic directory of its guide. '
            'Start the card with a level-one title. '
            'Add a line of the form <!-- card-index: {"observation": "Text", "order": 10} -->. '
            'Give each card a unique order in its topic. '
            'Keep guide text above the <!-- card-index: generated --> line.'
        ),
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="report stale guide tables without a write")
    mode.add_argument("--write", action="store_true", help="replace stale guide tables")
    args = parser.parse_args()
    try:
        updates = list(guide_updates(REFERENCES))
        if args.check:
            for path, _ in updates:
                print(f"card index: {path.name} is stale; run python3 tools/card_index.py --write", file=sys.stderr)
            if updates:
                return 1
        else:
            for path, expected in updates:
                path.write_bytes(expected.encode("utf-8"))
    except (OSError, ValueError) as exc:
        print(f"card index: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
