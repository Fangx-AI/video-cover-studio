#!/usr/bin/env python3
"""Rebuild descriptive title-pattern profiles from the current Moya catalog.

Only catalog metadata is read. No image inspection, network request, model, or
external dependency is used. Output is deterministic for the same catalog bytes.
"""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import sys
import tempfile


CHINESE_NUMBER = r"[零〇一二两三四五六七八九十百千万亿]+"
NUMBER = rf"(?:\d+(?:[.．]\d+)?|{CHINESE_NUMBER})"
QUANTITY_UNIT = r"(?:分钟|小时|秒|天|周|月|年|个|种|条|步|招|项|点|件|套|张|页|本|次)"
PATTERNS = (
    {
        "id": "question", "label": "疑问",
        "pattern": r"[?？]|怎么|为什么|如何|到底",
        "meaning": "Visible question marks or the listed question words.",
    },
    {
        "id": "audience", "label": "人群",
        "pattern": r"小白|新手|零基础|普通人",
        "meaning": "The listed audience phrases, without inferring the author's actual audience.",
    },
    {
        "id": "numeric_surface", "label": "数字表面",
        "pattern": rf"\d|{CHINESE_NUMBER}\s*(?={QUANTITY_UNIT})",
        "meaning": "Unicode decimal digits, or Chinese numerals before an explicit quantity/time unit. "
                   "Version numbers and durations count here; they are not interpreted as steps.",
    },
    {
        "id": "list_surface", "label": "清单",
        "pattern": rf"{NUMBER}\s*(?:个|种|条|步|招|项|点|件|套|张|页|本)",
        "meaning": "A numeral followed by one of the listed count/list units. This surface match "
                   "does not verify that the underlying post actually provides that many items.",
    },
    {
        "id": "result_wording", "label": "结果措辞",
        "pattern": r"看懂|学会|做出|生成|搭建|下载|做成|实现|搞定|掌握",
        "meaning": "Presence of the listed outcome/action words only; the promise is not validated.",
    },
    {
        "id": "contrast_turn", "label": "对比转折",
        "pattern": r"却|原来|没想到|不如|别再|但是|反而|竟然|居然|其实",
        "meaning": "Presence of the listed comparison/turn words, without semantic or causal inference.",
    },
)


def captured_time(value):
    if not value:
        return datetime.min.replace(tzinfo=timezone.utc)
    result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if result.tzinfo is None:
        result = result.replace(tzinfo=timezone.utc)
    return result.astimezone(timezone.utc)


def row_key(row):
    return (captured_time(row.get("captured_at")), str(row.get("id") or ""),
            str(row.get("sha256") or ""), str(row.get("title") or ""))


def known_likes(row):
    value = row.get("likes")
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def percentile(values, fraction):
    if not values:
        return None
    ordered = sorted(values)
    index = (len(ordered) - 1) * fraction
    left = int(index)
    right = min(left + 1, len(ordered) - 1)
    return round(ordered[left] + (ordered[right] - ordered[left]) * (index - left), 4)


def distribution(values, bins):
    count = len(values)
    return {
        "count": count,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
        "mean": round(statistics.mean(values), 4) if values else None,
        "median": statistics.median(values) if values else None,
        "p10": percentile(values, 0.10), "p25": percentile(values, 0.25),
        "p75": percentile(values, 0.75), "p90": percentile(values, 0.90),
        "p95": percentile(values, 0.95),
        "histogram": [
            {"range": label, "count": sum(lower <= value and (upper is None or value < upper)
                                           for value in values)}
            for label, lower, upper in bins
        ],
    }


def load_catalog(path):
    if not path.is_file():
        raise ValueError("Missing data/catalog.jsonl. Import the reference library first.")
    raw = path.read_bytes()
    rows = []
    for number, line in enumerate(raw.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict) or not row.get("note_id") or not row.get("id"):
            raise ValueError(f"Catalog line {number} must have id and note_id fields.")
        if row.get("evidence_status") in {"historical_snapshot", "download_failed"}:
            raise ValueError(f"Catalog line {number} is not a current successful snapshot.")
        rows.append(row)
    if not rows:
        raise ValueError("Current catalog is empty.")
    selected = {}
    for row in rows:
        key = str(row["note_id"])
        if key not in selected or row_key(row) > row_key(selected[key]):
            selected[key] = row
    return raw, rows, [selected[key] for key in sorted(selected)]


