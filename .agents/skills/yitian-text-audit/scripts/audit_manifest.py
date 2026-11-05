"""Read-only audit records: inventory, numbered prose and evidence validation.

Standard library only. No file writes, network, model calls or literary verdicts.
A valid coverage record is NOT proof that anyone actually read the manuscript.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
PROJECT = "wessfewf/songqingshu2"
STATUSES = {"unread", "partial", "reviewed"}
ISSUE_STATUSES = {"confirmed", "suspected", "suggestion", "resolved", "rejected", "accepted_risk"}
SOURCE_PATHS = (
    "正文/manifest.json", "AGENTS.md", "创作工作流.md",
    "当前创作快照.md", "project/01_原著核验.md",
    "project/02_人物与武学原著核验规则.md", "project/canon-source-index.json",
    "tracking/人物与知情.md", "tracking/武学与奖励.md", "tracking/伤势与物件.md",
)


def safe_file(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise ValueError("Expected a repository-relative POSIX file path")
    name = PurePosixPath(relative)
    if name.is_absolute() or any(p in {"..", ".git"} for p in name.parts):
        raise ValueError(f"Unsafe path: {relative}")
    root = root.resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing or external file: {relative}")
    return path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def head(root: Path) -> str | None:
    try:
        top = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            stderr=subprocess.DEVNULL, text=True, timeout=5,
        ).strip()
        if Path(top).resolve() != root.resolve():
            return None
        return subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            stderr=subprocess.DEVNULL, text=True, timeout=5,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def prepare(root: Path, start: int = 1, end: int | None = None, batch_size: int = 8) -> dict[str, Any]:
    root = root.resolve()
    manifest = load(safe_file(root, "正文/manifest.json"))
    if not isinstance(manifest, dict) or manifest.get("project") != PROJECT:
        raise ValueError("Expected wessfewf/songqingshu2 manifest")
    if manifest.get("schema_version") != 1 or manifest.get("archive_status") != "authorized_current":
        raise ValueError("Expected current authorized rewrite manifest")
    rows = manifest.get("chapters")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Manifest contains no formal chapters")
    if type(manifest.get("last_archived_chapter")) is not int or manifest["last_archived_chapter"] != len(rows):
        raise ValueError("last_archived_chapter mismatch")
    if any(not isinstance(row, dict) or type(row.get("number")) is not int for row in rows):
        raise ValueError("Invalid chapter record")
    rows = sorted(rows, key=lambda row: row["number"])
    if [row["number"] for row in rows] != list(range(1, len(rows) + 1)):
        raise ValueError("Chapter numbers must be unique and contiguous from 1")
    if end is None:
        end = len(rows)
    if any(type(v) is not int for v in (start, end, batch_size)):
        raise ValueError("Range and batch size must be integers")
    if batch_size < 1 or not 1 <= start <= end <= len(rows):
        raise ValueError("Invalid range or batch size")
    seen: set[Path] = set()
    chapters = []
    for row in rows:
        path = safe_file(root, row.get("path"))
        if not path.is_relative_to(root / "正文") or path.suffix.lower() not in {".md", ".txt"}:
            raise ValueError("Manuscript must be a text file under 正文")
        if path in seen:
            raise ValueError("Duplicate manuscript path")
        seen.add(path)
        if row.get("status") != "authorized_current":
            raise ValueError("Manifest contains an unauthorized chapter")
        if not start <= row["number"] <= end:
            continue
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != row.get("sha256"):
            raise ValueError(f"Manifest hash mismatch: {row['path']}")
        text = raw.decode("utf-8-sig")
        if not text.strip():
            raise ValueError(f"Empty manuscript: {row['path']}")
        chapters.append({
            "chapter": row["number"], "path": row["path"], "sha256": digest,
            "line_count": len(text.splitlines()),
            "batch": (row["number"] - start) // batch_size + 1,
            "read_status": "unread", "read_ranges": [], "review_note": "",
        })
    for required in ("正文/manifest.json", "AGENTS.md", "创作工作流.md"):
        safe_file(root, required)
    sources = {p: sha(safe_file(root, p)) for p in SOURCE_PATHS if (root / p).is_file()}
    return {
        "schema_version": 1, "project": PROJECT, "base_commit": head(root),
        "start": start, "end": end, "batch_size": batch_size,
        "sources": sources, "chapters": chapters, "findings": [],
        "notice": "Prepared is unread. Records cannot certify reading or literary quality.",
    }


def covers_all(ranges: Any, total: int) -> bool:
    if not isinstance(ranges, list):
        raise ValueError("read_ranges must be a list")
    checked = []
    for span in ranges:
        if (not isinstance(span, list) or len(span) != 2
                or any(type(n) is not int for n in span)
                or not 1 <= span[0] <= span[1] <= total):
            raise ValueError("Invalid physical-line range")
        checked.append(span)
    next_line = 1
    for first, last in sorted(checked):
        if first > next_line:
            return False
        next_line = max(next_line, last + 1)
    return next_line == total + 1


def verify(root: Path, state: Any, require_complete: bool = False) -> dict[str, Any]:
    errors: list[str] = []
    completed = 0
    try:
        if not isinstance(state, dict) or state.get("schema_version") != 1 or state.get("project") != PROJECT:
            raise ValueError("Invalid audit state schema/project")
        current = prepare(root, state["start"], state["end"], state["batch_size"])
        if state.get("sources") != current["sources"]:
            errors.append("Source fingerprints changed or are incomplete; use the pinned version or re-review dependencies")
        records = state.get("chapters")
        if not isinstance(records, list) or len(records) != len(current["chapters"]):
            raise ValueError("Chapter coverage list is incomplete")
        for row, expected in zip(records, current["chapters"]):
            label = f"chapter {expected['chapter']}"
            if not isinstance(row, dict):
                errors.append(f"{label}: invalid record")
                continue
            if any(row.get(k) != expected[k] for k in ("chapter", "path", "sha256", "line_count", "batch")):
                errors.append(f"{label}: identity/hash/length/batch differs")
            try:
                full = covers_all(row.get("read_ranges"), expected["line_count"])
            except ValueError as exc:
                errors.append(f"{label}: {exc}")
                full = False
            status = row.get("read_status")
            note = row.get("review_note")
            if status not in STATUSES:
                errors.append(f"{label}: invalid read_status")
            if status == "unread" and row.get("read_ranges"):
                errors.append(f"{label}: unread record contains read ranges")
            if status == "reviewed":
                if not full or not isinstance(note, str) or not note.strip():
                    errors.append(f"{label}: reviewed requires full coverage and review_note")
                else:
                    completed += 1
        findings = state.get("findings", [])
        if not isinstance(findings, list):
            raise ValueError("findings must be a list")
        seen: set[str] = set()
        for issue in findings:
            if not isinstance(issue, dict):
                errors.append("Invalid finding")
                continue
            identity = issue.get("id")
            if not isinstance(identity, str) or not identity.strip() or identity in seen:
                errors.append("Finding IDs must be nonempty and unique")
            else:
                seen.add(identity)
            if issue.get("severity") not in {"P0", "P1", "P2"} or issue.get("status") not in ISSUE_STATUSES:
                errors.append(f"{identity}: invalid severity/status")
            if not isinstance(issue.get("issue"), str) or not issue["issue"].strip():
                errors.append(f"{identity}: missing issue description")
            evidence = issue.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                errors.append(f"{identity}: evidence required")
                continue
            for item in evidence:
                try:
                    if not isinstance(item, dict):
                        raise ValueError("Invalid evidence record")
                    path = safe_file(root, item.get("path"))
                    if sha(path) != item.get("sha256"):
                        raise ValueError("Evidence hash changed")
                    lines = path.read_text(encoding="utf-8-sig").splitlines()
                    first, last = item.get("line_start"), item.get("line_end")
                    if type(first) is not int or type(last) is not int or not 1 <= first <= last <= len(lines):
                        raise ValueError("Evidence line range invalid")
                    quote = item.get("quote")
                    if not isinstance(quote, str) or not quote.strip() or quote not in "\n".join(lines[first-1:last]):
                        raise ValueError("Quote does not occur in the declared line range")
                except (OSError, ValueError, UnicodeError, TypeError) as exc:
                    errors.append(f"{identity}: {exc}")
        if require_complete and completed != len(records):
            errors.append("Requested complete review, but some chapters are unread/partial")
        total = len(records)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        errors.append(str(exc))
        total = 0
    return {
        "structure_ok": not errors, "recorded_reviewed_chapters": completed,
        "recorded_complete": bool(total) and completed == total and not errors,
        "semantic_review_certified": False, "errors": errors,
    }


def read_chapter(root: Path, state: dict[str, Any], chapter: int) -> str:
    result = verify(root, state)
    if not result["structure_ok"]:
        raise ValueError("Invalid or stale state: " + "; ".join(result["errors"]))
    row = next((r for r in state["chapters"] if r["chapter"] == chapter), None)
    if row is None:
        raise ValueError("Chapter is outside the requested audit range")
    text = safe_file(root, row["path"]).read_text(encoding="utf-8-sig")
    header = f"{row['path']} | sha256={row['sha256']} | lines={row['line_count']}"
    return header + "\n" + "\n".join(f"{n:05d}\t{line}" for n, line in enumerate(text.splitlines(), 1))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["prepare", "read", "verify"])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int)
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--state", type=Path)
    parser.add_argument("--chapter", type=int)
    parser.add_argument("--require-complete", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            output = prepare(args.root, args.start, args.end, args.batch_size)
        else:
            if args.state is None:
                raise ValueError("--state is required")
            state = load(args.state)
            if args.command == "read":
                if args.chapter is None:
                    raise ValueError("--chapter is required")
                print(read_chapter(args.root, state, args.chapter))
                return 0
            output = verify(args.root, state, args.require_complete)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0 if output.get("structure_ok", True) else 2
    except (OSError, ValueError, UnicodeError, KeyError, TypeError) as exc:
        print(json.dumps({"structure_ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
