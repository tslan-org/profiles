#!/usr/bin/env python3
"""Check the requirement IDs in the profiles' Conformance sections.

Every requirement in a Conformance section must carry an ID made of the
profile's prefix and a number, such as CORE-04. Within a profile, every ID
uses the same prefix and no ID appears twice. No two profiles share a
prefix. A table row with an empty ID cell must be a role heading, its
requirement cell in bold. The table's columns are ID, Requirement, Status
and Reference, and each requirement's status is M, O or R.

Run from the repository root, or pass the root as the only argument.
Exits 1 and lists each problem if any is found.
"""

import re
import sys
from pathlib import Path

CONFORMANCE_HEADING = re.compile(r"^## \d+\. Conformance\s*$")
REQUIREMENT_ID = re.compile(r"^(?P<prefix>[A-Z]+)-(?P<number>\d{2,})$")
LIST_ITEM_ID = re.compile(r"^- (?P<id>[A-Z]+-\d{2,}): \S")
TABLE_SEPARATOR = re.compile(r"^\|[-:| ]+\|$")
TABLE_COLUMNS = ["ID", "Requirement", "Status", "Reference"]
STATUSES = {"M", "O", "R"}


def conformance_lines(lines):
    """Yield (line_number, line) for each line of the Conformance section."""
    in_section = False
    for line_number, line in enumerate(lines, start=1):
        if CONFORMANCE_HEADING.match(line):
            in_section = True
            continue
        if in_section and line.startswith("## "):
            return
        if in_section:
            yield line_number, line


def split_cells(row):
    """Split a Markdown table row into stripped cells, honoring escaped pipes."""
    inner = row.strip()[1:-1]
    cells = re.split(r"(?<!\\)\|", inner)
    return [cell.strip() for cell in cells]


def check_profile(path, problems):
    """Return the IDs found in one profile, adding any problems to the list."""
    found_ids = []
    lines = path.read_text(encoding="utf-8").split("\n")
    header_seen = False
    for line_number, line in conformance_lines(lines):
        location = f"{path.name}:{line_number}"
        if line.startswith("|"):
            if TABLE_SEPARATOR.match(line):
                continue
            cells = split_cells(line)
            if not header_seen:
                header_seen = True
                if cells != TABLE_COLUMNS:
                    problems.append(f"{location}: the table's columns must be {', '.join(TABLE_COLUMNS)}")
                continue
            if len(cells) != len(TABLE_COLUMNS):
                problems.append(f"{location}: row must have {len(TABLE_COLUMNS)} cells")
                continue
            requirement_id, requirement = cells[0], cells[1] if len(cells) > 1 else ""
            if not requirement_id:
                if not (requirement.startswith("**") and requirement.endswith("**")):
                    problems.append(f"{location}: requirement has no ID")
                continue
            if not REQUIREMENT_ID.match(requirement_id):
                problems.append(f"{location}: malformed ID {requirement_id!r}")
                continue
            if cells[2] not in STATUSES:
                problems.append(f"{location}: {requirement_id} has status {cells[2]!r}, not M, O or R")
            found_ids.append((requirement_id, location))
        elif line.startswith("- "):
            match = LIST_ITEM_ID.match(line)
            if not match:
                problems.append(f"{location}: requirement has no ID")
                continue
            found_ids.append((match.group("id"), location))
        elif re.match(r"^\d+\. ", line):
            problems.append(f"{location}: numbered requirement has no ID")
        else:
            header_seen = False
    return found_ids


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    problems = []
    profile_by_prefix = {}
    for path in sorted(root.glob("*.md")):
        if path.name == "README.md":
            continue
        found_ids = check_profile(path, problems)
        if not found_ids:
            continue
        prefixes = {REQUIREMENT_ID.match(requirement_id).group("prefix") for requirement_id, _ in found_ids}
        if len(prefixes) > 1:
            problems.append(f"{path.name}: more than one ID prefix: {', '.join(sorted(prefixes))}")
        for prefix in prefixes:
            other_profile = profile_by_prefix.setdefault(prefix, path.name)
            if other_profile != path.name:
                problems.append(f"{path.name}: prefix {prefix} is already used by {other_profile}")
        first_location_by_id = {}
        for requirement_id, location in found_ids:
            if requirement_id in first_location_by_id:
                problems.append(f"{location}: {requirement_id} is already used at {first_location_by_id[requirement_id]}")
            else:
                first_location_by_id[requirement_id] = location
        print(f"{path.name}: {len(found_ids)} requirements")
    for problem in problems:
        print(problem, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
