"""Read-only, scope-specific canon gate for songqingshu2 (schema v2).

Sources/assets are separate from evidence. Evidence has verification
(direct_checked/historical_reused/pending) and an independent statement_type
(narration/character_statement/interpretation). Its locator binds source_id,
asset_id, asset_sha256 and an inclusive S01 paragraph range. Direct provenance
needs a real report_path/report_sha256 or structured read_record
{reader_id, checked_at, asset_sha256, start, end}; historical provenance needs
repo/commit/path/blob_sha, with an optional byte-identical local_path.

An inventory has event_id, source_windows, concrete items and justified category
exclusions. A review disposes of every item ID and binds cited evidence (canonical
JSON SHA256), inventory, target and actual continuity dependencies. It does not
hash the whole growing index. Non-narrative evidence needs an item qualification.
Altered/cancelled items need a causal change; critical items cannot be deferred.
An unconfirmed edition is usable under source_text_only without claiming it is a
certified published edition. A semantic report must contain
review_context_sha256(review), and reviewer.report_sha256 binds its bytes.

No field, hash or script proves actual reading, comprehension or independent
review. Structural success is neither literary approval nor archive consent.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE_INDEX = "project/canon-source-index.json"
MANIFEST = "正文/manifest.json"
CATEGORIES = ("actor", "faction", "relationship", "martial", "object", "information", "timeline", "aftermath")
DISPOSITIONS = ("onscreen", "offstage", "deferred", "altered", "cancelled")
VERIFICATIONS = ("direct_checked", "historical_reused", "pending")
STATEMENTS = ("narration", "character_statement", "interpretation")
CONTEXT_FIELDS = ("schema_version", "scope", "major_change", "author_id", "target", "inventory",
                  "evidence_bindings", "dependencies", "edition_policy", "coverage", "changes", "blockers")
LIMITS = ("仅检查本次对象、逐项原著义务、证据出处、限定与文件指纹；不能证明原文确已阅读、"
          "语义判断正确、源头清单无遗漏或独立审读实际发生。结构通过不等于正文终审、作者采用或归档授权。")
INPUT_ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, UnicodeError, RecursionError)
PLACEHOLDERS = {"todo", "tbd", "none", "null", "n/a", "待填", "待核", "待补", "填写", "未填写", "占位"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def obj(value, where: str) -> dict:
    require(isinstance(value, dict), where + " must be an object")
    return value


def array(value, where: str) -> list:
    require(isinstance(value, list), where + " must be a list")
    return value


def valid_text(value) -> bool:
    return isinstance(value, str) and bool(value.strip()) and value.strip().casefold() not in PLACEHOLDERS


def nonblank(value, where: str) -> str:
    require(valid_text(value), where + " must be meaningful text, not a placeholder")
    return value


def ident(value, where: str) -> str:
    nonblank(value, where)
    require(not re.search(r"\s", value) and len(value) <= 160, where + " must be a stable ID without whitespace")
    return value


def choice(value, allowed: tuple, where: str) -> str:
    require(isinstance(value, str) and value in allowed, where + " is invalid")
    return value


def digest(value, where: str, length: int = 64) -> str:
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{" + str(length) + r"}", value) is not None,
            where + f" must be a lowercase {length}-digit hex digest")
    return value


def relative(value, where: str) -> str:
    nonblank(value, where)
    path = PurePosixPath(value)
    require(value == value.strip() and "\\" not in value and "\x00" not in value
            and not path.is_absolute() and ".." not in path.parts
            and path.as_posix() == value and value != ".", where + " must be a normalized relative path")
    return value


def safe(root: Path, path: str) -> Path:
    relative(path, "path")
    root = Path(root).resolve()
    target = (root / path).resolve()
    require(target.is_relative_to(root), "path escapes repository: " + path)
    return target


def read_json(path: Path) -> dict:
    def pairs(seq):
        data = {}
        for key, val in seq:
            require(key not in data, "duplicate JSON key: " + key)
            data[key] = val
        return data

    def constant(value):
        raise ValueError("non-finite JSON number: " + value)

    return obj(json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs,
                          parse_constant=constant), str(path))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_sha(value) -> str:
    data = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def review_context_sha256(review: dict) -> str:
    """Bind the reviewed object and reviewer identity without hashing the report itself."""
    obj(review, "review")
    context = {key: review.get(key) for key in CONTEXT_FIELDS}
    reviewer = obj(review.get("reviewer"), "reviewer")
    context["reviewer"] = {key: reviewer.get(key) for key in ("id", "mode", "source_first", "verdict")}
    return canonical_sha(context)


def git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def position(value) -> tuple[int, int]:
    require(isinstance(value, str), "paragraph locator must be text")
    match = re.fullmatch(r"\[?(C\d{1,2}|PRE|POST)-P(\d{1,6})\]?", value)
    require(match is not None and (value.startswith("[") == value.endswith("]")), "invalid S01 paragraph locator: " + value)
    label, paragraph = match.groups()
    chapter = 0 if label == "PRE" else 41 if label == "POST" else int(label[1:])
    require((label in {"PRE", "POST"} or 1 <= chapter <= 40) and int(paragraph) > 0,
            "paragraph locator outside S01: " + value)
    return chapter, int(paragraph)


def bounds(value: dict, where: str) -> tuple[tuple[int, int], tuple[int, int]]:
    obj(value, where)
    start, end = position(value.get("start")), position(value.get("end"))
    require(start <= end, where + " has reversed paragraph range")
    return start, end


def within_asset(asset: dict, start: tuple, end: tuple, where: str) -> None:
    if "range" in asset:
        lo, hi = bounds(asset["range"], where + ".asset.range")
        require(lo <= start <= end <= hi, where + " lies outside the registered asset range")
    if "chapter_start" in asset or "chapter_end" in asset:
        lo, hi = asset.get("chapter_start"), asset.get("chapter_end")
        require(type(lo) is int and type(hi) is int and 0 <= lo <= hi <= 41,
                where + ".asset chapter bounds invalid")
        require(lo <= start[0] <= end[0] <= hi, where + " lies outside the registered asset chapters")


def checked_file(root: Path, value: dict, where: str) -> Path:
    obj(value, where)
    path = safe(root, value.get("path"))
    require(path.is_file(), where + " file does not exist: " + str(value.get("path")))
    require(digest(value.get("sha256"), where + ".sha256") == sha(path), where + " file SHA256 is stale")
    return path


def validate_provenance(root: Path, evidence: dict, asset: dict) -> None:
    verification = evidence["verification"]
    provenance = obj(evidence.get("provenance"), "provenance")
    if verification == "pending":
        return
    if verification == "historical_reused":
        repo = nonblank(provenance.get("repo"), "provenance.repo")
        require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo) is not None, "historical repo must be owner/name")
        digest(provenance.get("commit"), "provenance.commit", 40)
        relative(provenance.get("path"), "provenance.path")
        blob = digest(provenance.get("blob_sha"), "provenance.blob_sha", 40)
        if "local_path" in provenance:
            local = safe(root, provenance["local_path"])
            require(local.is_file() and git_blob(local) == blob,
                    "historical local_path does not match the registered source Git blob")
        return
    require("report_path" in provenance or "read_record" in provenance,
            "direct_checked needs a bound report or a structured read_record")
    if "report_path" in provenance:
        path = checked_file(root, {"path": provenance["report_path"], "sha256": provenance.get("report_sha256")},
                            "provenance.report")
        require(path.stat().st_size > 0, "direct evidence report is empty")
    if "read_record" in provenance:
        record = obj(provenance["read_record"], "provenance.read_record")
        nonblank(record.get("reader_id"), "read_record.reader_id")
        checked_at = nonblank(record.get("checked_at"), "read_record.checked_at")
        date.fromisoformat(checked_at[:10])
        require(digest(record.get("asset_sha256"), "read_record.asset_sha256") == asset["sha256"],
                "read_record asset fingerprint differs")
        start, end = bounds(record, "read_record")
        evidence_start, evidence_end = bounds(evidence["locator"], "evidence.locator")
        within_asset(asset, start, end, "read_record")
        require(start <= evidence_start <= evidence_end <= end, "read_record does not cover evidence locator")


def source_index(root: Path) -> tuple[dict, dict, dict, list[str]]:
    data = read_json(safe(root, SOURCE_INDEX))
    require(type(data.get("schema_version")) is int and data["schema_version"] == 2,
            "source index schema_version must be 2")
    require(data.get("work") == "倚天屠龙记", "source index must identify original 倚天屠龙记")
    sources, evidence_by_id, errors = {}, {}, []
    for n, raw in enumerate(array(data.get("sources"), "sources")):
        try:
            row = obj(raw, f"source[{n}]")
            source_id = ident(row.get("id"), "source.id")
            require(source_id not in sources, "duplicate source ID: " + source_id)
            nonblank(row.get("label"), "source.label")
            nonblank(row.get("availability"), "source.availability")
            choice(row.get("edition_status"), ("confirmed", "unconfirmed"), "source.edition_status")
            assets = {}
            for raw_asset in array(row.get("assets"), "source.assets"):
                asset = obj(raw_asset, "asset")
                asset_id = ident(asset.get("id"), "asset.id")
                require(asset_id not in assets, "duplicate asset ID: " + asset_id)
                digest(asset.get("sha256"), "asset.sha256")
                if "range" in asset:
                    start, end = bounds(asset["range"], "asset.range")
                    within_asset(asset, start, end, "asset")
                elif "chapter_start" in asset or "chapter_end" in asset:
                    lo, hi = asset.get("chapter_start"), asset.get("chapter_end")
                    require(type(lo) is int and type(hi) is int and 0 <= lo <= hi <= 41, "asset chapter range invalid")
                if "repo_path" in asset:
                    checked_file(root, {"path": asset["repo_path"], "sha256": asset["sha256"]}, "asset.repo_path")
                assets[asset_id] = asset
            sources[source_id] = {"row": row, "assets": assets}
        except INPUT_ERRORS as exc:
            errors.append(f"source[{n}]: {exc}")
    for n, raw in enumerate(array(data.get("evidence"), "evidence")):
        try:
            row = obj(raw, f"evidence[{n}]")
            evidence_id = ident(row.get("id"), "evidence.id")
            require(evidence_id not in evidence_by_id, "duplicate evidence ID: " + evidence_id)
            ident(row.get("event"), "evidence.event")
            nonblank(row.get("claim"), "evidence.claim")
            nonblank(row.get("limits"), "evidence.limits")
            verification = choice(row.get("verification"), VERIFICATIONS, "evidence.verification")
            choice(row.get("statement_type"), STATEMENTS, "evidence.statement_type")
            source_id = ident(row.get("source_id"), "evidence.source_id")
            require(source_id in sources, "unknown evidence source: " + source_id)
            locator = obj(row.get("locator"), "evidence.locator")
            asset_id = ident(locator.get("asset_id"), "locator.asset_id")
            require(asset_id in sources[source_id]["assets"], "unknown evidence asset: " + asset_id)
            asset = sources[source_id]["assets"][asset_id]
            if verification != "pending" or locator.get("start") is not None or locator.get("end") is not None:
                start, end = bounds(locator, "evidence.locator")
                within_asset(asset, start, end, "evidence.locator")
            if verification != "pending" or locator.get("asset_sha256") is not None:
                require(digest(locator.get("asset_sha256"), "locator.asset_sha256") == asset["sha256"],
                        "evidence locator asset fingerprint differs")
            if "applicable_events" in row:
                events = array(row["applicable_events"], "evidence.applicable_events")
                event_ids = [ident(x, "applicable event") for x in events]
                require(len(set(event_ids)) == len(event_ids), "duplicate applicable event")
                require(not any(x.casefold() in {"*", "all", "any"} for x in event_ids), "wildcard event applicability is not evidence")
            validate_provenance(root, row, asset)
            evidence_by_id[evidence_id] = row
        except INPUT_ERRORS as exc:
            errors.append(f"evidence[{n}]: {exc}")
    for n, value in enumerate(array(data.get("research_assets", []), "research_assets")):
        if not isinstance(value, dict):
            errors.append(f"research_assets[{n}] must be an object")
    return data, sources, evidence_by_id, errors


def validate_inventory(data: dict, sources: dict, evidence_by_id: dict) -> tuple[dict, set[str], list[str]]:
    require(type(data.get("schema_version")) is int and data["schema_version"] == 2, "inventory schema_version must be 2")
    event = ident(data.get("event_id"), "inventory.event_id")
    nonblank(data.get("scope"), "inventory.scope")
    windows = []
    for raw in array(data.get("source_windows"), "inventory.source_windows"):
        window = obj(raw, "source window")
        source_id, asset_id = ident(window.get("source_id"), "window.source_id"), ident(window.get("asset_id"), "window.asset_id")
        require(source_id in sources and asset_id in sources[source_id]["assets"], "source window references unknown source/asset")
        start, end = bounds(window, "source window")
        within_asset(sources[source_id]["assets"][asset_id], start, end, "source window")
        key = (source_id, asset_id, start, end)
        require(key not in windows, "duplicate source window")
        windows.append(key)
    require(bool(windows), "inventory needs actual source windows")
    items, cited, categories, warnings = {}, set(), set(), []
    for raw in array(data.get("items"), "inventory.items"):
        item = obj(raw, "inventory item")
        item_id = ident(item.get("id"), "item.id")
        require(item_id not in items, "duplicate obligation ID: " + item_id)
        category = choice(item.get("category"), CATEGORIES, "item.category")
        nonblank(item.get("subject"), "item.subject")
        nonblank(item.get("baseline_claim"), "item.baseline_claim")
        choice(item.get("importance"), ("critical", "supporting"), "item.importance")
        evidence_ids = [ident(x, "item evidence ID") for x in array(item.get("evidence_ids"), "item.evidence_ids")]
        require(bool(evidence_ids) and len(set(evidence_ids)) == len(evidence_ids), "each item needs distinct evidence IDs")
        for evidence_id in evidence_ids:
            require(evidence_id in evidence_by_id, "unknown item evidence: " + evidence_id)
            evidence = evidence_by_id[evidence_id]
            require(evidence["verification"] in {"direct_checked", "historical_reused"}, "pending evidence cannot release obligation: " + evidence_id)
            require(evidence["event"] == event or event in evidence.get("applicable_events", []),
                    "evidence belongs to another event: " + evidence_id)
            locator = evidence["locator"]
            lo, hi = bounds(locator, "cited evidence")
            require(any(sid == evidence["source_id"] and aid == locator["asset_id"] and start <= lo <= hi <= end
                        for sid, aid, start, end in windows), "source windows do not cover cited evidence: " + evidence_id)
            if evidence["statement_type"] != "narration":
                nonblank(item.get("qualification"), "qualified use required for " + evidence_id)
                warnings.append(evidence_id + ": " + evidence["statement_type"] + "; retain speaker/inference limitation in semantic review")
            cited.add(evidence_id)
        items[item_id] = item
        categories.add(category)
    require(bool(items), "inventory cannot replace every concrete obligation with category exclusions")
    excluded = set()
    for raw in array(data.get("exclusions"), "inventory.exclusions"):
        exclusion = obj(raw, "inventory exclusion")
        category = choice(exclusion.get("category"), CATEGORIES, "exclusion.category")
        require(category not in categories and category not in excluded, "category exclusion duplicates an item/category")
        nonblank(exclusion.get("reason"), "exclusion.reason")
        excluded.add(category)
    require(categories | excluded == set(CATEGORIES), "inventory must cover all eight categories with items or justified exclusions")
    return items, cited, sorted(set(warnings))


def continuity_dependencies(root: Path, value: dict) -> None:
    deps = obj(value, "dependencies")
    require(MANIFEST in deps, "dependencies must bind the current prose manifest")
    for path, expected in deps.items():
        checked_file(root, {"path": path, "sha256": expected}, "dependency " + path)
    manifest = read_json(safe(root, MANIFEST))
    require(manifest.get("project") == "wessfewf/songqingshu2", "continuity manifest belongs to another project")
    rows = array(manifest.get("chapters"), "manifest.chapters")
    selected, seen = [], set()
    for raw in rows:
        row = obj(raw, "manifest chapter")
        path = relative(row.get("path"), "manifest chapter path")
        require(path not in seen, "duplicate manifest chapter path")
        require(safe(root, path).is_relative_to((root / "正文").resolve()), "manifest chapter is outside 正文")
        seen.add(path)
        if path in deps:
            require(row.get("status") == "authorized_current", "dependency chapter is not current authorized prose")
            require(digest(row.get("sha256"), "manifest chapter sha256") == deps[path], "manifest and bound chapter fingerprints differ")
            selected.append(path)
    require(bool(selected), "dependencies must bind at least one actual current prose chapter, not only a snapshot")


def check_review(root: Path, review_path: str, plan_path: str) -> dict:
    errors, warnings = [], []
    try:
        root = Path(root).resolve()
        review_file, plan = safe(root, review_path), safe(root, plan_path)
        require(review_file != plan, "review cannot be its own target")
        data = read_json(review_file)
        require(type(data.get("schema_version")) is int and data["schema_version"] == 2, "review schema_version must be 2")
        status = choice(data.get("status"), ("pending", "blocked", "ready"), "review.status")
        nonblank(data.get("scope"), "review.scope")
        require(type(data.get("major_change")) is bool, "major_change must be an explicit Boolean")
        author_id = nonblank(data.get("author_id"), "author_id")
        policy = choice(data.get("edition_policy"), ("source_text_only", "edition_specific"), "edition_policy")
        target = obj(data.get("target"), "target")
        require(target.get("path") == plan_path, "review target path differs from requested plan")
        checked_file(root, target, "target")
        plan_text = plan.read_text(encoding="utf-8-sig")
        nonblank(plan_text, "target content")
        inventory_file = checked_file(root, data.get("inventory"), "inventory")
        require(inventory_file not in {plan, review_file}, "inventory must be a separate source-first object")
        _, sources, evidence_by_id, index_errors = source_index(root)
        require(not index_errors, "invalid source index: " + "; ".join(index_errors))
        inventory = read_json(inventory_file)
        items, cited, inventory_warnings = validate_inventory(inventory, sources, evidence_by_id)
        warnings.extend(inventory_warnings)
        continuity_dependencies(root, data.get("dependencies"))
        bindings = obj(data.get("evidence_bindings"), "evidence_bindings")
        require(set(bindings) == cited, "evidence_bindings must match exactly the inventory's cited evidence IDs")
        for evidence_id, expected in bindings.items():
            require(digest(expected, "evidence binding") == canonical_sha(evidence_by_id[evidence_id]),
                    "evidence binding is stale: " + evidence_id)
        used_sources = {evidence_by_id[x]["source_id"] for x in cited}
        for source_id in sorted(used_sources):
            source = sources[source_id]["row"]
            if source["edition_status"] != "confirmed":
                require(policy == "source_text_only", "edition_specific scope needs a confirmed edition: " + source_id)
                warnings.append(source_id + ": source text identity is bound; published edition remains unconfirmed")
        changes = {}
        for raw in array(data.get("changes"), "changes"):
            change = obj(raw, "change")
            change_id = ident(change.get("id"), "change.id")
            require(change_id not in changes, "duplicate change ID")
            for field in ("changed_condition", "information_path", "action_consequence", "downstream"):
                nonblank(change.get(field), "change." + field)
            if "decision_ref" in change:
                nonblank(change["decision_ref"], "change.decision_ref")
            changes[change_id] = change
        seen = set()
        for raw in array(data.get("coverage"), "coverage"):
            row = obj(raw, "coverage row")
            obligation = ident(row.get("obligation_id"), "coverage.obligation_id")
            require(obligation in items and obligation not in seen, "unknown or duplicate coverage obligation: " + obligation)
            seen.add(obligation)
            disposition = choice(row.get("disposition"), DISPOSITIONS, "coverage.disposition (not_applicable is not an item disposition)")
            nonblank(row.get("reason"), "coverage.reason")
            if disposition != "deferred":
                anchor = nonblank(row.get("plan_anchor"), "coverage.plan_anchor")
                require(len(anchor.strip()) >= 2 and anchor in plan_text, "coverage has no locatable target anchor: " + obligation)
            else:
                nonblank(row.get("recheck_trigger"), "coverage.recheck_trigger")
                require(items[obligation]["importance"] != "critical", "critical obligation cannot be deferred: " + obligation)
            if disposition in {"altered", "cancelled"}:
                change_id = ident(row.get("change_id"), "coverage.change_id")
                require(change_id in changes, "altered/cancelled obligation lacks a causal change: " + obligation)
            elif row.get("change_id") is not None:
                require(ident(row["change_id"], "coverage.change_id") in changes, "coverage references an unknown change")
        require(seen == set(items), "missing coverage obligations: " + ", ".join(sorted(set(items) - seen)))
        blockers = array(data.get("blockers"), "blockers")
        for blocker in blockers:
            nonblank(blocker, "blocker")
        require(not blockers, "review has declared blockers: " + "; ".join(blockers))
        reviewer = obj(data.get("reviewer"), "reviewer")
        reviewer_id = nonblank(reviewer.get("id"), "reviewer.id")
        mode = choice(reviewer.get("mode"), ("self", "independent"), "reviewer.mode")
        require(reviewer.get("source_first") is True, "reviewer.source_first must be Boolean true")
        require(reviewer.get("verdict") == "pass", "semantic review is not recorded as pass")
        if data["major_change"]:
            require(mode == "independent", "major change requires an actual independent semantic review")
        if mode == "independent":
            require(reviewer_id.strip().casefold() != author_id.strip().casefold(), "independent reviewer cannot have the author identity")
        report = checked_file(root, {"path": reviewer.get("report_path"), "sha256": reviewer.get("report_sha256")}, "semantic report")
        require(report not in {plan, review_file, inventory_file, safe(root, SOURCE_INDEX), safe(root, MANIFEST)},
                "semantic report must be a separate review document")
        report_text = report.read_text(encoding="utf-8-sig")
        context_digest = review_context_sha256(data)
        require(context_digest in report_text, "semantic report does not bind the current review context SHA256")
        report_body = report_text.replace("canon-context-sha256:", "").replace(context_digest, "")
        require(len(re.sub(r"\s", "", report_body)) >= 80, "semantic report is empty or only a short status stub")
        require(status == "ready", "review is not marked ready")
        return {"ok": True, "releasable": True, "review": review_path, "event_id": inventory["event_id"],
                "obligations": len(items), "cited_evidence": len(cited), "review_context_sha256": context_digest,
                "errors": [], "blockers": [], "warnings": sorted(set(warnings)), "limits": LIMITS}
    except INPUT_ERRORS as exc:
        errors.append(str(exc))
    return {"ok": False, "releasable": False, "review": review_path, "errors": errors,
            "blockers": [], "warnings": sorted(set(warnings)), "limits": LIMITS}


def check_plan(root: Path, plan_path: str | None = None) -> dict:
    if plan_path is None or plan_path == "":
        return {"ok": False, "releasable": False, "errors": [], "blockers": ["--plan required; no current target is guessed"], "limits": LIMITS}
    try:
        content = safe(Path(root), plan_path).read_text(encoding="utf-8-sig")
        unfenced = re.sub(r"(?ms)^\s*(```|~~~)[^\n]*\n.*?^\s*\1\s*$", "", content)
        refs = re.findall(r"(?m)^canon-review:\s*([^\r\n]+?\.json)\s*$", unfenced)
        require(len(refs) == 1, "target needs exactly one canon-review: relative/path.json line outside code fences")
        return check_review(Path(root), refs[0].strip(), plan_path)
    except INPUT_ERRORS as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "blockers": [], "limits": LIMITS}


def lint(root: Path) -> dict:
    try:
        data, sources, evidence, errors = source_index(Path(root))
        counts = Counter(x["verification"] for x in evidence.values())
        return {"ok": not errors, "releasable": False, "errors": errors, "registered_claims": len(data["evidence"]),
                "valid_claims": len(evidence), "evidence_status_counts": {x: counts[x] for x in VERIFICATIONS},
                "sources": [{"id": source_id, "availability": row["row"]["availability"],
                             "edition_status": row["row"]["edition_status"], "registered_assets": len(row["assets"])}
                            for source_id, row in sources.items()],
                "notice": "索引结构检查；不决定任何情节或章卡可执行。", "limits": LIMITS}
    except INPUT_ERRORS as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "limits": LIMITS}


def check_inventory(root: Path, inventory_path: str) -> dict:
    try:
        _, sources, evidence, errors = source_index(Path(root))
        require(not errors, "invalid source index: " + "; ".join(errors))
        data = read_json(safe(Path(root), inventory_path))
        items, cited, warnings = validate_inventory(data, sources, evidence)
        return {"ok": True, "releasable": False, "event_id": data["event_id"], "obligations": len(items),
                "cited_evidence": len(cited), "errors": [], "warnings": warnings,
                "notice": "源头清单结构检查；未核验目标规划、当前正文依赖或独立报告。", "limits": LIMITS}
    except INPUT_ERRORS as exc:
        return {"ok": False, "releasable": False, "errors": [str(exc)], "limits": LIMITS}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan")
    mode.add_argument("--inventory")
    mode.add_argument("--current", action="store_true", help="Compatibility: fails without an explicit --plan; never guesses one")
    mode.add_argument("--lint", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    report = lint(args.root) if args.lint else check_inventory(args.root, args.inventory) if args.inventory else check_plan(args.root, args.plan)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
