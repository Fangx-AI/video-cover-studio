#!/usr/bin/env python3
"""Search the migrated Moya cover library without network access or embeddings.

Only data/catalog.jsonl supplies recommendations. Inventory/history describe
assets and provenance; their rows never become additional search candidates.
"""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import html
import json
from pathlib import Path, PureWindowsPath
import re
import struct
import sys
import unicodedata
from urllib.parse import urlsplit


# Small, inspectable lexical expansions, not an embedding model. Related terms
# may be broader than a product name; every hit reports the keyword and field.
TERM_GROUPS = {
    "ai": ("ai", "人工智能", "aigc", "生成式人工智能", "openai"),
    "github": ("github", "git hub", "代码托管", "开源项目", "开源平台"),
    "chatgpt": ("chatgpt", "chat gpt", "chat-gpt", "聊天gpt"),
    "codex": ("codex", "openai codex"),
    "claude code": ("claude code", "claude-code", "claudecode", "克劳德代码"),
    "claude": ("claude", "克劳德"),
    "midjourney": ("midjourney", "mid journey", "mj"),
    "穿搭": ("穿搭", "服装搭配", "日常搭配", "ootd", "outfit", "outfits"),
    "美妆": ("美妆", "化妆", "妆容", "makeup"),
    "摄影": ("摄影", "拍照", "拍摄技巧", "photography"),
    "美食": ("美食", "菜谱", "食谱", "做饭", "烹饪"),
    "家居": ("家居", "装修", "室内设计", "interior"),
    "旅行": ("旅行", "旅游", "出游", "travel"),
    "健身": ("健身", "锻炼", "fitness", "workout"),
    "手绘": ("手绘", "涂鸦", "sketch", "hand drawn"),
    "职场": ("职场", "工作", "workplace"),
    "通勤": ("通勤", "上班穿搭"),
    "冬季": ("冬季", "冬天", "秋冬", "winter"),
}
FILLER = re.compile(
    r"帮我|给我|我想|我想要|想要|想找|找一些|找几个|找一下|找一找|关于|有关|适合|"
    r"小红书|封面设计|封面参考|封面图|封面|案例|参考|素材|标题|教程|零基础|新手|"
    r"怎么做|如何做|怎么|如何|一下|一些|几个|相关|这种|这个|我要|请|的|与|和|或"
)
FIELD_WEIGHTS = {"title": 10, "category": 5, "query": 4, "author": 2}
RASTER_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
HASH = re.compile(r"^[a-fA-F0-9]{64}$")


class LibraryError(Exception):
    """An expected, concise user-facing library error."""


@lru_cache(maxsize=2048)
def normalize(value):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", str(value or "")).casefold()).strip()


@lru_cache(maxsize=512)
def phrase_pattern(phrase):
    escaped = re.escape(normalize(phrase))
    if re.search(r"[a-z0-9]", phrase):
        return re.compile(r"(?<![a-z0-9])" + escaped + r"(?![a-z0-9])")
    return re.compile(escaped)


def contains(text, phrase):
    return bool(phrase_pattern(phrase).search(normalize(text)))


def analyze_query(query):
    original = normalize(query)
    if not original:
        raise LibraryError("Query is empty. Supply a topic such as GitHub, Codex or 穿搭.")
    remaining = original
    groups = {}
    aliases = sorted(((alias, token) for token, words in TERM_GROUPS.items()
                      for alias in words), key=lambda item: len(item[0]), reverse=True)
    for alias, token in aliases:
        pattern = phrase_pattern(alias)
        if pattern.search(remaining):
            groups.setdefault(token, {"token": token, "direct_keywords": [],
                                      "keywords": list(TERM_GROUPS[token])})
            groups[token]["direct_keywords"].append(alias)
            remaining = pattern.sub(" ", remaining)
    remaining = FILLER.sub(" ", remaining)
    for token in re.findall(r"[a-z0-9]+(?:[-_.][a-z0-9]+)*|[\u3400-\u9fff]{2,}", remaining):
        if token in {"or", "and", "the", "please", "find", "cover", "covers", "me"}:
            continue
        groups.setdefault(token, {"token": token, "direct_keywords": [token],
                                  "keywords": [token]})
    if not groups:
        raise LibraryError("Query has no topic keywords. Try GitHub, AI绘画, Codex or 穿搭.")
    return {"query": query, "method": "lexical matching with explicit keyword expansions; no embeddings",
            "tokens": list(groups), "expansions": list(groups.values())}


