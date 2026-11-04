"""Read-only canon coverage release gate; no LLM, network, writes, or literary certification."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DISPOSITIONS = {"onscreen", "offstage", "deferred", "replaced", "cancelled", "not_applicable", "unresolved"}
KINDS = {"actor", "faction", "relationship", "mechanism", "object", "information", "timeline", "aftermath"}
REQUIRED_DEPENDENCIES = ("正文/manifest.json", "tracking/当前状态.md", "project/03_金手指规则.md")
LIMITS = "只验证清单逐项处置、文件指纹与审查记录结构；不证明原著清单完整、解释正确、真实独立审读或作者授权。"


def local(root: Path, value: Any) -> Path:
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
        raise ValueError(f"invalid repository path: {value!r}")
    root = root.resolve()
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"path escapes repository: {value}")
    return path


def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise ValueError(f"JSON object required: {path.name}")
    return data


def digest(path: Path, algorithm: str = "sha256") -> str:
    raw = path.read_bytes()
    if algorithm == "git_blob":
        return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if algorithm != "sha256":
        raise ValueError(f"unsupported digest: {algorithm}")
    return hashlib.sha256(raw).hexdigest()


def filled(value: Any) -> bool:
    return isinstance(value, str) and value.strip().lower() not in {"", "todo", "tbd", "待填", "待核", "无", "none"}


def rows(value: Any, name: str) -> list[dict[str, Any]]:
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{name} must be an object list")
    return value


def inventory_errors(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != 1 or not filled(data.get("id")):
        errors.append("inventory schema_version/id invalid")
    if data.get("status") not in {"seed", "reviewed"}:
        errors.append("inventory status must be seed or reviewed")
    sources = rows(data.get("sources"), "sources")
    items = rows(data.get("items"), "items")
    source_ids = [row.get("id") for row in sources]
    item_ids = [row.get("id") for row in items]
    if not sources or not items or any(not filled(v) for v in source_ids + item_ids):
        errors.append("nonempty sources/items with stable IDs required")
        return errors
    if len(set(source_ids)) != len(source_ids) or len(set(item_ids)) != len(item_ids):
        errors.append("duplicate inventory/source ID")
    for source in sources:
        if not filled(source.get("locator")) or not filled(source.get("source")):
            errors.append(f"source lacks locator/source: {source['id']}")
    for item in items:
        ident = item["id"]
        if item.get("kind") not in KINDS or item.get("priority") not in {"P0", "P1", "P2"}:
            errors.append(f"invalid kind/priority: {ident}")
        refs = item.get("source_ids")
        if not isinstance(refs, list) or not refs or any(ref not in source_ids for ref in refs):
            errors.append(f"invalid evidence references: {ident}")
        if not filled(item.get("baseline")) or not filled(item.get("question")):
            errors.append(f"baseline/question missing: {ident}")
    return errors


def check_review(root: Path, review_path: str, release: bool = True) -> dict[str, Any]:
    """Pending receipts may be structurally valid, but can never release a plan."""
    root = Path(root).resolve()
    errors: list[str] = []
    blockers: list[str] = []
    try:
        data = load(local(root, review_path))
        if data.get("schema_version") != 1 or data.get("status") not in {"pending", "blocked", "ready"}:
            errors.append("review schema_version/status invalid")
        target = data.get("target", {})
        invref = data.get("inventory", {})
        plan_path = local(root, target.get("path"))
        inventory_path = local(root, invref.get("path"))
        plan = plan_path.read_text(encoding="utf-8-sig")
        for label, path, expected in (("plan", plan_path, target.get("sha256")),
                                      ("inventory", inventory_path, invref.get("sha256"))):
            if digest(path) != expected:
                blockers.append(f"stale {label} fingerprint")
        inventory = load(inventory_path)
        config = load(root / "config/project.json")
        if local(root, config.get("canon_inventory_path")) != inventory_path:
            blockers.append("receipt does not use the active source inventory")
        errors.extend(inventory_errors(inventory))
        if inventory.get("status") != "reviewed":
            blockers.append("source inventory has not completed coverage review")
        expected_ids = {row["id"] for row in rows(inventory.get("items"), "items")}
        entries = rows(data.get("coverage"), "coverage")
        ids = [row.get("id") for row in entries]
        if any(not filled(ident) for ident in ids):
            raise ValueError("coverage requires stable item IDs")
        if len(ids) != len(set(ids)):
            errors.append("duplicate coverage ID")
        for ident in sorted(expected_ids - set(ids)):
            blockers.append(f"missing coverage: {ident}")
        for ident in sorted(set(ids) - expected_ids):
            errors.append(f"unknown coverage ID: {ident}")
        for entry in entries:
            ident, choice = entry["id"], entry.get("disposition")
            if choice not in DISPOSITIONS:
                errors.append(f"invalid disposition: {ident}")
            if choice == "unresolved":
                blockers.append(f"unresolved: {ident}")
            if not filled(entry.get("reason")):
                blockers.append(f"reason missing: {ident}")
            # A name count is NOT coverage. Require a locatable plan passage and causal note.
            if choice in {"onscreen", "offstage", "replaced"}:
                anchor = entry.get("plan_anchor")
                if not filled(anchor) or anchor not in plan:
                    blockers.append(f"plan anchor missing: {ident}")
            if choice in {"offstage", "deferred", "replaced", "cancelled", "not_applicable"}:
                if not filled(entry.get("downstream")):
                    blockers.append(f"downstream disposition missing: {ident}")
            if choice == "deferred" and not filled(entry.get("recheck_trigger")):
                blockers.append(f"deferred without recheck trigger: {ident}")
        dependencies = data.get("dependencies")
        if not isinstance(dependencies, dict):
            raise ValueError("dependencies must be a path -> git_blob mapping")
        for path in REQUIRED_DEPENDENCIES:
            if path not in dependencies:
                blockers.append(f"required dependency missing: {path}")
        for path, expected in dependencies.items():
            if digest(local(root, path), "git_blob") != expected:
                blockers.append(f"stale dependency: {path}")
        reviewer = data.get("reviewer", {})
        if not isinstance(reviewer, dict):
            raise ValueError("reviewer must be an object")
        if not filled(data.get("planner_context")):
            blockers.append("planner context missing")
        if reviewer.get("mode") != "fresh_context" or not filled(reviewer.get("context")):
            blockers.append("fresh-context review not recorded")
        elif reviewer["context"] == data.get("planner_context"):
            blockers.append("planner and reviewer contexts are identical")
        if reviewer.get("source_first") is not True:
            blockers.append("source-first enumeration not recorded")
        if reviewer.get("verdict") != "pass":
            blockers.append("semantic review not passed")
        if not filled(reviewer.get("report_path")):
            blockers.append("review report missing")
        elif digest(local(root, reviewer["report_path"])) != reviewer.get("report_sha256"):
            blockers.append("stale review report fingerprint")
        for finding in rows(data.get("findings"), "findings"):
            if finding.get("priority") not in {"P0", "P1", "P2"} or finding.get("status") not in {"open", "resolved", "accepted_risk"}:
                errors.append("invalid finding priority/status")
            if finding.get("priority") in {"P0", "P1"} and finding.get("status") != "resolved":
                blockers.append(f"open blocking finding: {finding.get('id', '?')}")
        if data.get("status") != "ready":
            blockers.append("plan is not marked ready")
        must_release = release or data.get("status") == "ready"
        return {"ok": not errors and (not blockers or not must_release),
                "releasable": not errors and not blockers, "errors": errors,
                "blockers": blockers, "review": review_path, "limits": LIMITS}
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {"ok": False, "releasable": False, "errors": [f"invalid review: {exc}"],
                "blockers": blockers, "review": review_path, "limits": LIMITS}


def check_plan(root: Path, plan_path: str | None = None) -> dict[str, Any]:
    try:
        root = Path(root).resolve()
        if plan_path is None:
            plan_path = load(root / "config/project.json").get("current_frame_path")
        if not plan_path:
            raise ValueError("no current executable frame; do not draft from a stage outline")
        text = local(root, plan_path).read_text(encoding="utf-8-sig")
        markers = re.findall(r"(?m)^canon-review:\s*([^\n]+)$", text)
        if len(markers) != 1:
            raise ValueError("plan must contain exactly one canon-review: repository/path.json line")
        report = check_review(root, markers[0].strip())
        receipt = load(local(root, markers[0].strip()))
        if local(root, receipt["target"]["path"]) != local(root, plan_path):
            report["errors"].append("receipt belongs to a different plan")
            report["ok"] = report["releasable"] = False
        return report
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "blockers": [], "limits": LIMITS}


def lint(root: Path) -> dict[str, Any]:
    root = Path(root).resolve()
    errors: list[str] = []
    pending = 0
    try:
        config = load(root / "config/project.json")
        inventory = load(local(root, config["canon_inventory_path"]))
        errors.extend(inventory_errors(inventory))
        reviews = sorted((root / "planning/audits").glob("*.json"))
        for path in reviews:
            report = check_review(root, path.relative_to(root).as_posix(), release=False)
            if not report["ok"]:
                errors.extend(report["errors"] + report["blockers"])
            if not report["releasable"]:
                pending += 1
        if config.get("current_frame_path"):
            current = check_plan(root)
            if not current["ok"]:
                errors.extend(current["errors"] + current["blockers"])
        return {"ok": not errors, "errors": errors, "review_count": len(reviews),
                "pending_reviews": pending, "inventory_status": inventory["status"], "limits": LIMITS}
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"ok": False, "errors": [str(exc)], "limits": LIMITS}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--plan")
    group.add_argument("--current", action="store_true")
    group.add_argument("--lint", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    report = lint(args.root) if args.lint else check_plan(args.root, args.plan)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
