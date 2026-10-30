#!/usr/bin/env python3
"""Read-only checks for this rewrite's manifest, text, links and version evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def count_body(text: str) -> int:
    lines = text.splitlines()
    if not lines or not re.fullmatch(r"# 第\d+章 .+", lines[0]):
        raise ValueError("chapter must begin with one '# 第XX章 题名' heading")
    body = "\n".join(lines[1:])
    # Current prose is plain text. Fail rather than silently miscount new markup.
    if re.search(r"(?m)^\s*(?:#{1,6}\s|```|>|[-*+]\s|\d+\.\s)", body) or re.search(r"\[[^\]]+\]\(|\*\*|__|`", body):
        raise ValueError("body Markdown needs an explicit visible-character counting update")
    return len(re.sub(r"\s", "", body))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    args = parser.parse_args()
    errors: list[str] = []
    metrics = {}

    def require(test, message):
        if not test:
            errors.append(message)

    try:
        manifest = read_json(ROOT / "正文/manifest.json")
        require(manifest["project"] == "wessfewf/songqingshu2", "wrong project namespace")
        require(manifest["archive_status"] == "authorized_current", "current archive status is not explicit")
        require(bool(manifest["authorization"]["scope"]), "missing authorization scope")
        require((ROOT / manifest["authorization"]["record"]).is_file(), "missing authorization record")
        rows = manifest["chapters"]
        require([r["number"] for r in rows] == list(range(1, len(rows) + 1)), "chapter numbers must start at 1 and be continuous")
        require(manifest["last_archived_chapter"] == len(rows), "last chapter mismatch")
        paths = [r["path"] for r in rows]
        require(len(paths) == len(set(paths)), "duplicate chapter paths")
        actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "正文").glob("第*章_*.md")}
        require(set(paths) == actual, "unlisted or missing current chapter file")
        total = 0
        texts = []
        counts = []
        for row in rows:
            p = ROOT / row["path"]
            require(p.resolve().is_relative_to(ROOT / "正文"), f"chapter outside current prose: {row['path']}")
            data = p.read_bytes()
            text = data.decode("utf-8")
            count = count_body(text)
            require(text.splitlines()[0] == f"# 第{row['number']:02}章 {row['title']}", f"title mismatch: {p.name}")
            require(p.name == f"第{row['number']:02}章_{row['title']}.md", f"filename mismatch: {p.name}")
            require(row["sha256"] == sha256(data), f"hash mismatch: {p.name}")
            require(row["visible_chars"] == count, f"character count mismatch: {p.name}")
            require(row["status"] == "authorized_current", f"draft entered current manifest: {p.name}")
            require(bool(row["version"]), f"missing version: {p.name}")
            total += count
            counts.append(count)
            texts.append(text.rstrip())
        require(total == manifest["total_visible_chars"], "total character count mismatch")
        combined = ("\n\n".join(texts) + "\n").encode("utf-8")
        c = manifest["combined"]
        require(c["derived"] is True, "combined text must be marked derived")
        require((ROOT / c["path"]).read_bytes() == combined, "combined text differs from chapters")
        require(c["sha256"] == sha256(combined), "combined hash mismatch")
        metrics.update(chapters=len(rows), chapter_counts=counts, total_visible_chars=total)

        # Validate all Markdown file links, including method/reference dependencies.
        link_count = 0
        for md in ROOT.rglob("*.md"):
            if ".git" in md.parts:
                continue
            content = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
            for raw in re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", content):
                target = raw.strip()
                if target.startswith("<") and ">" in target:
                    target = target[1:target.index(">")]
                else:
                    target = re.split(r'\s+[\"\']', target, maxsplit=1)[0]
                parsed = urlsplit(target)
                if parsed.scheme or target.startswith("//"):
                    continue
                local = unquote(parsed.path)
                if not local:
                    continue
                path = (md.parent / local).resolve()
                require(path.is_relative_to(ROOT), f"link escapes repository: {md.relative_to(ROOT)} -> {target}")
                require(path.exists(), f"broken relative link: {md.relative_to(ROOT)} -> {target}")
                link_count += 1
        metrics["relative_links_checked"] = link_count

        # Keep provenance independently usable without the old /workspace directory.
        evidence = read_json(ROOT / "versions/首批正文版本校验.json")["versions"]
        if manifest["current_version"] == "v3" and len(rows) == 6:
            with tempfile.TemporaryDirectory(prefix="songqingshu2-check-") as d:
                temp = Path(d)
                (temp / "正文").mkdir()
                for row in rows:
                    shutil.copyfile(ROOT / row["path"], temp / row["path"])
                for version, patch in [("v3", None), ("v2", "v2-to-v3.patch"), ("v1", "v1-to-v2.patch")]:
                    if patch:
                        result = subprocess.run(["git", "apply", "--reverse", str(ROOT / "versions" / patch)], cwd=temp, capture_output=True, text=True)
                        require(result.returncode == 0, f"cannot reconstruct {version}: {result.stderr.strip()}")
                    for row in evidence[version]:
                        data = (temp / "正文" / row["file"]).read_bytes()
                        require(sha256(data) == row["sha256"], f"provenance hash mismatch: {version}/{row['file']}")
                        require(count_body(data.decode("utf-8")) == row["visible_chars"], f"provenance count mismatch: {version}/{row['file']}")
                metrics["historical_versions_reconstructed"] = ["v3", "v2", "v1"]
            for i in range(1, 6):
                require(evidence["v2"][i]["sha256"] == evidence["v3"][i]["sha256"], f"chapter {i+1} changed between v2 and v3")
        else:
            metrics["historical_versions_reconstructed"] = "current version has advanced; retain and inspect the historical evidence separately"

        publish = read_json(ROOT / "checks/远端发布状态.json")
        require(publish["target"] == manifest["project"], "publish target mismatch")
        require(publish["required_visibility"] == "private", "private requirement missing")
        if publish["status"] == "published_verified":
            require(publish["verified_visibility"] == "private", "published repository is not verified private")
            require(bool(publish["remote_commit"]) and bool(publish["verified_default_branch"]), "published status lacks remote proof")
        metrics["remote_publish_status"] = publish["status"]
    except (OSError, ValueError, KeyError, TypeError, UnicodeError) as exc:
        errors.append(f"check could not complete: {exc}")
    report = {"ok": not errors, "errors": errors, "metrics": metrics, "limits": "Mechanical checks only; remote publication and story semantics require separate evidence."}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("PASS" if report["ok"] else "FAIL")
        print(json.dumps(metrics, ensure_ascii=False, indent=2))
        for error in errors:
            print("ERROR:", error)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
