#!/usr/bin/env python3
"""Build a portable, privacy-filtered reference corpus from two Moya libraries.

Only Python's standard library is required. Source libraries are read-only.
Images are addressed by their actual SHA-256 and never overwritten. The four
generated metadata files are replaced atomically after reference validation.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import struct
import sys
from urllib.parse import parse_qs, parse_qsl, urlsplit
import uuid


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp"}
NOTE_ID = re.compile(r"^[0-9a-fA-F]{24}$")
SAFE_FIELDS = (
    "id", "collection", "note_id", "title", "author", "category", "query",
    "captured_at", "likes", "likes_text", "source_url", "sha256", "image",
    "width", "height", "source_method", "evidence_status",
)
PRIVATE_MARKERS = re.compile(
    r"(?i)xsec_token|xsec_source|sns-webpic|xhscdn\.com|"
    r"(?:r2\.dev|r2\.cloudflarestorage\.com)|"
    r"(?<![A-Z0-9])[A-Z]:[\\/]|"
    r"(?<![\\/])\\\\[^\\/\s]+\\[^\\/\s]+|"
    r"(?<![A-Z0-9:/])/(?:home|Users|root|private|tmp|mnt|media)(?:/|$)|"
    r"(?<![A-Z0-9:/])/var/(?:home|folders)(?:/|$)|"
    r"<\s*(?:html|script)\b|"
    r"(?:cookie|authorization|api[_-]?key|secret)[\s\"']*[:=]"
)
TEXT_URL = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
PRIVATE_QUERY_KEYS = {
    "token", "signature", "sig", "sign", "auth", "authorization",
    "access_token", "refresh_token", "api_key", "apikey", "secret",
    "credential", "credentials", "xsec_token", "xsec_source",
}


def read_json(path: Path):
    with path.open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def read_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8-sig") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"Expected object in {path.name}:{line_number}")
            rows.append(row)
    return rows


def digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def image_metadata(path: Path) -> tuple[str, int, int]:
    """Read actual format and dimensions from PNG/JPEG/WebP/GIF/BMP headers."""
    with path.open("rb") as handle:
        header = handle.read(32)
        if header.startswith(b"\x89PNG\r\n\x1a\n") and header[12:16] == b"IHDR":
            width, height = struct.unpack(">II", header[16:24])
            return "png", width, height
        if header[:6] in {b"GIF87a", b"GIF89a"}:
            return "gif", *struct.unpack("<HH", header[6:10])
        if header.startswith(b"BM") and len(header) >= 26:
            dib_size = struct.unpack("<I", header[14:18])[0]
            if dib_size == 12:
                return "bmp", *struct.unpack("<HH", header[18:22])
            width, height = struct.unpack("<ii", header[18:26])
            return "bmp", abs(width), abs(height)
        if header.startswith(b"RIFF") and header[8:12] == b"WEBP":
            handle.seek(12)
            while True:
                chunk_header = handle.read(8)
                if len(chunk_header) != 8:
                    break
                kind = chunk_header[:4]
                size = struct.unpack("<I", chunk_header[4:])[0]
                payload_start = handle.tell()
                payload = handle.read(min(size, 16))
                if kind == b"VP8X" and len(payload) >= 10:
                    width = int.from_bytes(payload[4:7], "little") + 1
                    height = int.from_bytes(payload[7:10], "little") + 1
                    return "webp", width, height
                if kind == b"VP8L" and len(payload) >= 5 and payload[0] == 0x2F:
                    bits = int.from_bytes(payload[1:5], "little")
                    return "webp", (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
                if kind == b"VP8 " and len(payload) >= 10 and payload[3:6] == b"\x9d\x01\x2a":
                    width, height = struct.unpack("<HH", payload[6:10])
                    return "webp", width & 0x3FFF, height & 0x3FFF
                handle.seek(payload_start + size + (size & 1))
        if header.startswith(b"\xff\xd8"):
            handle.seek(2)
            sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                   0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
            while True:
                byte = handle.read(1)
                if not byte:
                    break
                if byte != b"\xff":
                    continue
                marker = handle.read(1)
                while marker == b"\xff":
                    marker = handle.read(1)
                if not marker:
                    break
                code = marker[0]
                if code in {0x00, 0x01, 0xD8} or 0xD0 <= code <= 0xD7:
                    continue
                if code in {0xD9, 0xDA}:
                    break
                size_bytes = handle.read(2)
                if len(size_bytes) != 2:
                    break
                size = struct.unpack(">H", size_bytes)[0]
                if size < 2:
                    break
                if code in sof:
                    data = handle.read(5)
                    if len(data) == 5:
                        height, width = struct.unpack(">HH", data[1:5])
                        return "jpg", width, height
                    break
                handle.seek(size - 2, 1)
    raise ValueError(f"Unsupported or invalid image header: {path.name}")


def has_private_fragment(text: str) -> bool:
    if PRIVATE_MARKERS.search(text):
        return True
    for match in TEXT_URL.finditer(text):
        try:
            query = urlsplit(match.group()).query
            for key, _ in parse_qsl(query.replace(";", "&"), keep_blank_values=True,
                                    max_num_fields=1000):
                key = key.casefold().replace("-", "_")
                if (key in PRIVATE_QUERY_KEYS or key.startswith("x_amz_")
                        or key.startswith("x_goog_")):
                    return True
        except ValueError:
            # An invalid or excessively large URL is unsuitable public metadata.
            return True
    return False


def safe_text(value) -> str:
    if value is None:
        return ""
    if not isinstance(value, (str, int, float)):
        return ""
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value)).strip()
    if has_private_fragment(text):
        # Never copy sensitive URL fragments, credential-shaped text, or HTML.
        return "[redacted unsafe source text]"
    return text


def author_name(value) -> str:
    if isinstance(value, dict):
        for key in ("name", "nickname", "nickName", "displayName"):
            if value.get(key):
                return safe_text(value[key])
        return ""
    return safe_text(value)


def likes_integer(value) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return max(0, int(value))
    text = str(value).strip().replace(",", "").replace("+", "")
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([万亿kKmM]?)", text)
    if not match:
        return None
    multipliers = {"": 1, "万": 10000, "亿": 100000000,
                   "k": 1000, "K": 1000, "m": 1000000, "M": 1000000}
    return int(float(match[1]) * multipliers[match[2]])


def snapshot_time(row: dict) -> str:
    evidence = row.get("evidence") or {}
    value = row.get("capturedAt") or evidence.get("capturedAt") or ""
    text = safe_text(value)
    if text:
        datetime.fromisoformat(text.replace("Z", "+00:00"))
    return text


def time_key(row: dict) -> tuple[datetime, datetime]:
    minimum = datetime.min.replace(tzinfo=timezone.utc)

    def parsed(value):
        if not value:
            return minimum
        result = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)
        return result.astimezone(timezone.utc)

    return parsed(snapshot_time(row)), parsed(row.get("recordedAt"))


def source_query(row: dict) -> str:
    evidence = row.get("evidence") or {}
    explicit = row.get("query") or evidence.get("query")
    if explicit:
        return safe_text(explicit)
    # Parse only the query phrase. Never retain the page URL or other parameters.
    page_url = evidence.get("pageUrl") or ""
    if isinstance(page_url, str):
        parameters = parse_qs(urlsplit(page_url).query)
        for key in ("keyword", "query", "q"):
            if parameters.get(key):
                return safe_text(parameters[key][0])
    return ""


def checked_note_id(value) -> str:
    value = str(value or "").lower()
    if not NOTE_ID.fullmatch(value):
        raise ValueError("Source record has an invalid public note ID")
    return value


def resolve_source_file(root: Path, value: str) -> Path:
    candidate = Path(value)
    if not candidate.is_absolute():
        candidate = root / candidate
    candidate = candidate.resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ValueError("Source image reference leaves its source library")
    return candidate


def checked_output_path(output: Path, target: Path) -> Path:
    """Reject existing symlinks/junctions that escape the resolved output root."""
    output_root = output.resolve()
    resolved = target.resolve()
    if resolved == output_root or not resolved.is_relative_to(output_root):
        raise ValueError("Output target leaves the output directory")
    return target


def create_output_directory(output: Path, directory: Path) -> Path:
    checked_output_path(output, directory)
    directory.mkdir(parents=True, exist_ok=True)
    checked_output_path(output, directory)
    return directory


def collect_inventory(libraries: dict[str, Path], output: Path):
    inventory = {}
    source_map = {}
    copied = existing = 0
    # Check before any copy, including when an existing parent is a junction.
    checked_output_path(output, output / "assets" / "reference-covers")
    for collection, root in libraries.items():
        image_root = root / "images"
        if not image_root.is_dir():
            raise ValueError(f"Missing images directory for {collection}")
        for source in sorted(image_root.rglob("*")):
            if not source.is_file() or source.suffix.lower() not in IMAGE_EXTENSIONS:
                continue
            source = resolve_source_file(root, str(source))
            sha = digest_file(source)
            extension, width, height = image_metadata(source)
            if width <= 0 or height <= 0:
                raise ValueError(f"Invalid image dimensions: {source.name}")
            relative = f"assets/reference-covers/{sha[:2]}/{sha}.{extension}"
            record = inventory.get(sha)
            if record is None:
                record = {"sha256": sha, "image": relative,
                          "bytes": source.stat().st_size, "width": width,
                          "height": height, "collections": set(),
                          "primary_count": 0, "history_count": 0}
                inventory[sha] = record
                destination = checked_output_path(output, output / relative)
                create_output_directory(output, destination.parent)
                checked_output_path(output, destination)
                if destination.exists():
                    if not destination.is_file() or digest_file(destination) != sha:
                        raise ValueError(f"Refusing to overwrite conflicting image: {relative}")
                    existing += 1
                else:
                    # Exclusive creation prevents accidental overwrite on a repeated run.
                    checked_output_path(output, destination)
                    with source.open("rb") as incoming, destination.open("xb") as outgoing:
                        shutil.copyfileobj(incoming, outgoing, 1024 * 1024)
                    if digest_file(destination) != sha:
                        raise ValueError(f"Copied image failed SHA-256 verification: {relative}")
                    copied += 1
            record["collections"].add(collection)
            source_map[(collection, str(source))] = sha
    return inventory, source_map, copied, existing


def normalized_record(collection: str, row: dict, root: Path, inventory: dict,
                      source_map: dict, *, allow_failed=False) -> dict:
    note = checked_note_id(row.get("noteId"))
    sha = None
    if row.get("file"):
        source = resolve_source_file(root, row["file"])
        sha = source_map.get((collection, str(source)))
        if sha is None:
            raise ValueError(f"Source record references an uninventoried file for {collection}:{note}")
        expected = row.get("sha256")
        if expected and expected.lower() != sha:
            raise ValueError(f"Source SHA-256 mismatch for {collection}:{note}")
    if sha is None and not allow_failed:
        raise ValueError(f"Current record has no downloaded image: {collection}:{note}")
    image = inventory.get(sha) if sha else None
    counts = row.get("counts") or {}
    evidence = row.get("evidence") or {}
    likes = likes_integer(counts.get("likes"))
    likes_text = safe_text(evidence.get("likeText"))
    if not likes_text and likes is not None:
        likes_text = str(likes)
    return {
        "id": f"{collection}:{note}", "collection": collection, "note_id": note,
        "title": safe_text(row.get("title")), "author": author_name(row.get("author")),
        "category": safe_text(row.get("category")), "query": source_query(row),
        "captured_at": snapshot_time(row), "likes": likes, "likes_text": likes_text,
        "source_url": f"https://www.xiaohongshu.com/explore/{note}",
        "sha256": sha, "image": image["image"] if image else None,
        "width": image["width"] if image else None,
        "height": image["height"] if image else None,
        "source_method": safe_text(row.get("sourceMethod")),
        "evidence_status": "captured_snapshot" if image else "download_failed",
    }


def snapshot_identity(row: dict) -> tuple:
    return row["collection"], row["note_id"], row["captured_at"], row["sha256"]


def build_records(libraries, inventory, source_map):
    raw_sources = {name: read_jsonl(path / "sources.jsonl")
                   for name, path in libraries.items()}
    catalog = []
    general_catalog = read_json(libraries["general"] / "catalog.json")["items"]
    general_by_image = defaultdict(list)
    for row in raw_sources["general"]:
        general_by_image[(row.get("noteId"), row.get("sha256"))].append(row)
    for item in general_catalog:
        source = dict(item["source"])
        download = dict(item["download"])
        matching = general_by_image.get((source.get("noteId"), download.get("sha256")), [])
        # Catalog is authoritative; a matching source fills only missing metadata.
        merged = dict(max(matching, key=time_key)) if matching else {}
        merged.update(source)
        merged.update(download)
        if (source.get("evidence") or {}).get("capturedAt"):
            merged["capturedAt"] = source["evidence"]["capturedAt"]
        catalog.append(normalized_record("general", merged, libraries["general"],
                                         inventory, source_map))

    ai_manifest = read_json(libraries["ai"] / "manifest.json")
    active_ids = {checked_note_id(value) for value in ai_manifest["activeNoteIds"]}
    latest = {}
    for row in raw_sources["ai"]:
        note = checked_note_id(row.get("noteId"))
        if note in active_ids and (note not in latest or time_key(row) >= time_key(latest[note])):
            latest[note] = row
    if set(latest) != active_ids:
        raise ValueError("Some current AI note IDs have no source snapshot")
    for note in sorted(latest):
        row = latest[note]
        if row.get("status") != "success":
            raise ValueError(f"Current AI snapshot is not a successful download: ai:{note}")
        catalog.append(normalized_record("ai", row, libraries["ai"], inventory, source_map))

    catalog.sort(key=lambda row: row["id"])
    ids = [row["id"] for row in catalog]
    if len(ids) != len(set(ids)):
        raise ValueError("Current catalog contains duplicate collection/note IDs")
    current_identities = {snapshot_identity(row) for row in catalog}
    current_notes = {row["id"] for row in catalog}
    history_by_identity = {}
    for collection, rows in raw_sources.items():
        for raw in sorted(rows, key=time_key):
            historical = normalized_record(collection, raw, libraries[collection],
                                           inventory, source_map, allow_failed=True)
            identity = snapshot_identity(historical)
            if identity in current_identities:
                continue
            if historical["sha256"] is None:
                reason = "download_failed"
            elif historical["id"] not in current_notes:
                reason = "inactive_note"
            else:
                reason = "non_current_snapshot"
            historical["evidence_status"] = (
                "download_failed" if historical["sha256"] is None else "historical_snapshot")
            historical["reason"] = reason
            history_by_identity[identity] = historical
    history = sorted(history_by_identity.values(),
                     key=lambda row: (row["id"], row["captured_at"], row["sha256"] or ""))
    for row in catalog:
        inventory[row["sha256"]]["primary_count"] += 1
    for row in history:
        if row["sha256"]:
            inventory[row["sha256"]]["history_count"] += 1
    return catalog, history, raw_sources


def capture_range(rows: list[dict]) -> dict:
    values = sorted(row["captured_at"] for row in rows if row["captured_at"])
    return {"first": values[0] if values else None, "last": values[-1] if values else None}


def statistics(catalog, history, inventory, raw_sources, verified_date):
    groups = {}
    primary_sets = {}
    note_sets = {}
    inventory_sets = {}
    for collection in ("general", "ai"):
        current = [row for row in catalog if row["collection"] == collection]
        old = [row for row in history if row["collection"] == collection]
        primary = {row["sha256"] for row in current}
        note_ids = {row["note_id"] for row in current}
        owned = {sha for sha, image in inventory.items() if collection in image["collections"]}
        primary_sets[collection], note_sets[collection], inventory_sets[collection] = primary, note_ids, owned
        likes = [row["likes"] for row in current if row["likes"] is not None]
        groups[collection] = {
            "current_records": len(current), "unique_notes": len(note_ids),
            "current_unique_images": len(primary), "inventory_images": len(owned),
            "non_current_inventory_images": len(owned - primary),
            "history_records": len(old), "history_unique_images": len({row["sha256"] for row in old if row["sha256"]}),
            "raw_source_rows": len(raw_sources[collection]),
            "categories": dict(sorted(Counter(row["category"] for row in current).items())),
            "captured_at": capture_range(current),
            "minimum_captured_visible_likes": min(likes) if likes else None,
            "records_with_captured_visible_likes": len(likes),
            "inventory_bytes": sum(inventory[sha]["bytes"] for sha in owned),
        }
    primary_all = set.union(*primary_sets.values())
    return {
        "schema_version": 1,
        "local_verified_date": verified_date,
        "verification_timezone": "Asia/Shanghai",
        "metrics_notice": "Likes are historical visible capture snapshots, not live metrics or an official platform-wide ranking.",
        "rights_notice": "Reference covers remain third-party material; inclusion is not a grant of rights to republish a source cover as original work.",
        "primary_selection": {
            "general": "Authoritative source catalog, one record per note ID.",
            "ai": "Active note IDs, latest capture snapshot per note; successful current downloads only.",
            "history": "Non-current source snapshots; excluded from current recommendation catalog.",
            "inventory": "All source inventory files, globally deduplicated by actual SHA-256.",
        },
        "collections": groups,
        "intersections": {
            "current_note_ids": len(note_sets["general"] & note_sets["ai"]),
            "current_image_sha256": len(primary_sets["general"] & primary_sets["ai"]),
            "inventory_image_sha256": len(inventory_sets["general"] & inventory_sets["ai"]),
        },
        "totals": {
            "current_records": len(catalog),
            "unique_current_note_ids": len(set.union(*note_sets.values())),
            "current_unique_images": len(primary_all),
            "inventory_unique_images": len(inventory),
            "history_records": len(history),
            "history_only_inventory_images": len(set(inventory) - primary_all),
            "inventory_bytes": sum(row["bytes"] for row in inventory.values()),
            "current_image_bytes": sum(inventory[sha]["bytes"] for sha in primary_all),
        },
        "validation": {"missing_current_image_references": 0, "sha256_mismatches": 0},
    }


def validate_public_data(catalog, history, inventory_rows, output):
    current_ids = set()
    for rows, historical in ((catalog, False), (history, True)):
        expected = set(SAFE_FIELDS) | ({"reason"} if historical else set())
        for row in rows:
            if set(row) != expected:
                raise ValueError("Normalized record does not match the fixed public schema")
            if not historical:
                if row["id"] in current_ids:
                    raise ValueError("Duplicate current ID")
                current_ids.add(row["id"])
            expected_url = f"https://www.xiaohongshu.com/explore/{row['note_id']}"
            if row["source_url"] != expected_url:
                raise ValueError("Source URL is not a canonical public note URL")
            if has_private_fragment(json.dumps(row, ensure_ascii=False)):
                raise ValueError("Unsafe source fragment in normalized metadata")
    # Hash every published image, including every current catalog reference.
    for row in inventory_rows:
        path = output / row["image"]
        if not path.is_file() or digest_file(path) != row["sha256"]:
            raise ValueError(f"Published reference failed existence/SHA check: {row['image']}")
        if path.stat().st_size != row["bytes"]:
            raise ValueError("Published image byte size mismatch")
    known = {row["sha256"]: row["image"] for row in inventory_rows}
    for row in catalog + history:
        if row["sha256"] is not None and known.get(row["sha256"]) != row["image"]:
            raise ValueError("Normalized record does not match published inventory")


def atomic_metadata(output: Path, files: dict[str, str]):
    data_dir = create_output_directory(output, output / "data")
    temporary = []
    try:
        for name, content in files.items():
            # Select and check the exact temp and final paths before creating a file.
            destination = checked_output_path(output, data_dir / name)
            source = checked_output_path(output, data_dir / f".{name}.{uuid.uuid4().hex}.tmp")
            checked_output_path(output, source)
            with source.open("x", encoding="utf-8", newline="\n") as handle:
                temporary.append((source, destination))
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
        for source, destination in temporary:
            checked_output_path(output, source)
            checked_output_path(output, destination)
            os.replace(source, destination)
    finally:
        for source, _ in temporary:
            if source.exists():
                checked_output_path(output, source)
                source.unlink()


def jsonl(rows):
    return "".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n" for row in rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--general", type=Path, required=True, help="Source xhs-cover-library directory (read-only)")
    parser.add_argument("--ai", type=Path, required=True, help="Source xhs-ai-library directory (read-only)")
    parser.add_argument("--output", type=Path, required=True, help="Destination video-cover-studio skill directory")
    parser.add_argument("--verified-date", default=datetime.now(timezone(timedelta(hours=8))).date().isoformat(),
                        help="Local verification date YYYY-MM-DD, separate from capture timestamps")
    args = parser.parse_args(argv)
    datetime.strptime(args.verified_date, "%Y-%m-%d")
    libraries = {"general": args.general.resolve(), "ai": args.ai.resolve()}
    output = args.output.resolve()
    for root in libraries.values():
        if output == root or output.is_relative_to(root) or root.is_relative_to(output):
            raise ValueError("Source and destination directories must be separate")
    checked_output_path(output, output / "data")
    checked_output_path(output, output / "assets" / "reference-covers")
    inventory, source_map, copied, existing = collect_inventory(libraries, output)
    catalog, history, raw_sources = build_records(libraries, inventory, source_map)
    inventory_rows = []
    for sha in sorted(inventory):
        row = dict(inventory[sha])
        row["collections"] = sorted(row["collections"])
        inventory_rows.append(row)
    validate_public_data(catalog, history, inventory_rows, output)
    summary = statistics(catalog, history, inventory, raw_sources, args.verified_date)
    atomic_metadata(output, {
        "catalog.jsonl": jsonl(catalog), "inventory.jsonl": jsonl(inventory_rows),
        "history.jsonl": jsonl(history),
        "collections.json": json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
    })
    report = {"result": "verified", "copied_images": copied,
              "verified_existing_images": existing, "collections": summary["collections"],
              "intersections": summary["intersections"], "totals": summary["totals"],
              "validation": summary["validation"]}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"Corpus build failed: {error}", file=sys.stderr)
        raise SystemExit(1)
