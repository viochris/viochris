"""Auto-format Featured Projects tables in README.md.

Rules:
- Categories with <= 5 projects: render all rows directly (no collapse).
- Categories with > 5 projects: render the top 5 rows directly, and wrap
  remaining rows inside a collapsible <details> block.
- Automatically updates the <N>_Projects count in each category badge.
"""

from __future__ import annotations

import re
from pathlib import Path

README_PATH = Path(__file__).resolve().parent.parent / "README.md"
START_MARKER = "<!-- PROJECTS:START -->"
END_MARKER = "<!-- PROJECTS:END -->"
TABLE_HEADER = (
    "| Project Name | Domain | Key Tech | Description |\n"
    "| :--- | :---: | :---: | :--- |"
)
TOP_N = 5


def strip_leading_emoji(heading: str) -> str:
    """Return heading text without leading '#### <emoji> ' prefix."""
    text = heading.removeprefix("#### ").strip()
    parts = text.split(" ", 1)
    if len(parts) == 2 and not parts[0].isascii():
        return parts[1].strip()
    return text


def format_category(block: str) -> str:
    """Format a single '#### ...' project category block."""
    lines = block.strip().splitlines()
    heading = lines[0]
    category_name = strip_leading_emoji(heading)

    subtitle_lines: list[str] = []
    badge_line = ""
    rows: list[str] = []
    disclaimers: list[str] = []

    for line in lines[1:]:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("![Projects]("):
            badge_line = stripped
        elif stripped.startswith("| **["):
            rows.append(stripped)
        elif stripped.startswith(">"):
            disclaimers.append(stripped)
        elif stripped.startswith("*") and not badge_line and not rows:
            subtitle_lines.append(stripped)

    if badge_line:
        badge_line = re.sub(
            r"/\d+_Projects-", f"/{len(rows)}_Projects-", badge_line
        )

    parts: list[str] = [heading]
    if subtitle_lines:
        parts.append("\n".join(subtitle_lines))
    if badge_line:
        parts.append("")
        parts.append(badge_line)

    parts.append("")
    if len(rows) <= TOP_N:
        parts.append(TABLE_HEADER)
        parts.extend(rows)
    else:
        top_rows = rows[:TOP_N]
        more_rows = rows[TOP_N:]
        parts.append(TABLE_HEADER)
        parts.extend(top_rows)
        parts.append("")
        parts.append("<details>")
        parts.append(
            f"<summary><strong>📂 Show {len(more_rows)} more {category_name} "
            f"({len(rows)} total)</strong></summary>"
        )
        parts.append("")
        parts.append(TABLE_HEADER)
        parts.extend(more_rows)
        parts.append("")
        parts.append("</details>")

    if disclaimers:
        parts.append("")
        parts.extend(disclaimers)

    return "\n".join(parts)


def format_readme(content: str) -> str:
    """Format all project categories between START_MARKER and END_MARKER."""
    start_idx = content.index(START_MARKER) + len(START_MARKER)
    end_idx = content.index(END_MARKER)

    section = content[start_idx:end_idx]
    categories = re.split(r"(?=^#### )", section.strip(), flags=re.MULTILINE)
    formatted_categories = [
        format_category(cat) for cat in categories if cat.strip()
    ]

    new_section = "\n\n" + "\n\n".join(formatted_categories) + "\n\n"
    return content[:start_idx] + new_section + content[end_idx:]


def main() -> None:
    original = README_PATH.read_text(encoding="utf-8")
    updated = format_readme(original)
    if updated != original:
        README_PATH.write_text(updated, encoding="utf-8", newline="\n")
        print("Updated README.md project sections.")
    else:
        print("README.md project sections already formatted.")


if __name__ == "__main__":
    main()
