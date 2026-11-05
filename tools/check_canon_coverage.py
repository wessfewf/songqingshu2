"""Read-only canon-evidence gate for songqingshu2; checks structure and file fingerprints, not literary truth."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE_INDEX = "project/canon-source-index.json"
CATEGORIES = ("actor", "faction", "relationship", "martial", "object", "information", "timeline", "aftermath")
DISPOSITIONS = {"onscreen", "offstage", "deferred", "altered", "cancelled", "not_applicable"}
REQUIRED_DEPS = ("正文/manifest.json", "当前创作快照.md")
LIMITS = "本程序仅检查来源与回执字段、八类原著覆盖记录和文件指纹，不能证明原文确已阅读、事实判断正确或独立审读实际发生。"


def safe(root: Path, path: str) -> Path:
    if not isinstance(path, str) or not path.strip() or Path(path).is_absolute():
        raise ValueError("invalid relative path")
    root = root.resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root):
        raise ValueError("path escapes repository")
    return target


def read_json(path: Path) -> dict:
    def pairs(seq):
        data = {}
        for key, val in seq:
            if key in data:
                raise ValueError("duplicate JSON key: " + key)
            data[key] = val
        return data
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs)
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object")
    return data


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def valid_text(value) -> bool:
    return isinstance(value, str) and len(value.strip()) >= 2 and value.strip().lower() not in {"todo", "tbd", "待填", "待核", "none"}


def source_index(root: Path):
    errors = []
    data = read_json(safe(root, SOURCE_INDEX))
    if data.get("schema_version") != 1 or data.get("work") != "倚天屠龙记":
        errors.append("source index must identify original 倚天屠龙记")
    status = data.get("source_status")
    if status not in {"missing_original", "available", "reviewed"}:
        errors.append("source_status invalid")
    entries = data.get("evidence")
    if not isinstance(entries, list):
        errors.append("evidence must be a list")
        entries = []
    ids = set()
    for entry in entries:
        if not isinstance(entry, dict):
            errors.append("evidence row must be object")
            continue
        ident = entry.get("id")
        if not valid_text(ident) or ident in ids:
            errors.append("evidence ID missing or duplicate")
        else:
            ids.add(ident)
        if entry.get("grade") not in {"A", "B", "C", "D"}:
            errors.append("evidence grade must be A/B/C/D")
        if not valid_text(entry.get("locator")) or not valid_text(entry.get("claim")):
            errors.append("evidence requires source locator and claim")
        if entry.get("grade") == "A" and entry.get("source_kind") != "original_text":
            errors.append("grade A requires original_text source")
    ready = status == "reviewed" and valid_text(data.get("edition")) and valid_text(data.get("source_location")) and any(
        isinstance(x, dict) and x.get("grade") == "A" and x.get("source_kind") == "original_text" for x in entries
    )
    return data, ids, errors, ready


def check_review(root: Path, review_path: str, plan_path: str) -> dict:
    errors, blockers = [], []
    try:
        root = root.resolve()
        data = read_json(safe(root, review_path))
        index, source_ids, src_errors, ready = source_index(root)
        errors.extend(src_errors)
        if not ready:
            blockers.append("original text and edition not yet verified; source index remains pending")
        plan = safe(root, plan_path)
        if data.get("schema_version") != 1 or data.get("status") not in {"pending", "blocked", "ready"}:
            errors.append("review schema/version/status invalid")
        target = data.get("target")
        if not isinstance(target, dict) or target.get("path") != plan_path or target.get("sha256") != sha(plan):
            blockers.append("review target path or SHA256 is stale")
        if data.get("source_index_sha256") != sha(safe(root, SOURCE_INDEX)):
            blockers.append("source index SHA256 is stale")
        dep = data.get("dependencies")
        if not isinstance(dep, dict):
            dep = {}
            errors.append("dependencies must be a mapping")
        for path in REQUIRED_DEPS:
            if dep.get(path) != sha(safe(root, path)):
                blockers.append("missing or stale dependency: " + path)
        evidence = data.get("evidence_ids")
        if not isinstance(evidence, list) or not evidence:
            blockers.append("no verified original evidence IDs attached")
            evidence = []
        evidence_by_id = {x.get("id"): x for x in index.get("evidence", []) if isinstance(x, dict)}
        for ident in evidence:
            if ident not in source_ids or evidence_by_id.get(ident, {}).get("grade") != "A":
                blockers.append("not a verified original-text A evidence: " + str(ident))
        coverage = data.get("coverage")
        if not isinstance(coverage, list):
            coverage = []
            errors.append("coverage must be a list")
        seen = set()
        plan_text = plan.read_text(encoding="utf-8-sig")
        for item in coverage:
            if not isinstance(item, dict):
                errors.append("coverage row must be object")
                continue
            kind = item.get("kind")
            if kind not in CATEGORIES or kind in seen:
                errors.append("coverage category invalid or duplicate: " + str(kind))
                continue
            seen.add(kind)
            if item.get("disposition") not in DISPOSITIONS:
                blockers.append("unresolved coverage: " + kind)
            if not valid_text(item.get("reason")):
                blockers.append("missing coverage reason: " + kind)
            if item.get("disposition") in {"onscreen", "offstage", "altered"} and (
                not valid_text(item.get("plan_anchor")) or item["plan_anchor"] not in plan_text
            ):
                blockers.append("no locatable plan anchor: " + kind)
            if item.get("disposition") == "deferred" and not valid_text(item.get("recheck_trigger")):
                blockers.append("deferred without trigger: " + kind)
        for kind in CATEGORIES:
            if kind not in seen:
                blockers.append("coverage missing: " + kind)
        if data.get("blockers"):
            blockers.append("review still has declared blockers")
        reviewer = data.get("reviewer")
        if not isinstance(reviewer, dict) or not reviewer.get("source_first") or reviewer.get("verdict") != "pass":
            blockers.append("source-first semantic review not recorded as pass")
        elif data.get("major_change") and reviewer.get("mode") != "independent":
            blockers.append("major change requires actual independent review")
        if data.get("status") != "ready":
            blockers.append("review not marked ready")
        return {"ok": not errors and not blockers, "releasable": not errors and not blockers,
                "errors": errors, "blockers": blockers, "review": review_path, "limits": LIMITS}
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "blockers": blockers,
                "review": review_path, "limits": LIMITS}


def check_plan(root: Path, plan_path: str | None = None) -> dict:
    root = root.resolve()
    if not plan_path:
        return {"ok": False, "releasable": False, "errors": [],
                "blockers": ["--plan required; stage outline is not an executable chapter card"], "limits": LIMITS}
    try:
        content = safe(root, plan_path).read_text(encoding="utf-8-sig")
        refs = re.findall(r"(?m)^canon-review:\s*(\S+\.json)\s*$", content)
        if len(refs) != 1:
            raise ValueError("chapter card needs exactly one canon-review: path.json line")
        return check_review(root, refs[0], plan_path)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "blockers": [], "limits": LIMITS}


def lint(root: Path) -> dict:
    try:
        data, ids, errors, ready = source_index(root)
        return {"ok": not errors, "errors": errors, "source_status": data.get("source_status"),
                "source_ready": ready, "verified_claims": len(ids), "limits": LIMITS}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"ok": False, "errors": [str(exc)], "source_ready": False, "limits": LIMITS}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan")
    mode.add_argument("--current", action="store_true")
    mode.add_argument("--lint", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    report = lint(args.root) if args.lint else check_plan(args.root, args.plan)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
