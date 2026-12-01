#!/usr/bin/env python3
"""repo_scan.py - fast, read-only architecture inventory of a code repository.

Part of the Architecture Pack for Claude Code. Standard library only (Python 3.8+).

Usage:
    python3 repo_scan.py [PATH] [--json] [--max-files N]

Prints a Markdown report (or JSON with --json) with: languages and lines of code,
detected stacks and manifests, deployables and infrastructure files, CI pipelines,
existing architecture docs, environment variable NAMES (never values), largest
files, TODO/FIXME markers, test footprint and git hotspots (churn).

It never modifies the repository, never prints secret values and never uses the
network. Missing tools (e.g. git) are reported, not fatal.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
    "out", "target", ".next", ".nuxt", ".cache", "coverage", "htmlcov", "vendor",
    ".idea", ".vscode", ".gradle", ".terraform", "bin", "obj", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", "bower_components", ".svelte-kit", ".turbo",
}
LOCKFILES = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "bun.lockb",
    "poetry.lock", "uv.lock", "Pipfile.lock", "Cargo.lock", "go.sum",
    "composer.lock", "Gemfile.lock", "gradle.lockfile", "packages.lock.json",
}
LANG_BY_EXT = {
    ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript",
    ".jsx": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript", ".java": "Java",
    ".kt": "Kotlin", ".kts": "Kotlin", ".scala": "Scala", ".go": "Go", ".rs": "Rust",
    ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".fs": "F#", ".vb": "VB.NET",
    ".c": "C", ".h": "C/C++ header", ".cpp": "C++", ".cc": "C++", ".hpp": "C++",
    ".swift": "Swift", ".m": "Objective-C", ".dart": "Dart", ".ex": "Elixir",
    ".exs": "Elixir", ".erl": "Erlang", ".clj": "Clojure", ".hs": "Haskell",
    ".lua": "Lua", ".r": "R", ".jl": "Julia", ".sql": "SQL", ".sh": "Shell",
    ".bash": "Shell", ".ps1": "PowerShell", ".vue": "Vue", ".svelte": "Svelte",
    ".html": "HTML", ".css": "CSS", ".scss": "SCSS", ".tf": "Terraform",
    ".cob": "COBOL", ".cbl": "COBOL", ".pls": "PL/SQL", ".pkb": "PL/SQL",
    ".groovy": "Groovy", ".proto": "Protobuf", ".graphql": "GraphQL",
}
DOC_EXT = {".md", ".rst", ".adoc", ".txt"}
CONFIG_EXT = {".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".xml", ".properties"}
MANIFESTS = {
    "package.json": "Node.js / JavaScript", "pyproject.toml": "Python",
    "requirements.txt": "Python", "setup.py": "Python", "Pipfile": "Python",
    "go.mod": "Go", "pom.xml": "Java (Maven)", "build.gradle": "JVM (Gradle)",
    "build.gradle.kts": "JVM (Gradle Kotlin)", "Cargo.toml": "Rust",
    "Gemfile": "Ruby", "composer.json": "PHP", "mix.exs": "Elixir",
    "pubspec.yaml": "Dart/Flutter", "Package.swift": "Swift", "deno.json": "Deno",
}
INFRA_PATTERNS = [
    (re.compile(r"(^|/)Dockerfile[^/]*$|\.dockerfile$", re.I), "Dockerfile"),
    (re.compile(r"(^|/)(docker-)?compose[^/]*\.ya?ml$", re.I), "Docker Compose"),
    (re.compile(r"(^|/)Chart\.yaml$"), "Helm chart"),
    (re.compile(r"\.tf$"), "Terraform"),
    (re.compile(r"(^|/)serverless\.ya?ml$"), "Serverless Framework"),
    (re.compile(r"(^|/)(template|samconfig)\.ya?ml$"), "AWS SAM (maybe)"),
    (re.compile(r"(^|/)Procfile$"), "Procfile (Heroku-style)"),
    (re.compile(r"(^|/)(fly|render|railway|vercel|netlify|app)\.(toml|json|ya?ml)$"), "PaaS config"),
    (re.compile(r"(^|/)(skaffold|kustomization)\.ya?ml$"), "Kubernetes tooling"),
    (re.compile(r"(^|/)nginx[^/]*\.conf$"), "Nginx config"),
]
CI_PATTERNS = [
    (re.compile(r"^\.github/workflows/.+\.ya?ml$"), "GitHub Actions"),
    (re.compile(r"(^|/)\.gitlab-ci\.ya?ml$"), "GitLab CI"),
    (re.compile(r"(^|/)Jenkinsfile$"), "Jenkins"),
    (re.compile(r"(^|/)azure-pipelines[^/]*\.ya?ml$"), "Azure Pipelines"),
    (re.compile(r"^\.circleci/"), "CircleCI"),
    (re.compile(r"(^|/)bitbucket-pipelines\.yml$"), "Bitbucket Pipelines"),
    (re.compile(r"(^|/)\.pre-commit-config\.ya?ml$"), "pre-commit hooks"),
]
ARCH_DOC_PATTERNS = [
    (re.compile(r"(^|/)(docs?/)?(adr|adrs|decisions|architecture/decisions)/", re.I), "ADR directory"),
    (re.compile(r"(^|/)CLAUDE\.md$"), "CLAUDE.md"),
    (re.compile(r"(^|/)AGENTS\.md$"), "AGENTS.md"),
    (re.compile(r"(^|/)ARCHITECTURE\.md$", re.I), "ARCHITECTURE.md"),
    (re.compile(r"arc42", re.I), "arc42 docs"),
    (re.compile(r"\.(puml|plantuml|dsl|drawio|mmd)$", re.I), "Diagram source"),
    (re.compile(r"(^|/)(README|CONTRIBUTING|SECURITY|CHANGELOG|release-notes)[^/]*\.md$", re.I), "Project docs"),
    (re.compile(r"(^|/)\.claude/skills/[^/]+/SKILL\.md$"), "Claude Code skill"),
    (re.compile(r"(^|/)openapi[^/]*\.(ya?ml|json)$|(^|/)swagger[^/]*\.(ya?ml|json)$", re.I), "OpenAPI spec"),
]
TEST_RE = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|(_test|\.test|\.spec|Test|Tests)\.[a-z]+$|(^|/)test_[^/]+\.py$")
GENERATED_RE = re.compile(r"(\.gen\.|\.generated\.|_pb2\.py$|\.pb\.go$|\.min\.(js|css)$|routeTree\.gen)")
MARKER_RE = re.compile(r"\b(TODO|FIXME|HACK|XXX)\b")
ENV_RE = re.compile(
    r"""(?:os\.environ(?:\.get)?\s*[\[(]\s*['"]([A-Z][A-Z0-9_]{2,})['"]"""
    r"""|os\.getenv\(\s*['"]([A-Z][A-Z0-9_]{2,})['"]"""
    r"""|process\.env\.([A-Z][A-Z0-9_]{2,})"""
    r"""|import\.meta\.env\.([A-Z][A-Z0-9_]{2,})"""
    r"""|System\.getenv\(\s*"([A-Z][A-Z0-9_]{2,})"\)"""
    r"""|\$\{([A-Z][A-Z0-9_]{2,})(?::?[-?][^}]*)?\})"""
)
ENVFILE_KEY_RE = re.compile(r"^\s*(?:export\s+)?([A-Z][A-Z0-9_]{2,})\s*=")
MAX_BYTES = 1_000_000


def run(cmd, cwd):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=60)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def iter_files(root: Path, max_files: int):
    count = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.is_symlink():
                continue
            yield p
            count += 1
            if count >= max_files:
                return


def is_text(path: Path) -> bool:
    try:
        with open(path, "rb") as fh:
            chunk = fh.read(4096)
        return b"\x00" not in chunk
    except OSError:
        return False


def scan(root: Path, max_files: int) -> dict:
    lang_files, lang_lines = Counter(), Counter()
    manifests, infra, ci, arch_docs = [], defaultdict(list), defaultdict(list), defaultdict(list)
    sizes, markers, env_names = [], Counter(), Counter()
    tests, src_files, generated = 0, 0, 0
    top_dirs = Counter()
    total = 0
    for p in iter_files(root, max_files):
        rel = p.relative_to(root).as_posix()
        total += 1
        top_dirs[rel.split("/")[0] if "/" in rel else "(root)"] += 1
        name = p.name
        if name in MANIFESTS:
            manifests.append((rel, MANIFESTS[name]))
        if name.endswith(".csproj") or name.endswith(".sln"):
            manifests.append((rel, ".NET"))
        for rx, label in INFRA_PATTERNS:
            if rx.search(rel):
                infra[label].append(rel)
        for rx, label in CI_PATTERNS:
            if rx.search(rel):
                ci[label].append(rel)
        for rx, label in ARCH_DOC_PATTERNS:
            if rx.search(rel):
                arch_docs[label].append(rel)
        is_env_file = name == ".env" or name.startswith(".env.") or name.endswith(".env")
        ext = p.suffix.lower()
        lang = LANG_BY_EXT.get(ext)
        try:
            size = p.stat().st_size
        except OSError:
            continue
        if name in LOCKFILES or size > MAX_BYTES:
            continue
        if not (lang or is_env_file or ext in CONFIG_EXT or name.startswith("Dockerfile")):
            continue
        if not is_text(p):
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if is_env_file:
            for line in text.splitlines():
                m = ENVFILE_KEY_RE.match(line)
                if m:
                    env_names[m.group(1)] += 1
            continue
        for m in ENV_RE.finditer(text):
            key = next((g for g in m.groups() if g), None)
            if key:
                env_names[key] += 1
        if not lang:
            mk = len(MARKER_RE.findall(text))
            if mk:
                markers[rel] = mk
            continue
        if GENERATED_RE.search(rel):
            generated += 1
            continue
        n = text.count("\n") + (0 if text.endswith("\n") or not text else 1)
        lang_files[lang] += 1
        lang_lines[lang] += n
        if TEST_RE.search(rel):
            tests += 1
        else:
            src_files += 1
        sizes.append((n, rel))
        mk = len(MARKER_RE.findall(text))
        if mk:
            markers[rel] = mk
    return {
        "total_files": total,
        "languages": [
            {"language": l, "files": lang_files[l], "lines": lang_lines[l]}
            for l, _ in lang_lines.most_common()
        ],
        "top_level": top_dirs.most_common(),
        "manifests": manifests,
        "infrastructure": dict(infra),
        "ci": dict(ci),
        "architecture_docs": dict(arch_docs),
        "env_var_names": sorted(env_names),
        "largest_files": sorted(sizes, reverse=True)[:15],
        "markers_total": sum(markers.values()),
        "markers_top": markers.most_common(10),
        "test_files": tests,
        "source_files": src_files,
        "generated_files_skipped": generated,
    }


def git_info(root: Path) -> dict:
    info = {"available": False}
    head = run(["git", "log", "-1", "--format=%H|%cI"], root)
    if not head:
        return info
    info["available"] = True
    h, date = head.strip().split("|", 1)
    info["head"], info["head_date"] = h[:12], date
    first = run(["git", "log", "--reverse", "--format=%cI", "--max-parents=0"], root)
    info["first_commit_in_history"] = first.splitlines()[0] if first else None
    cnt = run(["git", "rev-list", "--count", "HEAD"], root)
    info["commits_in_history"] = int(cnt.strip()) if cnt else None
    shallow = run(["git", "rev-parse", "--is-shallow-repository"], root)
    info["shallow_clone"] = (shallow or "").strip() == "true"
    churn = run(["git", "log", "--since=12.months", "--name-only", "--format="], root)
    if churn:
        c = Counter(
            l for l in churn.splitlines()
            if l and Path(l).name not in LOCKFILES and not l.lower().endswith((".md", ".lock"))
        )
        info["hotspots_12m"] = [
            (f if (root / f).exists() else f + " (since deleted/renamed)", n)
            for f, n in c.most_common(15)
        ]
    authors = run(["git", "shortlog", "-sn", "--no-merges", "--since=12.months", "HEAD"], root)
    if authors:
        rows = [l.strip().split("\t", 1) for l in authors.splitlines() if "\t" in l]
        total = sum(int(r[0]) for r in rows) or 1
        info["authors_12m"] = len(rows)
        info["top_author_share_12m"] = round(int(rows[0][0]) * 100 / total) if rows else None
    return info


def to_markdown(root: Path, s: dict, g: dict) -> str:
    out = [f"# Repository scan: `{root.name}`", ""]
    if g.get("available"):
        out.append(
            f"- Git HEAD `{g['head']}` ({g['head_date']}); {g.get('commits_in_history')} commits in local history"
            + (" (SHALLOW clone: history and churn are partial)" if g.get("shallow_clone") else "")
        )
    else:
        out.append("- Git: not available or not a git repository (no history, churn or authorship data)")
    out.append(f"- Files scanned: {s['total_files']} (vendored/build dirs skipped; {s['generated_files_skipped']} generated files excluded from LOC)")
    out.append(f"- Source files: {s['source_files']} | Test files: {s['test_files']}")
    out += ["", "## Languages (lines incl. blanks/comments)", "", "| Language | Files | Lines |", "|---|---:|---:|"]
    out += [f"| {r['language']} | {r['files']} | {r['lines']} |" for r in s["languages"]]
    out += ["", "## Top-level layout (file counts)", ""]
    out += [f"- `{d}`: {n}" for d, n in s["top_level"]]
    out += ["", "## Manifests / stacks", ""]
    out += [f"- `{p}` ({t})" for p, t in s["manifests"]] or ["- none found"]
    for title, key in (("Deployment & infrastructure files", "infrastructure"), ("CI / automation", "ci"), ("Existing architecture & project docs", "architecture_docs")):
        out += ["", f"## {title}", ""]
        if not s[key]:
            out.append("- none found")
        for label, files in s[key].items():
            shown = ", ".join(f"`{f}`" for f in files[:8])
            more = f" (+{len(files) - 8} more)" if len(files) > 8 else ""
            out.append(f"- {label}: {shown}{more}")
    out += ["", "## Environment variable names referenced (heuristic; values never shown)", ""]
    out.append(", ".join(f"`{n}`" for n in s["env_var_names"]) or "- none found")
    out += ["", "## Largest source files (lines)", ""]
    out += [f"- {n:>6}  `{p}`" for n, p in s["largest_files"]]
    out += ["", f"## TODO/FIXME/HACK/XXX markers: {s['markers_total']}", ""]
    out += [f"- {n:>4}  `{p}`" for p, n in s["markers_top"]]
    if g.get("hotspots_12m"):
        out += ["", "## Git hotspots, last 12 months (commits touching file; lockfiles/docs excluded)", ""]
        out += [f"- {n:>4}  `{p}`" for p, n in g["hotspots_12m"]]
    if g.get("authors_12m") is not None:
        out += ["", f"## Authorship (12 months): {g['authors_12m']} authors; top author made {g.get('top_author_share_12m')}% of non-merge commits"]
    out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--max-files", type=int, default=50_000)
    a = ap.parse_args()
    root = Path(a.path).resolve()
    if not root.is_dir():
        print(f"error: {root} is not a directory", file=sys.stderr)
        return 2
    s, g = scan(root, a.max_files), git_info(root)
    if a.json:
        print(json.dumps({"root": str(root), "scan": s, "git": g}, indent=2))
    else:
        print(to_markdown(root, s, g))
    return 0


if __name__ == "__main__":
    sys.exit(main())
