"""Return a read-only task routing plan; never execute agents or grant writes."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]


def safe_path(root: Path, relative: str) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError(f"Invalid relative path: {relative!r}")
    root = root.resolve()
    result = (root / relative).resolve()
    if not result.is_relative_to(root):
        raise ValueError(f"Path escapes repository: {relative}")
    return result


def resolve(mode: str, features: Iterable[str] = (), root: Path = ROOT) -> dict[str, Any]:
    root = Path(root).resolve()
    data = json.loads((root / ".agents/skills/ROUTING.json").read_text(encoding="utf-8-sig"))
    modes, registry = data["modes"], data["registry"]
    if mode not in modes:
        raise ValueError(f"Unknown mode: {mode}; choose from {', '.join(modes)}")
    task = modes[mode]
    if bool(task.get("primary")) == bool(task.get("protocol")):
        raise ValueError("A mode must have exactly one primary skill or protocol")
    feature_ids = []
    for feature in features:
        if feature not in data.get("features", {}):
            raise ValueError(f"Unknown feature: {feature}")
        feature_ids.append(data["features"][feature])
    paths: list[str] = []
    post: list[str] = []

    def add(path: str, output: list[str]) -> None:
        if not safe_path(root, path).is_file():
            raise ValueError(f"Missing route document: {path}")
        if path not in paths and path not in post:
            output.append(path)

    def skill_path(skill_id: str) -> str:
        if skill_id not in registry:
            raise ValueError(f"Unknown skill id: {skill_id}")
        return registry[skill_id]["path"]

    for path in data.get("common_documents", []):
        add(path, paths)
    if task.get("protocol"):
        add(task["protocol"], paths)
    if task.get("primary"):
        add(skill_path(task["primary"]), paths)
    for skill_id in [*task.get("defaults", []), *feature_ids]:
        add(skill_path(skill_id), paths)
    for path in task.get("documents", []):
        add(path, paths)
    for skill_id in task.get("post", []):
        add(skill_path(skill_id), post)
    return {
        "mode": mode, "owner": task["owner"],
        "primary": task.get("primary"), "protocol": task.get("protocol"),
        "read_paths": paths, "post_read_paths": post,
        "write_policy": task["write_policy"],
        "notice": "读取计划，不证明已读取；不启动应用，不授予写入或归档权限。"
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True)
    parser.add_argument("--features", nargs="*", default=[])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--plan", help="Explicit framework path for the draft coverage gate")
    args = parser.parse_args()
    try:
        report = resolve(args.mode, args.features, args.root)
        exit_code = 0
        if args.mode in {"draft", "batch_draft"}:
            try:
                from .check_canon_coverage import check_plan
            except ImportError:
                from check_canon_coverage import check_plan
            report["canon_gate"] = check_plan(args.root, args.plan)
            exit_code = 0 if report["canon_gate"]["ok"] else 2
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return exit_code
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
