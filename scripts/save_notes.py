#!/usr/bin/env python3
"""
英语对话学习笔记存档脚本 (English Coach Note Saver)

将 AI 整理的对话学习笔记落盘到规范的 Markdown 文件中。
支持增量式积累——每次存档生成独立文件，同时维护汇总索引。

Usage:
    python scripts/save_notes.py --skill-dir <path> --round <N> --output-dir <path>
    python scripts/save_notes.py --skill-dir . --round 10 --output-dir outputs/english_coach
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path


def _safe_write(path: Path, content: str):
    """安全写入文件，自动创建父目录"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _clean_json_text(raw: str) -> str:
    """兼容 PowerShell 管道可能带入的 UTF-8 BOM。"""
    return raw.lstrip("\ufeff").strip()


def _markdown_table_cell(value) -> str:
    """转义 Markdown 表格单元格，避免用户输入破坏表格结构。"""
    text = str(value or "").replace("\r", " ").replace("\n", "<br>")
    return text.replace("|", "\\|")


def generate_note_content(
    round_num: int,
    start_round: int,
    user_messages: list[str],
    corrections: list[dict],
    vocabulary: list[dict],
    grammar_points: list[str],
    topic: str = "General Conversation",
) -> str:
    """生成单次存档的 Markdown 内容"""

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    vocab_count = len(vocabulary)
    correction_count = len(corrections)
    grammar_count = len(grammar_points)

    lines = []
    lines.append(f"# English Study Notes — Rounds {start_round}–{round_num}")
    lines.append("")
    lines.append(f"> 📅 Saved: {timestamp}  |  Topic: {topic}")
    lines.append(f"> 📊 {vocab_count} new words  |  {correction_count} corrections  |  {grammar_count} grammar points")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Section 1: User Messages & Corrections
    if user_messages or corrections:
        lines.append("## 📝 Your Messages & Corrections")
        lines.append("")
        lines.append("<details open>")
        lines.append("<summary>Click to expand/collapse</summary>")
        lines.append("")

        # Match messages with corrections
        correction_map = {}
        for c in corrections:
            idx = c.get("index", -1)
            correction_map[idx] = c

        for i, msg in enumerate(user_messages):
            lines.append(f"### Round {start_round + i}")
            lines.append("")
            lines.append(f"> **You said:** {msg}")
            if i in correction_map:
                c = correction_map[i]
                corrected = c.get("corrected", "")
                note = c.get("note", "")
                lines.append(f"> **Better:** {corrected}")
                if note:
                    lines.append(f"> *{note}*")
            else:
                lines.append(f"> ✅ *Looks good!*")
            lines.append("")

        lines.append("</details>")
        lines.append("")

    # Section 2: Vocabulary
    if vocabulary:
        lines.append("## 🆕 New Vocabulary")
        lines.append("")
        lines.append("<details>")
        lines.append("<summary>Click to expand — {0} words</summary>".format(vocab_count))
        lines.append("")
        lines.append("| Word/Phrase | Meaning (中文) | Example |")
        lines.append("|---|---|---|")
        for v in vocabulary:
            word = _markdown_table_cell(v.get("word", ""))
            meaning = _markdown_table_cell(v.get("meaning", ""))
            example = _markdown_table_cell(v.get("example", ""))
            lines.append(f"| **{word}** | {meaning} | {example} |")
        lines.append("")
        lines.append("</details>")
        lines.append("")

    # Section 3: Grammar Points
    if grammar_points:
        lines.append("## 🔧 Grammar Focus")
        lines.append("")
        lines.append("<details>")
        lines.append("<summary>Click to expand — {0} points</summary>".format(grammar_count))
        lines.append("")
        for i, gp in enumerate(grammar_points, 1):
            lines.append(f"{i}. {gp}")
            lines.append("")
        lines.append("</details>")
        lines.append("")

    # Section 4: Quick Review Card
    lines.append("---")
    lines.append("")
    lines.append("## ⚡ Quick Review Card")
    lines.append("")
    lines.append("Copy these and try to use them in your next conversation:")
    lines.append("")
    if vocabulary:
        top_words = [v.get("word", "") for v in vocabulary[:5]]
        lines.append("- **Words to use:** " + ", ".join(f"*{w}*" for w in top_words))
    if grammar_points:
        lines.append(f"- **Grammar to practice:** {grammar_points[0]}")
    lines.append("")

    return "\n".join(lines)