def build_profile(path):
    raw, source_rows, rows = load_catalog(path)
    total = len(rows)
    title_lengths = [len(str(row.get("title") or "")) for row in rows]
    counts = [known_likes(row) for row in rows if known_likes(row) is not None]
    times = sorted(captured_time(row.get("captured_at")) for row in rows if row.get("captured_at"))
    tags = []
    for definition in PATTERNS:
        pattern = re.compile(definition["pattern"])
        matched = [row for row in rows if pattern.search(str(row.get("title") or ""))]
        group_likes = [known_likes(row) for row in matched if known_likes(row) is not None]
        # These examples are reproducible illustrations, not a ranking of
        # title effectiveness or evidence that the wording caused engagement.
        examples = sorted(matched, key=lambda row: (
            -(known_likes(row) if known_likes(row) is not None else -1), str(row["id"])))[:5]
        tags.append({
            **definition,
            "count": len(matched), "share": round(len(matched) / total, 8),
            "percentage": round(100 * len(matched) / total, 4),
            "known_likes_count": len(group_likes),
            "unknown_likes_count": len(matched) - len(group_likes),
            "historical_likes_median": statistics.median(group_likes) if group_likes else None,
            "examples": [{
                "case_id": row["id"], "note_id": row["note_id"], "title": row.get("title") or "",
                "likes": known_likes(row), "source_url": row.get("source_url") or "",
                "captured_at": row.get("captured_at") or "",
                "matched_text": list(dict.fromkeys(match.group(0) for match in pattern.finditer(str(row.get("title") or "")))),
            } for row in examples],
        })
    return {
        "schema_version": 1,
        "source": {
            "catalog": "data/catalog.jsonl", "catalog_sha256": hashlib.sha256(raw).hexdigest(),
            "raw_current_records": len(source_rows), "unique_notes": total,
            "capture_range_utc": {"first": times[0].isoformat() if times else None,
                                  "last": times[-1].isoformat() if times else None},
        },
        "method": {
            "program": "scripts/profile_moya_titles.py",
            "input": "Current catalog title metadata only; images are not opened.",
            "deduplication": "One row per note_id, latest captured_at after UTC conversion. "
                             "Ties select the lexicographically greatest tuple (case id, sha256, title). "
                             "Missing timestamps sort first; timezone-free timestamps are treated as UTC.",
            "title_length": "Python len(title): Unicode code points, including punctuation, "
                            "each Latin letter, and each code point in emoji sequences.",
            "likes": "Non-negative integer likes from the selected captured snapshot only; unknown values excluded from numerical distributions.",
            "percentiles": "Linear interpolation at (n-1)*p over sorted observed values.",
            "labels_are_nonexclusive": True,
            "example_selection": "Up to five highest known captured-like counts per matched label, "
                                 "then case id ascending; unknown likes last. No note repeats within a label.",
            "interpretation": "Descriptive metadata frequencies and grouped historical medians only. "
                              "They do not estimate causality, platform-wide representativeness, or viral success rates. "
                              "Result wording is recognized as text, without checking whether its promise is true.",
        },
        "title_length_codepoints": distribution(title_lengths, [
            ("0-9", 0, 10), ("10-19", 10, 20), ("20-29", 20, 30),
            ("30-39", 30, 40), ("40-59", 40, 60), ("60+", 60, None),
        ]),
        "historical_likes": {
            "known_count": len(counts), "unknown_count": total - len(counts),
            **distribution(counts, [("0-99", 0, 100), ("100-999", 100, 1000),
                                   ("1000-9999", 1000, 10000), ("10000-99999", 10000, 100000),
                                   ("100000+", 100000, None)]),
        },
        "selected_collection_counts": dict(sorted(Counter(str(row.get("collection") or "unknown") for row in rows).items())),
        "category_counts": dict(sorted(Counter(str(row.get("category") or "unknown") for row in rows).items())),
        "patterns": tags,
    }


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-dir", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, help="JSON destination; default references/moya-title-patterns.json")
    args = parser.parse_args()
    root = args.skill_dir.expanduser().resolve()
    source = root / "data" / "catalog.jsonl"
    output = (args.output.expanduser() if args.output else root / "references" / "moya-title-patterns.json").resolve()
    try:
        if output == source.resolve() or output.suffix.casefold() != ".json":
            raise ValueError("Output must be a separate .json report, not the source catalog.")
        profile = build_profile(source)
        output.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary = tempfile.mkstemp(prefix=".moya-title-patterns-", suffix=".tmp", dir=output.parent)
        temporary = Path(temporary)
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(profile, handle, ensure_ascii=False, indent=2)
                handle.write("\n")
            os.replace(temporary, output)
        finally:
            if temporary.exists():
                temporary.unlink()
        destination = output.relative_to(root).as_posix() if output.is_relative_to(root) else output.name
        print(json.dumps({"output": destination, "unique_notes": profile["source"]["unique_notes"],
                          "patterns": [{"id": p["id"], "count": p["count"], "percentage": p["percentage"]}
                                       for p in profile["patterns"]]}, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
