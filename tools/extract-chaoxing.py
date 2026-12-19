#!/usr/bin/env python3
"""Parse a saved wincu accessibility-tree dump of a Chaoxing assignment.

The tree is only an input format. Output goes under sources/xuexitong/private/,
which is git-ignored; raw student answers must not be committed or published.
"""
import argparse
import json
import re
from pathlib import Path

TYPES = ("单选题", "多选题", "填空题", "判断题")
TYPE_MAP = {"单选题": "single", "多选题": "multi", "填空题": "fill", "判断题": "judge"}


def clean_tree(text: str) -> str:
    text = re.sub(r"^\{.*?\}\s*$", "", text, flags=re.M)
    text = re.sub(r"^tab .*$", "", text, flags=re.M)
    text = re.sub(r"^@repeat.*$", "", text, flags=re.M)
    text = re.sub(r'hint="[^"]*"', "", text)
    text = re.sub(r"hint='[^']*'", "", text)
    text = re.sub(r"\[t[0-9a-f]+:\d+\]", "", text)
    for ch in ("\ue8c2", "\ue8c1", "\ue8c0", "\ufeff"):
        text = text.replace(ch, "")
    text = text.replace("|", "\n")
    lines = [re.sub(r"[ \t]+$", "", ln).strip() for ln in text.splitlines()]
    cleaned = []
    for ln in lines:
        if ln in {"list", "generic", "text", "link"}:
            continue
        # UIA compact lines look like: heading "71. (多选题)…"
        um = re.match(r'^(?:heading|text|generic|link|listitem|textbox|paragraph|statictext)\s+"(.*)"$', ln)
        if um:
            ln = um.group(1).strip()
        cleaned.append(ln)
    return "\n".join(ln for ln in cleaned if ln)


def normalize_spaces(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_questions(text: str):
    cleaned = clean_tree(text)
    header = re.compile(
        r"(?m)^(\d+)\.\s*\((" + "|".join(TYPES) + r")\)\s*"
        r"(?:\r?\n[ \t]*)?(?:单选题|多选题|填空题|判断题)\s*\(([0-9.]+)分\)(.*)$"
    )
    heads = list(header.finditer(cleaned))
    questions = []
    for i, m in enumerate(heads):
        idx = int(m.group(1))
        typ = m.group(2)
        pts = float(m.group(3))
        first_rest = m.group(4).strip()
        end = heads[i + 1].start() if i + 1 < len(heads) else len(cleaned)
        block = (first_rest + "\n" + cleaned[m.end():end]).strip()
        # Cut everything from the answer line onward for option detection.
        ans_marker = re.search(r"(?m)^我的答案", block)
        before_ans = block[: ans_marker.start()] if ans_marker else block
        lines = [ln.strip() for ln in before_ans.splitlines() if ln.strip()]
        # Drop interface noise that can survive cleaning.
        noise = re.compile(r"^(?:答案解析[：:]?|AI讲解|\d+(?:\.\d+)?\s*分?|\(\d+\))$")
        lines = [ln for ln in lines if not noise.match(ln)]
        # Options begin at the first line that looks like an option label.
        opt_start = None
        for j, ln in enumerate(lines):
            if re.match(r"^[A-H][\.、．]\s*\S", ln):
                opt_start = j
                break
        if opt_start is None:
            stem = normalize_spaces(" ".join(lines))
            options = []
        else:
            stem = normalize_spaces(" ".join(lines[:opt_start]))
            options = []
            for ln in lines[opt_start:]:
                om = re.match(r"^([A-H])[\.、．]\s*(.*)$", ln)
                if om:
                    options.append({"key": om.group(1), "text": om.group(2).strip()})
                elif options and ln and not ln.startswith(("我的答案", "正确答案")):
                    options[-1]["text"] = normalize_spaces(options[-1]["text"] + " " + ln)
        correct = ""
        rest = block[ans_marker.start():] if ans_marker else block
        cor = re.search(r"正确答案[:：](.*)", rest, re.S)
        if cor:
            cor_text = re.split(r"(?m)^(?:AI讲解|答案解析[：:]?)", cor.group(1))[0]
            if typ == "填空题":
                segs = []
                for ln in cor_text.splitlines():
                    ln = ln.strip()
                    if not ln or re.fullmatch(r"\d+(?:\.\d+)?\s*分?", ln):
                        continue
                    if re.fullmatch(r"\(\d+\)", ln):
                        continue
                    ln = re.sub(r"^\(\d+\)\s*", "", ln)
                    if ln:
                        segs.append(ln)
                correct = "；".join(segs)
            else:
                first = cor_text.strip().splitlines()[0] if cor_text.strip() else ""
                correct = re.sub(r"[;；]\s*\d+(?:\.\d+)?\s*分?\s*$", "", normalize_spaces(first)).strip(";； ")
        correct_keys = ""
        correct_text = correct
        if typ in ("单选题", "多选题"):
            km = re.match(r"^([A-H]+)\s*[:：]\s*(.*)$", correct)
            if km:
                correct_keys, correct_text = km.group(1), km.group(2).strip()
            else:
                km = re.match(r"^([A-H]+)(?:[;；].*)?$", correct)
                if km:
                    correct_keys = km.group(1)
        elif typ == "判断题":
            if correct.startswith("对") or correct.startswith("正确"):
                correct_keys = "A"
            elif correct.startswith("错") or correct.startswith("错误"):
                correct_keys = "B"
            else:
                judge = re.match(r"^([AB])[:：]", correct)
                if judge:
                    correct_keys = judge.group(1)
        questions.append({
            "index": idx,
            "type": TYPE_MAP[typ],
            "typeLabel": typ,
            "points": pts,
            "stem": stem,
            "options": options,
            "correctKeys": correct_keys,
            "correctAnswer": correct,
            "correctText": correct_text,
        })
    return cleaned, questions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tree", help="saved accessibility-tree text file")
    ap.add_argument("--out", required=True, help="output JSON path (private)")
    ap.add_argument("--clean-out", help="optional cleaned text output")
    args = ap.parse_args()

    src = Path(args.tree).read_text(encoding="utf-8")
    cleaned, questions = parse_questions(src)
    out = {
        "source": {
            "platform": "超星学习通 / 南华大学课程",
            "kind": "student's own assignment page (private; not for publication)",
            "assignment": "第一章练习题（25新）",
        },
        "count": len(questions),
        "questions": questions,
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.clean_out:
        Path(args.clean_out).write_text(cleaned, encoding="utf-8")
    counts = {}
    for q in questions:
        counts[q["type"]] = counts.get(q["type"], 0) + 1
    print(f"parsed {len(questions)} questions: {counts}")
    bad = [q["index"] for q in questions if not q["stem"] or not q["correctAnswer"]]
    print(f"missing stem/correct: {bad}")


if __name__ == "__main__":
    main()
