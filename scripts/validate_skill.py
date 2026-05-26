#!/usr/bin/env python3
"""
Validate-skill script for kz-english-coach

This script validates the Skill itself (structure, frontmatter, semantic markup, etc.),
NOT the Skill's output or artifacts. It provides deterministic checks that complement
SKILL.md instructions.
"""

import argparse
import py_compile
import re
import sys
from pathlib import Path


def _read_text(path: Path):
    return path.read_text(encoding="utf-8")


def _extract_frontmatter(markdown: str):
    match = re.match(r"\A---\s*\n([\s\S]*?)\n---\s*\n", markdown)
    if not match:
        return None
    return match.group(1)


def _has_required_frontmatter(frontmatter: str):
    required_keys = ["name:", "description:"]
    return all(key in frontmatter for key in required_keys)


def _has_project_version(frontmatter: str):
    return "version:" in frontmatter


def verify(skill_dir: Path):
    errors = []

    skill_md = skill_dir / "SKILL.md"
    save_notes = skill_dir / "scripts" / "save_notes.py"
    storage_guide = skill_dir / "references" / "storage-guide.md"
    if not skill_md.exists():
        errors.append("Missing SKILL.md: " + str(skill_md))
    else:
        try:
            content = _read_text(skill_md)
        except Exception as e:
            errors.append("Failed to read SKILL.md: " + str(e))
            content = ""

        frontmatter = _extract_frontmatter(content) if content else None
        if not frontmatter:
            errors.append("SKILL.md missing YAML frontmatter (--- ... ---)")
        elif not _has_required_frontmatter(frontmatter):
            errors.append("SKILL.md frontmatter must include name/description")
        elif not _has_project_version(frontmatter):
            errors.append(
                "SKILL.md should include project version metadata via top-level version or"
                " metadata.version"
            )

        if "## @工作流:" not in content:
            errors.append("SKILL.md must include a '## @工作流:' section")

        if "## 版本历史" not in content:
            errors.append("SKILL.md must include a '## 版本历史' section")

        required_markers = [
            "name: kz-english-coach",
            "version: 1.0.0",
            "> **版本**: v1.0.0",
            "scripts/save_notes.py",
            "references/storage-guide.md",
            "每 10 轮",
        ]
        for marker in required_markers:
            if marker not in content:
                errors.append("SKILL.md missing required marker: " + marker)

        if "TODO" in content or "YYYY-MM-DD" in content:
            errors.append("SKILL.md still contains scaffold placeholders")

    if not save_notes.exists():
        errors.append("Missing save_notes.py: " + str(save_notes))
    else:
        try:
            py_compile.compile(str(save_notes), doraise=True)
        except py_compile.PyCompileError as e:
            errors.append("save_notes.py syntax error: " + str(e))

    if not storage_guide.exists():
        errors.append("Missing storage guide: " + str(storage_guide))
    else:
        guide = _read_text(storage_guide)
        for marker in ("outputs/english_coach", "INDEX.md", "session_{YYYYMMDD}_{HHMM}_rounds_{start}_{end}.md"):
            if marker not in guide:
                errors.append("storage-guide.md missing required marker: " + marker)

    if errors:
        for message in errors:
            print("ERROR: " + message)
        return 1

    print("OK: basic skill structure checks passed")
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill", required=True, help="Skill folder path")
    args = parser.parse_args()

    skill_dir = Path(args.skill).resolve()
    if not skill_dir.exists():
        print("ERROR: skill folder not found: " + str(skill_dir))
        sys.exit(1)

    sys.exit(verify(skill_dir))

if __name__ == "__main__":
    main()
