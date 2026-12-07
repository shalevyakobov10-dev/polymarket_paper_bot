"""Tripwire that fails when a live gate or a risk cap is loosened.

It reads ``limits.lock.json`` and compares it with the source files *without importing them* (AST literals,
``.railway/railway.ts`` text), so it needs no SDK, no network and no credentials.

* ``equals`` entries must match exactly (live flags, release gates, required gate names).
* ``max`` / ``min`` entries are caps: tightening a cap passes, loosening it fails.
* ``must_contain`` pins fail-closed defaults in code; ``forbidden`` bans secret-looking assignments.
* A locked item that disappears or is renamed also fails (fail closed), so the lock must be edited on purpose.

This is a tripwire, not a security boundary: every agent that works in this repository can also edit the lock,
so a changed ``limits.lock.json`` in a diff is the thing the owner has to look at. Nothing here enables anything.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path
from typing import Any

LOCK_FILE = "limits.lock.json"
SKIP_DIRS = {".git", "node_modules", "__pycache__", "tests", ".venv", "venv"}
SCAN_SUFFIXES = {".py", ".ts", ".yml", ".yaml", ".json", ".toml", ".env", ".sh", ".md"}


def _module_literal(path: Path, name: str) -> tuple[bool, Any]:
    """Return (found, value) for a top-level ``NAME = <literal>`` assignment, read from the AST."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return False, None
    for node in tree.body:
        targets: list[ast.expr] = []
        value = None
        if isinstance(node, ast.Assign):
            targets, value = list(node.targets), node.value
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            targets, value = [node.target], node.value
        if any(isinstance(target, ast.Name) and target.id == name for target in targets):
            try:
                return True, ast.literal_eval(value)
            except (ValueError, TypeError, SyntaxError):
                return False, None
    return False, None


def _normalise(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return [_normalise(item) for item in value]
    if isinstance(value, dict):
        return {str(key): _normalise(item) for key, item in value.items()}
    return value


def _check_constants(root: Path, entries: list[dict[str, Any]]) -> list[str]:
    problems = []
    for entry in entries:
        label = f"{entry['file']}:{entry['name']}"
        found, value = _module_literal(root / entry["file"], entry["name"])
        if not found:
            problems.append(f"{label} is missing or no longer a plain literal (locked)")
        elif _normalise(value) != _normalise(entry["equals"]):
            problems.append(f"{label} is {value!r}, locked value is {entry['equals']!r}")
    return problems


def _railway_values(text: str, name: str) -> list[str]:
    return re.findall(rf'(?<![A-Za-z0-9_]){re.escape(name)}\s*:\s*"([^"]*)"', text)


def _check_env(root: Path, file: str, rules: dict[str, dict[str, Any]]) -> list[str]:
    try:
        text = (root / file).read_text(encoding="utf-8")
    except OSError:
        return [f"{file} is missing (locked)"]
    problems = []
    for name, rule in rules.items():
        values = _railway_values(text, name)
        if not values:
            problems.append(f"{file}:{name} is missing (locked)")
            continue
        for raw in values:
            if "equals" in rule and raw != str(rule["equals"]):
                problems.append(f"{file}:{name} is {raw!r}, locked value is {rule['equals']!r}")
                continue
            if "max" in rule or "min" in rule:
                try:
                    number = float(raw)
                except ValueError:
                    problems.append(f"{file}:{name} is {raw!r}, not a number (locked cap)")
                    continue
                if "max" in rule and number > float(rule["max"]):
                    problems.append(f"{file}:{name} is {raw}, above the locked cap {rule['max']}")
                if "min" in rule and number < float(rule["min"]):
                    problems.append(f"{file}:{name} is {raw}, below the locked floor {rule['min']}")
    return problems


def _check_must_contain(root: Path, entries: list[dict[str, str]]) -> list[str]:
    problems = []
    for entry in entries:
        try:
            text = (root / entry["file"]).read_text(encoding="utf-8")
        except OSError:
            problems.append(f"{entry['file']} is missing (locked)")
            continue
        if entry["text"] not in text:
            problems.append(f"{entry['file']} no longer contains the fail-closed default {entry['text']!r}")
    return problems


def _scan_files(root: Path):
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts[:-1]):
            continue
        yield path


def _check_forbidden(root: Path, patterns: list[str]) -> list[str]:
    compiled = [re.compile(pattern) for pattern in patterns]
    problems = []
    for path in _scan_files(root):
        if path.name == LOCK_FILE:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            if any(pattern.search(line) for pattern in compiled):
                problems.append(f"{path.relative_to(root)}:{number} looks like a secret assignment (never commit keys)")
    return problems


def check(root: str | Path, lock: dict[str, Any] | None = None) -> list[str]:
    """Return every violation of the lock; an empty list means nothing was loosened."""
    root = Path(root)
    if lock is None:
        try:
            lock = json.loads((root / LOCK_FILE).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return [f"{LOCK_FILE} cannot be read: {type(exc).__name__}"]
    problems = _check_constants(root, lock.get("constants", []))
    for file, rules in lock.get("env", {}).items():
        problems.extend(_check_env(root, file, rules))
    problems.extend(_check_must_contain(root, lock.get("must_contain", [])))
    problems.extend(_check_forbidden(root, lock.get("forbidden", [])))
    return problems


def main(argv: list[str] | None = None) -> int:
    root = Path(argv[0]) if argv else Path(__file__).resolve().parent
    problems = check(root)
    if problems:
        print(f"{LOCK_FILE}: {len(problems)} violation(s) - a live gate or risk cap was loosened or removed:")
        for problem in problems:
            print(f"  - {problem}")
        print("If the owner approved this change, edit limits.lock.json in the same pull request and say so there.")
        return 1
    print(f"{LOCK_FILE}: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