def load_jsonl(root, name, required=True):
    path = root / "data" / name
    if not path.is_file():
        if required:
            raise LibraryError(f"Missing {path}. Import the library or use --skill-dir PATH.")
        return []
    rows = []
    with path.open(encoding="utf-8-sig") as stream:
        for index, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise LibraryError(f"Invalid JSON in {name}, line {index}: {exc.msg}") from exc
            if not isinstance(row, dict):
                raise LibraryError(f"Expected an object in {name}, line {index}.")
            rows.append(row)
    return rows


def image_path(root, value):
    if not isinstance(value, str) or not value.strip():
        raise LibraryError("Image reference is missing.")
    relative = value.replace("\\", "/")
    if Path(relative).is_absolute() or PureWindowsPath(relative).is_absolute() or re.match(r"^[a-zA-Z][\w+.-]*:", relative):
        raise LibraryError("Image reference must be a Skill-relative path.")
    target = (root / relative).resolve()
    if not target.is_relative_to(root):
        raise LibraryError("Image reference escapes the Skill directory.")
    if target.suffix.casefold() not in RASTER_SUFFIXES:
        raise LibraryError("Image reference must point to a supported raster image.")
    return target


def likes(row):
    value = row.get("likes")
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def public_case(root, row):
    output = dict(row)
    path = image_path(root, row.get("image"))
    output.update(image_abs=str(path), image_exists=path.is_file())
    return output


def score_case(row, analysis):
    reasons, coverage, total = [], 0, 0
    for group in analysis["expansions"]:
        hits = []
        for field, weight in FIELD_WEIGHTS.items():
            text = str(row.get(field) or "")
            for keyword in group["keywords"]:
                if contains(text, keyword):
                    direct = keyword in group["direct_keywords"]
                    hits.append({"token": group["token"], "keyword": keyword, "field": field,
                                 "match": "query keyword" if direct else "expanded keyword",
                                 "weight": weight * (2 if direct else 1), "evidence": text[:180]})
        if hits:
            coverage += 1
            hits.sort(key=lambda hit: -hit["weight"])
            total += hits[0]["weight"]
            reasons.extend(hits[:2])
    if coverage and contains(str(row.get("title") or ""), normalize(analysis["query"])):
        total += 5
    return coverage, total, reasons