def update_index(output_dir: Path, note_path: Path, round_num: int, start_round: int, topic: str):
    """更新汇总索引文件"""
    index_path = output_dir / "INDEX.md"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")

    entry = f"| {timestamp} | [Rounds {start_round}–{round_num}]({note_path.name}) | {topic} |"

    if index_path.exists():
        content = index_path.read_text(encoding="utf-8")
        # Insert new entry after the table header
        header_marker = "|---|---|---|"
        if header_marker in content:
            parts = content.split(header_marker, 1)
            new_content = parts[0] + header_marker + "\n" + entry + parts[1]
        else:
            new_content = content + "\n" + entry + "\n"
    else:
        new_content = f"""# 📚 English Study Notes — Index

> All your saved study sessions. Click any link to review.

| Date | Session | Topic |
|---|---|---|
{entry}
"""

    _safe_write(index_path, new_content)


def save_notes(
    skill_dir: Path,
    round_num: int,
    output_dir: Path,
    notes_data: dict,
):
    """
    保存学习笔记到指定目录。

    Args:
        skill_dir: Skill 根目录
        round_num: 当前轮次号
        output_dir: 存档输出目录
        notes_data: 笔记数据字典，包含:
            - topic: 对话话题
            - user_messages: 用户原始消息列表
            - corrections: 纠正列表 [{"index": int, "corrected": str, "note": str}]
            - vocabulary: 词汇列表 [{"word": str, "meaning": str, "example": str}]
            - grammar_points: 语法要点列表 [str]
    """
    start_round = round_num - 9  # 最近10轮
    topic = notes_data.get("topic", "General Conversation")
    user_messages = notes_data.get("user_messages", [])
    corrections = notes_data.get("corrections", [])
    vocabulary = notes_data.get("vocabulary", [])
    grammar_points = notes_data.get("grammar_points", [])

    # Generate filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename = f"session_{timestamp}_rounds_{start_round}_{round_num}.md"
    note_path = output_dir / filename

    # Generate content
    content = generate_note_content(
        round_num=round_num,
        start_round=start_round,
        user_messages=user_messages,
        corrections=corrections,
        vocabulary=vocabulary,
        grammar_points=grammar_points,
        topic=topic,
    )

    # Write note file
    _safe_write(note_path, content)
    print(f"✅ Note saved: {note_path}")

    # Update index
    update_index(output_dir, note_path, round_num, start_round, topic)
    print(f"✅ Index updated: {output_dir / 'INDEX.md'}")

    # Print summary
    print(f"\n📊 Summary:")
    print(f"   Rounds: {start_round}–{round_num}")
    print(f"   Vocabulary: {len(vocabulary)} words")
    print(f"   Corrections: {len(corrections)}")
    print(f"   Grammar points: {len(grammar_points)}")

    return note_path


def main():
    parser = argparse.ArgumentParser(description="Save English coach study notes")
    parser.add_argument("--skill-dir", required=True, help="Skill root directory")
    parser.add_argument("--round", type=int, required=True, help="Current round number (must be multiple of 10)")
    parser.add_argument("--output-dir", required=True, help="Output directory for notes")
    parser.add_argument("--notes-json", help="Path to JSON file with notes data (alternative to stdin)")

    args = parser.parse_args()

    skill_dir = Path(args.skill_dir).resolve()
    round_num = args.round
    output_dir = Path(args.output_dir).resolve()

    if not skill_dir.exists():
        print(f"❌ Error: skill directory not found: {skill_dir}")
        sys.exit(1)

    if round_num % 10 != 0:
        print(f"⚠️  Warning: round number {round_num} is not a multiple of 10. Proceeding anyway.")

    # Read notes data from JSON file or stdin
    if args.notes_json:
        notes_path = Path(args.notes_json)
        if not notes_path.exists():
            print(f"❌ Error: notes JSON file not found: {notes_path}")
            sys.exit(1)
        notes_data = json.loads(_clean_json_text(notes_path.read_text(encoding="utf-8")))
    else:
        print("Reading notes data from stdin (JSON)...")
        raw = _clean_json_text(sys.stdin.read())
        if not raw:
            print("❌ Error: no input data provided")
            sys.exit(1)
        notes_data = json.loads(raw)

    notes_path = save_notes(
        skill_dir=skill_dir,
        round_num=round_num,
        output_dir=output_dir,
        notes_data=notes_data,
    )

    # Output the path for consumption by the caller
    print(f"\nNOTE_PATH:{notes_path}")


if __name__ == "__main__":
    main()
