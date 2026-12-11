"""Fail when a change adds more comments than AGENTS.md allows.

python3 scripts/check_comment_budget.py [--base REF] [PATH ...]
python3 scripts/check_comment_budget.py --hook < hook-input.json
"""

import argparse
import ast
import inspect
import io
import json
import re
import subprocess
import sys
import tokenize
from dataclasses import dataclass
from pathlib import Path

MAX_COMMENT_BLOCK = 2
MAX_PUBLIC_DOCSTRING = 3
MAX_MODULE_DOCSTRING = 5
DEFAULT_BASE = "origin/master"
PROJECT = Path(__file__).resolve().parents[1]

HASH_SUFFIXES = {".yml", ".yaml", ".toml", ".cfg", ".ini", ".sh"}
HASH_NAMES = {".flake8", ".gitignore", ".gitleaks.toml", "Dockerfile"}
SKIPPED_PREFIXES = (".agents/skills/", "static/vendor/")
SKIPPED_SUFFIXES = (".lock",)
DIRECTIVE = re.compile(
    r"#\s*(noqa\b|type:|pragma\b|fmt:|isort:|-\*-|!|pylint:|nosec\b)"
)
ALEMBIC_HEADER = re.compile(r"^(Revision ID|Revises|Create Date):")
HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
DIFF = (
    "-c",
    "core.quotePath=false",
    "diff",
    "-U0",
    "--inter-hunk-context=0",
    "--find-renames",
    "--no-color",
    "--no-ext-diff",
    "--no-textconv",
    "--ignore-submodules=all",
    "--src-prefix=a/",
    "--dst-prefix=b/",
)


@dataclass(frozen=True)
class Violation:
    path: str
    line: int
    message: str

    def __str__(self):
        return f"{self.path}:{self.line}: {self.message}"


def check_text(path, text, added):
    if not _checked(path):
        return []
    if path.endswith(".py"):
        return _check_python(path, text, added)
    return _check_blocks(path, _hash_comment_lines(text), added)


def _checked(path):
    if path.startswith(SKIPPED_PREFIXES) or path.endswith(SKIPPED_SUFFIXES):
        return False
    name = Path(path).name
    return (
        path.endswith(".py")
        or Path(path).suffix in HASH_SUFFIXES
        or name in HASH_NAMES
    )


def _hash_comment_lines(text):
    return {
        number
        for number, line in enumerate(text.split("\n"), start=1)
        if line.lstrip().startswith("#") and not _is_directive(line)
    }


def _is_directive(line):
    return DIRECTIVE.match(line.lstrip()) is not None


def _check_python(path, text, added):
    try:
        tree = ast.parse(text)
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (SyntaxError, tokenize.TokenError):
        return []
    lines = text.split("\n")
    comments = {
        token.start[0]
        for token in tokens
        if token.type == tokenize.COMMENT
        and not lines[token.start[0] - 1][: token.start[1]].strip()
        and not _is_directive(token.string)
    }
    violations = _check_blocks(path, comments, added)
    violations += _check_docstrings(path, tree, added)
    return sorted(violations, key=lambda violation: violation.line)


def _check_blocks(path, comment_lines, added):
    violations = []
    for start, end in _runs(comment_lines):
        size = end - start + 1
        if size > MAX_COMMENT_BLOCK and _touches(start, end, added):
            violations.append(
                Violation(
                    path,
                    start,
                    f"comment block of {size} lines "
                    f"(at most {MAX_COMMENT_BLOCK})",
                )
            )
    return violations


def _runs(numbers):
    runs = []
    for number in sorted(numbers):
        if runs and runs[-1][1] == number - 1:
            runs[-1][1] = number
        else:
            runs.append([number, number])
    return runs


def _touches(start, end, added):
    return any(start <= number <= end for number in added)


def _check_docstrings(path, tree, added):
    violations = []
    in_tests = path.startswith("tests/") or "/tests/" in path
    module = _docstring_node(tree)
    if module is not None and _node_touches(module, added) and in_tests:
        violations.append(
            Violation(path, module.lineno, "module docstring in a test file")
        )
    elif module is not None and _node_touches(module, added):
        size = _content_lines(module, skip_alembic_header=True)
        if size > MAX_MODULE_DOCSTRING:
            violations.append(
                Violation(
                    path,
                    module.lineno,
                    f"module docstring of {size} lines "
                    f"(at most {MAX_MODULE_DOCSTRING})",
                )
            )
    for node in ast.walk(tree):
        if not isinstance(
            node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        ):
            continue
        docstring = _docstring_node(node)
        if docstring is None or not _node_touches(docstring, added):
            continue
        message = _docstring_problem(node.name, docstring, in_tests)
        if message:
            violations.append(Violation(path, docstring.lineno, message))
    return violations