def search(root, args):
    analysis = analyze_query(args.query)
    matched = []
    ignored_paths = []
    for row in load_jsonl(root, "catalog.jsonl"):
        if row.get("evidence_status") in {"historical_snapshot", "download_failed"}:
            continue
        if args.collection != "all" and row.get("collection") != args.collection:
            continue
        if args.category and not contains(row.get("category", ""), args.category):
            continue
        count = likes(row)
        if args.min_likes is not None and (count is None or count < args.min_likes):
            continue
        coverage, score, reasons = score_case(row, analysis)
        if not coverage:
            continue
        try:
            # Validate every reference before deduplication. Only the returned
            # cases need a separate filesystem stat for their display status.
            path = image_path(root, row.get("image"))
            case = dict(row, image_abs=str(path))
        except LibraryError as exc:
            ignored_paths.append({"id": row.get("id"), "error": str(exc)})
            continue
        case.update(relevance_score=score, matched_tokens=coverage, match_reasons=reasons)
        matched.append(case)
    if args.order == "likes":
        matched.sort(key=lambda row: (-row["matched_tokens"], -(likes(row) if likes(row) is not None else -1),
                                     -row["relevance_score"], str(row.get("id", ""))))
    else:
        matched.sort(key=lambda row: (-row["matched_tokens"], -row["relevance_score"],
                                     -(likes(row) if likes(row) is not None else -1), str(row.get("id", ""))))
    # A note may have different snapshots across collections; one comparison
    # slot must not be consumed twice by either that note or an identical image.
    parents = list(range(len(matched)))
    def find(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index
    def union(left, right):
        left, right = find(left), find(right)
        parents[max(left, right)] = min(left, right)
    seen_images, seen_notes = {}, {}
    for index, case in enumerate(matched):
        image_key = case.get("sha256") or case["image_abs"]
        note_key = case.get("note_id") or case.get("id")
        for key, seen in ((image_key, seen_images), (note_key, seen_notes)):
            if key in seen:
                union(index, seen[key])
            else:
                seen[key] = index
    groups = defaultdict(list)
    for index, case in enumerate(matched):
        groups[find(index)].append(case)
    unique = []
    for cases in groups.values():
        first = cases[0]
        first["same_image_case_ids"] = [case.get("id") for case in cases if case.get("sha256") == first.get("sha256")]
        first["same_note_case_ids"] = [case.get("id") for case in cases if case.get("note_id") == first.get("note_id")]
        first["deduplicated_case_ids"] = [case.get("id") for case in cases]
        unique.append(first)
    results = unique[:args.limit]
    for case in results:
        case["image_exists"] = Path(case["image_abs"]).is_file()
    return {"analysis": analysis,
            "ranking": "matched topic coverage, then " + ("likes, then relevance" if args.order == "likes" else "relevance, then likes"),
            "filters": {"collection": args.collection, "category": args.category, "min_likes": args.min_likes},
            "matching_records": len(matched), "unique_matching_images": len(seen_images),
            "unique_matching_notes": len(seen_notes), "deduplicated_cases": len(unique),
            "deduplication": "note_id and sha256, including cross-collection snapshots",
            "returned_count": len(results), "results": results,
            "empty_reason": None if results else "No current cases matched these topic keywords and filters.",
            "ignored_image_references": ignored_paths}


def stats(root):
    catalog = load_jsonl(root, "catalog.jsonl")
    inventory = load_jsonl(root, "inventory.jsonl")
    history = load_jsonl(root, "history.jsonl", required=False)
    result = {
        "current_records": len(catalog),
        "unique_note_ids": len({row.get("note_id") for row in catalog if row.get("note_id")}),
        "unique_collection_note_ids": len({(row.get("collection"), row.get("note_id")) for row in catalog}),
        "current_unique_sha256": len({row["sha256"] for row in catalog if row.get("sha256")}),
        "inventory_records": len(inventory),
        "inventory_unique_sha256": len({row["sha256"] for row in inventory if row.get("sha256")}),
        "inventory_bytes": sum(row.get("bytes", 0) for row in inventory if isinstance(row.get("bytes"), int)),
        "history_records": len(history), "history_records_with_images": sum(bool(row.get("image")) for row in history),
        "collections": dict(Counter(row.get("collection", "unknown") for row in catalog)),
        "categories": dict(Counter(str(row.get("category") or "unknown") for row in catalog)),
        "likes_known": sum(likes(row) is not None for row in catalog),
        "likes_unknown": sum(likes(row) is None for row in catalog),
    }
    metadata = root / "data" / "collections.json"
    if metadata.is_file():
        result["collection_metadata"] = json.loads(metadata.read_text(encoding="utf-8-sig"))
    return result


def dimensions(path):
    """Read raster header dimensions, without executing metadata or decoding pixels."""
    with path.open("rb") as stream:
        header = stream.read(64)
        if header.startswith(b"\x89PNG\r\n\x1a\n") and len(header) >= 24:
            return struct.unpack(">II", header[16:24])
        if header[:6] in {b"GIF87a", b"GIF89a"} and len(header) >= 10:
            return struct.unpack("<HH", header[6:10])
        if header[:4] == b"RIFF" and header[8:12] == b"WEBP":
            if header[12:16] == b"VP8X" and len(header) >= 30:
                return 1 + int.from_bytes(header[24:27], "little"), 1 + int.from_bytes(header[27:30], "little")
            if header[12:16] == b"VP8L" and len(header) >= 25 and header[20] == 0x2F:
                bits = int.from_bytes(header[21:25], "little")
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            if header[12:16] == b"VP8 " and len(header) >= 30 and header[23:26] == b"\x9d\x01\x2a":
                return int.from_bytes(header[26:28], "little") & 0x3FFF, int.from_bytes(header[28:30], "little") & 0x3FFF
        if header[:2] == b"\xff\xd8":
            stream.seek(2)
            while True:
                byte = stream.read(1)
                if not byte:
                    break
                if byte != b"\xff":
                    continue
                marker = stream.read(1)
                while marker == b"\xff":
                    marker = stream.read(1)
                if not marker or marker in {b"\xd9", b"\xda"}:
                    break
                if marker[0] == 1 or 0xD0 <= marker[0] <= 0xD8:
                    continue
                raw_length = stream.read(2)
                if len(raw_length) != 2:
                    break
                length = int.from_bytes(raw_length, "big")
                if length < 2:
                    break
                if marker[0] in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                    data = stream.read(5)
                    if len(data) == 5:
                        return int.from_bytes(data[3:5], "big"), int.from_bytes(data[1:3], "big")
                    break
                stream.seek(length - 2, 1)
    return None


def verify(root, hashes=False):
    catalog = load_jsonl(root, "catalog.jsonl")
    inventory = load_jsonl(root, "inventory.jsonl")
    paths = defaultdict(list)
    issues, warnings = [], []
    for source, rows in (("catalog", catalog), ("inventory", inventory)):
        for row in rows:
            try:
                path = image_path(root, row.get("image"))
                paths[path].append(row)
            except LibraryError as exc:
                issues.append({"source": source, "id": row.get("id"), "error": str(exc)})
    hash_count, dimension_count, present_count = 0, 0, 0
    for path, records in paths.items():
        if not path.is_file():
            issues.append({"image": str(path), "error": "Image file is missing."})
            continue
        present_count += 1
        try:
            actual = dimensions(path)
            if actual:
                dimension_count += 1
                expected = {(row.get("width"), row.get("height")) for row in records
                            if row.get("width") is not None and row.get("height") is not None}
                if any(pair != actual for pair in expected):
                    issues.append({"image": str(path), "error": "Dimensions differ from catalog/inventory.",
                                   "actual": list(actual), "expected": [list(pair) for pair in expected]})
            else:
                warnings.append({"image": str(path), "warning": "Raster header dimensions were not recognized."})
            if hashes:
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for block in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(block)
                hash_count += 1
                expected = {str(row.get("sha256") or "").lower() for row in records}
                if expected != {digest.hexdigest()} or not all(HASH.fullmatch(value) for value in expected):
                    issues.append({"image": str(path), "error": "SHA-256 differs from catalog/inventory.",
                                   "actual": digest.hexdigest(), "expected": sorted(expected)})
        except OSError as exc:
            issues.append({"image": str(path), "error": str(exc)})
    return {"ok": not issues, "catalog_records": len(catalog), "inventory_records": len(inventory),
            "unique_image_paths": len(paths), "present_images": present_count,
            "dimensions_checked": dimension_count, "hashes_checked": hash_count,
            "issues": issues, "warnings": warnings}


def safe_link(value):
    try:
        parsed = urlsplit(str(value or ""))
    except ValueError:
        return None
    return str(value) if parsed.scheme in {"https", "http"} and parsed.netloc else None


def gallery(root, args):
    result = search(root, args)
    output = Path(args.output).expanduser().absolute()
    if output.exists() or output.is_symlink():
        raise LibraryError(f"Output already exists; choose a new HTML path: {output}")
    if output.suffix.casefold() != ".html":
        raise LibraryError("Gallery output must use the .html extension.")
    cards = []
    esc = lambda value: html.escape(str(value or ""), quote=True)
    for case in result["results"]:
        image = (f'<img src="{esc(Path(case["image_abs"]).as_uri())}" alt="{esc(case.get("title"))}" loading="lazy">'
                 if case["image_exists"] else '<div class="missing">Local image is missing</div>')
        link = safe_link(case.get("source_url"))
        source = f'<a href="{esc(link)}" rel="noopener noreferrer">Original note</a>' if link else ""
        reasons = "; ".join(f'{hit["field"]}: {hit["keyword"]} ({hit["match"]})' for hit in case["match_reasons"])
        count = str(likes(case)) if likes(case) is not None else "unknown"
        cards.append(f'<article>{image}<div class="body"><h2>{esc(case.get("title"))}</h2>'
                     f'<p>{esc(case.get("author"))} · {esc(case.get("collection"))} · likes {esc(count)}</p>'
                     f'<p class="why">{esc(reasons)}</p><p>{esc(case.get("id"))} · {source}</p></div></article>')
    document = '<!doctype html><html lang="zh-CN"><meta charset="utf-8">' \
        '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Moya cover references</title>' \
        '<style>*{box-sizing:border-box}body{margin:0;padding:24px;background:#f2f2ef;color:#222;font:16px/1.5 system-ui,sans-serif}' \
        'main{max-width:1440px;margin:auto}h1{font-size:26px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:20px}' \
        'article{background:white;border-radius:12px;overflow:hidden}img{display:block;width:100%;height:360px;object-fit:contain;background:#e6e6e3}' \
        '.body{padding:16px}h2{font-size:18px;margin:0 0 8px}p{overflow-wrap:anywhere}.why{font-size:13px;color:#555}.missing{height:360px;padding:32px}</style>' \
        f'<main><h1>{esc(args.query)}</h1><p>{len(cards)} unique images · lexical keyword matching, not embeddings.' \
        ' Captured likes are historical snapshots, not live statistics.</p>' \
        f'<div class="grid">{"".join(cards) or "<p>No matching current cases.</p>"}</div></main></html>'
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        stream.write(document)
    return {"output": str(output.resolve()), "returned_count": len(cards), "analysis": result["analysis"]}


def positive(value):
    try:
        result = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if result < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return result


def nonnegative(value):
    try:
        result = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if result < 0:
        raise argparse.ArgumentTypeError("must be non-negative")
    return result


def add_search_options(parser):
    parser.add_argument("--query", required=True)
    parser.add_argument("--collection", choices=("all", "ai", "general"), default="all")
    parser.add_argument("--category", help="category keyword filter")
    parser.add_argument("--min-likes", type=nonnegative,
                        help="exclude lower and unknown captured like counts")
    parser.add_argument("--limit", type=positive, default=12)
    parser.add_argument("--order", choices=("relevance", "likes"), default="relevance",
                        help="topic coverage first; then relevance or captured likes")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-dir", default=argparse.SUPPRESS)
    subs = parser.add_subparsers(dest="action", required=True)
    subs.add_parser("stats", help="count current records, notes, images and provenance")
    add_search_options(subs.add_parser("search", help="search current cases, deduplicated by note and SHA-256"))
    show = subs.add_parser("show", help="show one full current case")
    show.add_argument("--id", required=True)
    check = subs.add_parser("verify", help="check current and inventory image files and dimensions")
    check.add_argument("--hashes", action="store_true", help="also verify every file's SHA-256")
    page = subs.add_parser("gallery", help="write a static offline HTML comparison gallery")
    add_search_options(page)
    page.add_argument("--output", required=True)
    for child in subs.choices.values():
        child.add_argument("--skill-dir", default=argparse.SUPPRESS)
    args = parser.parse_args()
    root = Path(getattr(args, "skill_dir", Path(__file__).resolve().parents[1])).expanduser().resolve()
    try:
        if args.action == "stats":
            result = stats(root)
        elif args.action == "search":
            result = search(root, args)
        elif args.action == "show":
            row = next((row for row in load_jsonl(root, "catalog.jsonl") if row.get("id") == args.id), None)
            if row is None:
                raise LibraryError(f"Current case id not found: {args.id}")
            result = public_case(root, row)
        elif args.action == "verify":
            result = verify(root, args.hashes)
        else:
            result = gallery(root, args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if args.action == "verify" and not result["ok"] else 0
    except (LibraryError, OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