def _docstring_problem(name, docstring, in_tests):
    if in_tests:
        return f"docstring on {name} in a test file"
    if name.startswith("_") and not name.endswith("__"):
        return f"docstring on private {name}"
    size = _content_lines(docstring)
    if size > MAX_PUBLIC_DOCSTRING:
        return (
            f"docstring of {size} lines on {name} "
            f"(at most {MAX_PUBLIC_DOCSTRING})"
        )
    return None


def _docstring_node(node):
    body = getattr(node, "body", [])
    if (
        body
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        return body[0]
    return None


def _node_touches(node, added):
    return _touches(node.lineno, node.end_lineno, added)


def _content_lines(node, skip_alembic_header=False):
    lines = inspect.cleandoc(node.value.value).splitlines()
    return sum(
        1
        for line in lines
        if line.strip()
        and not (skip_alembic_header and ALEMBIC_HEADER.match(line))
    )


def added_lines(base, paths=(), cwd="."):
    since = _git(["merge-base", base, "HEAD"], cwd).strip()
    # A pathspec hides a rename's source, so diff everything and filter.
    diff = _parse_diff(_git([*DIFF, since], cwd))
    selected = _git(
        [
            "diff",
            "--name-only",
            "-z",
            "--ignore-submodules=all",
            since,
            "--",
            *paths,
        ],
        cwd,
    )
    added = {path: diff[path] for path in selected.split("\0") if path in diff}
    untracked = _git(
        ["ls-files", "--others", "--exclude-standard", "-z", "--", *paths],
        cwd,
    )
    for path in filter(None, untracked.split("\0")):
        added[path] = None
    return added


def _parse_diff(diff):
    added = {}
    path = None
    header = False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            header = True
        elif line.startswith("@@"):
            header = False
        if header and line.startswith("+++ "):
            target = line[4:].rstrip("\t")
            path = target[2:] if target.startswith("b/") else None
            if path is not None:
                added.setdefault(path, set())
            continue
        match = HUNK.match(line)
        if match and path is not None:
            start = int(match.group(1))
            count = int(match.group(2) or 1)
            added[path].update(range(start, start + count))
    return added


def _git(arguments, cwd):
    return subprocess.run(
        ["git", "--literal-pathspecs", "-c", "core.fsmonitor=false"]
        + list(arguments),
        cwd=cwd,
        check=True,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    ).stdout


def check_changes(base, paths=(), cwd="."):
    violations = []
    root = Path(cwd)
    for path, added in sorted(added_lines(base, paths, cwd).items()):
        file = root / path
        if not file.is_file():
            continue
        text = file.read_text(encoding="utf-8-sig", errors="replace")
        if added is None:
            added = set(range(1, text.count("\n") + 2))
        violations += check_text(path, text, added)
    return violations


def run_hook(stdin, base, stderr):
    try:
        event = json.load(stdin)
        file_path = Path(event["tool_input"]["file_path"]).resolve()
        root = _worktree_of(file_path)
        if root is None:
            return 0
        relative = file_path.relative_to(root).as_posix()
        violations = check_changes(base, [relative], root)
    except Exception:
        return 0
    if not violations:
        return 0
    _report(violations, stderr)
    return 2


def _worktree_of(file_path):
    # Git runs only in this repository's worktrees, never in a foreign one.
    listing = _git(["worktree", "list", "--porcelain", "-z"], PROJECT)
    roots = [
        Path(entry.removeprefix("worktree ")).resolve()
        for entry in listing.split("\0")
        if entry.startswith("worktree ")
    ]
    inside = [root for root in roots if file_path.is_relative_to(root)]
    root = max(inside, key=lambda root: len(root.parts), default=None)
    if root is None or _common_dir(root) != _common_dir(PROJECT):
        return None
    return root


def _common_dir(path):
    found = _git(
        ["rev-parse", "--path-format=absolute", "--git-common-dir"], path
    )
    return Path(found.strip()).resolve()


def _report(violations, stream):
    for violation in violations:
        print(violation, file=stream)
    print(
        "Shorten or remove these comments; put the explanation in the "
        "PR description or the journal (AGENTS.md, Comments).",
        file=stream,
    )


def main(argv=None, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default=DEFAULT_BASE)
    parser.add_argument("--hook", action="store_true")
    parser.add_argument("paths", nargs="*")
    arguments = parser.parse_args(argv)
    if arguments.hook:
        return run_hook(stdin, arguments.base, stderr)
    try:
        root = Path(_git(["rev-parse", "--show-toplevel"], ".").strip())
        paths = [
            Path(path).resolve().relative_to(root.resolve()).as_posix()
            for path in arguments.paths
        ]
        violations = check_changes(arguments.base, paths, root)
    except subprocess.CalledProcessError as error:
        print(f"git failed: {error.stderr.strip()}", file=stderr)
        return 1
    except ValueError as error:
        print(f"error: {error}", file=stderr)
        return 1
    if violations:
        _report(violations, stdout)
        return 1
    print("Comment budget: OK", file=stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
