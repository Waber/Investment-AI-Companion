import io
import json
import subprocess
import textwrap
from pathlib import Path

import pytest

from scripts import check_comment_budget as budget

ROOT = Path(__file__).resolve().parents[1]


def check(path, source, added=None):
    text = textwrap.dedent(source).lstrip("\n")
    if added is None:
        added = set(range(1, len(text.splitlines()) + 1))
    return [str(v) for v in budget.check_text(path, text, added)]


def test_two_comment_lines_pass_and_three_fail():
    assert check("app/a.py", "# one\n# two\nx = 1\n") == []
    assert check("app/a.py", "# one\n# two\n# three\nx = 1\n") == [
        "app/a.py:1: comment block of 3 lines (at most 2)"
    ]


def test_an_old_block_the_change_does_not_touch_passes():
    source = "# one\n# two\n# three\nx = 1\n"
    assert check("app/a.py", source, added={4}) == []
    assert check("app/a.py", source, added={2}) != []


def test_a_blank_line_splits_a_block():
    assert check("app/a.py", "# one\n# two\n\n# three\n# four\n") == []


def test_inline_comments_directives_and_strings_do_not_count():
    source = """
        x = 1  # one
        y = 2  # two
        z = 3  # three
        # noqa: E501
        # type: ignore
        # pragma: no cover
        TEXT = '''
        # not a comment
        # still a string
        # still a string
        '''
    """
    assert check("app/a.py", source) == []


def test_private_function_docstring_fails_and_dunder_passes():
    source = '''
        class Thing:
            def __init__(self):
                """Build it."""

            def _helper(self):
                """Help."""
    '''
    assert check("app/a.py", source) == [
        "app/a.py:6: docstring on private _helper"
    ]


def test_public_docstring_allows_three_lines():
    three = '''
        def run():
            """One.

            Two.
            Three.
            """
    '''
    four = '''
        def run():
            """One.

            Two.
            Three.
            Four.
            """
    '''
    assert check("app/a.py", three) == []
    assert check("app/a.py", four) == [
        "app/a.py:2: docstring of 4 lines on run (at most 3)"
    ]


def test_async_functions_follow_the_same_rules():
    source = '''
        async def _fetch():
            """Fetch."""
    '''
    assert check("app/a.py", source) == [
        "app/a.py:2: docstring on private _fetch"
    ]


@pytest.mark.parametrize("path", ["tests/test_a.py", "app/tests/test_a.py"])
def test_any_docstring_in_a_test_file_fails(path):
    source = '''
        def test_it():
            """Checks it."""


        class TestThing:
            """Group."""
    '''
    assert check(path, source) == [
        f"{path}:2: docstring on test_it in a test file",
        f"{path}:6: docstring on TestThing in a test file",
    ]


def test_a_module_docstring_in_a_test_file_fails():
    assert check("tests/test_a.py", '"""Tests."""\nx = 1\n') == [
        "tests/test_a.py:1: module docstring in a test file"
    ]


def test_an_old_test_module_docstring_the_change_does_not_touch_passes():
    assert check("tests/test_a.py", '"""Tests."""\nx = 1\n', added={2}) == []


def test_a_long_test_module_docstring_is_reported_once():
    long = '"""' + "\n".join(f"Line {n}." for n in range(6)) + '\n"""\n'
    assert check("tests/test_a.py", long) == [
        "tests/test_a.py:1: module docstring in a test file"
    ]


@pytest.mark.parametrize(
    "path, source, line",
    [
        ("config.yml", "a: '\x0c'\n# 1\n# 2\n# 3\n", 2),
        ("app/a.py", "x = '\x0c'\nif x:\n # 1\n # 2\n # 3\n x\n", 3),
    ],
)
def test_a_form_feed_does_not_shift_comment_lines(path, source, line):
    assert check(path, source) == [
        f"{path}:{line}: comment block of 3 lines (at most 2)"
    ]


def test_a_byte_order_mark_and_a_form_feed_keep_line_numbers(repo):
    (repo / "app" / "bom.py").write_bytes(
        "\ufeffx = '\x0c'\n# 1\n# 2\n# 3\n".encode()
    )
    found = [str(v) for v in budget.check_changes("main", cwd=repo)]
    assert found == ["app/bom.py:2: comment block of 3 lines (at most 2)"]


def test_module_docstring_allows_five_lines_and_alembic_headers():
    alembic = '''
        """Convert amounts.

        Revision ID: 0014
        Revises: 0013
        Create Date: 2026-12-11

        One.
        Two.
        Three.
        Four.
        """
    '''
    long = '"""' + "\n".join(f"Line {n}." for n in range(6)) + '\n"""\n'
    assert check("alembic/versions/0014_x.py", alembic) == []
    assert check("app/a.py", long) == [
        "app/a.py:1: module docstring of 6 lines (at most 5)"
    ]


def test_a_docstring_the_change_does_not_touch_passes():
    source = '''
        def _helper():
            """Help."""
            return 1
    '''
    assert check("app/a.py", source, added={3}) == []


def test_an_old_module_docstring_the_change_does_not_touch_passes():
    long = '"""' + "\n".join(f"Line {n}." for n in range(6)) + '\n"""\nx = 1\n'
    assert check("app/a.py", long, added={8}) == []


def test_a_word_that_starts_like_a_directive_is_a_comment():
    source = "# pragmatic\n# nosecurity\n# drop the # type: ignore\nx = 1\n"
    assert check("app/a.py", source) == [
        "app/a.py:1: comment block of 3 lines (at most 2)"
    ]


def test_a_file_that_does_not_parse_is_left_to_other_checks():
    assert check("app/a.py", "def broken(:\n# a\n# b\n# c\n") == []


@pytest.mark.parametrize(
    "path",
    [
        ".github/workflows/x.yml",
        ".pre-commit-config.yaml",
        "pyproject.toml",
        "setup.cfg",
        "alembic.ini",
        ".flake8",
        ".gitignore",
        "docker/Dockerfile",
        "run.sh",
    ],
)
def test_hash_comments_in_config_files_count(path):
    assert check(path, "# one\n# two\n# three\nkey: 1\n") == [
        f"{path}:1: comment block of 3 lines (at most 2)"
    ]


def test_indented_comments_in_a_workflow_count():
    source = """
        steps:
          # one
          # two
          # three
          - run: echo
    """
    assert check(".github/workflows/x.yml", source) == [
        ".github/workflows/x.yml:2: comment block of 3 lines (at most 2)"
    ]


@pytest.mark.parametrize(
    "path",
    [
        "requirements-dev.lock",
        "static/vendor/htmx.py",
        ".agents/skills/security-audit/x.py",
        "README.md",
    ],
)
def test_generated_vendored_and_prose_files_are_skipped(path):
    assert check(path, "# one\n# two\n# three\n") == []


def test_a_shebang_does_not_start_a_block():
    assert check("run.sh", "#!/bin/sh\n# one\n# two\necho\n") == []


def test_diff_parser_reads_added_ranges_and_skips_deletions():
    diff = textwrap.dedent("""
        diff --git a/app/a.py b/app/a.py
        --- a/app/a.py
        +++ b/app/a.py
        @@ -1,0 +2,3 @@
        +++ b/other.py
        @@ -5 +8 @@
        --- x
        +++ b/other.py
        @@ -9 +12 @@
        @@ -20,4 +30,0 @@
        diff --git a/gone.py b/gone.py
        --- a/gone.py
        +++ /dev/null
        @@ -1,2 +0,0 @@
        """)
    assert budget._parse_diff(diff) == {"app/a.py": {2, 3, 4, 8, 12}}


def git(repo, *arguments):
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=Test",
            "-c",
            "user.email=test@example.invalid",
            "-c",
            "commit.gpgsign=false",
            *arguments,
        ],
        cwd=repo,
        check=True,
        capture_output=True,
    )


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setattr(budget, "PROJECT", tmp_path.resolve())
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "old.py").write_text("# a\n# b\n# c\nx = 1\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-q", "-m", "base")
    git(tmp_path, "checkout", "-q", "-b", "work")
    return tmp_path


def test_changes_since_the_base_are_checked(repo):
    (repo / "app" / "old.py").write_text("# a\n# b\n# c\nx = 2\n")
    (repo / "app" / "new.py").write_text("def _f():\n    '''Doc.'''\n")
    git(repo, "add", "app/new.py")
    git(repo, "commit", "-q", "-m", "new")
    (repo / "app" / "loose.py").write_text("# 1\n# 2\n# 3\n")
    found = [str(v) for v in budget.check_changes("main", cwd=repo)]
    assert found == [
        "app/loose.py:1: comment block of 3 lines (at most 2)",
        "app/new.py:2: docstring on private _f",
    ]


def test_the_last_line_of_a_new_file_without_a_newline_counts(repo):
    (repo / "app" / "tail.py").write_text("def _f():\n    'Doc.'")
    found = [str(v) for v in budget.check_changes("main", cwd=repo)]
    assert found == ["app/tail.py:2: docstring on private _f"]


def test_the_repository_fsmonitor_does_not_run(repo, tmp_path_factory):
    marker = tmp_path_factory.mktemp("fsmonitor") / "ran"
    hook = marker.parent / "hook.sh"
    hook.write_text(f'#!/bin/sh\ntouch "{marker}"\nexit 1\n')
    hook.chmod(0o755)
    git(repo, "config", "core.fsmonitor", str(hook))
    (repo / "app" / "old.py").write_text("# a\n# b\n# c\nx = 2\n")
    budget.check_changes("main", cwd=repo)
    assert not marker.exists()


def test_the_repository_textconv_does_not_run(repo, tmp_path_factory):
    marker = tmp_path_factory.mktemp("textconv") / "ran"
    (repo / ".git" / "info" / "attributes").write_text("* diff=x\n")
    git(repo, "config", "diff.x.textconv", f'touch "{marker}"; cat')
    (repo / "app" / "old.py").write_text("# a\n# b\n# changed\nx = 1\n")
    found = budget.check_changes("main", cwd=repo)
    assert [v.line for v in found] == [1]
    assert not marker.exists()


def test_paths_limit_the_check(repo):
    (repo / "app" / "loose.py").write_text("# 1\n# 2\n# 3\n")
    (repo / "app" / "other.py").write_text("# 1\n# 2\n# 3\n")
    found = budget.check_changes("main", ["app/other.py"], cwd=repo)
    assert [v.path for v in found] == ["app/other.py"]


def test_commits_on_the_base_after_the_branch_point_are_not_checked(repo):
    git(repo, "checkout", "-q", "main")
    (repo / "app" / "old.py").write_text("x = 1\n")
    git(repo, "commit", "-q", "-am", "trim")
    git(repo, "checkout", "-q", "work")
    assert budget.check_changes("main", cwd=repo) == []


def test_ignored_files_are_not_checked(repo):
    (repo / ".gitignore").write_text("ignored.py\n")
    (repo / "ignored.py").write_text("# 1\n# 2\n# 3\n")
    assert budget.check_changes("main", cwd=repo) == []


def test_a_changed_symlink_to_a_directory_is_skipped(repo):
    (repo / "skills").mkdir()
    (repo / "skills" / "x.py").write_text("x = 1\n")
    (repo / "link").symlink_to("skills")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "link")
    assert budget.check_changes("main", cwd=repo) == []


def test_bytes_that_are_not_utf8_do_not_stop_the_check(repo):
    (repo / "app" / "data.csv").write_bytes(b"caf\xe9\n")
    (repo / "app" / "new.py").write_text("# 1\n# 2\n# 3\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "latin-1")
    found = budget.check_changes("main", cwd=repo)
    assert [v.path for v in found] == ["app/new.py"]


@pytest.mark.parametrize("name", ["app/my file.py", "app/żółw.py"])
def test_committed_paths_with_spaces_or_non_ascii_are_checked(repo, name):
    (repo / name).write_text("# 1\n# 2\n# 3\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "name")
    assert [v.path for v in budget.check_changes("main", cwd=repo)] == [name]


@pytest.mark.parametrize(
    "setting",
    [
        None,
        "diff.noprefix=true",
        "diff.mnemonicPrefix=true",
        "diff.renames=false",
        "diff.interHunkContext=5",
        "diff.external=true",
        "color.diff=always",
    ],
)
def test_a_renamed_file_counts_only_its_edits(repo, setting):
    code = "".join(f"x{n} = {n}\n" for n in range(10))
    (repo / "app" / "big.py").write_text("# a\n# b\n# c\n" + code)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "big")
    git(repo, "branch", "-f", "main")
    if setting:
        git(repo, "config", *setting.split("="))
    git(repo, "mv", "app/big.py", "app/moved.py")
    edited = "y = 0\n# a\n# b\n# c\n" + code.replace("x0 = 0", "x0 = 1")
    (repo / "app" / "moved.py").write_text(edited)
    (repo / "app" / "new.py").write_text("# 1\n# 2\n# 3\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "move")
    found = [str(v) for v in budget.check_changes("main", cwd=repo)]
    assert found == ["app/new.py:1: comment block of 3 lines (at most 2)"]
    moved = hook_input(repo / "app" / "moved.py")
    assert budget.run_hook(moved, "main", io.StringIO()) == 0


def hook_input(path):
    return io.StringIO(json.dumps({"tool_input": {"file_path": str(path)}}))


def test_hook_reports_a_violation_with_exit_code_2(repo):
    target = repo / "app" / "loose.py"
    target.write_text("# 1\n# 2\n# 3\n")
    stderr = io.StringIO()
    assert budget.run_hook(hook_input(target), "main", stderr) == 2
    assert "app/loose.py:1: comment block of 3 lines" in stderr.getvalue()
    assert "AGENTS.md" in stderr.getvalue()


def test_hook_resolves_a_symlinked_project_path(repo, tmp_path_factory):
    link = tmp_path_factory.mktemp("link") / "repo"
    link.symlink_to(repo)
    (repo / "app" / "loose.py").write_text("# 1\n# 2\n# 3\n")
    stdin = hook_input(link / "app" / "loose.py")
    assert budget.run_hook(stdin, "main", io.StringIO()) == 2


def test_hook_runs_git_only_in_the_project(repo, monkeypatch):
    other = repo.parent / (repo.name + "-other")
    other.mkdir()
    git(other, "init", "-q")
    target = other / "x.py"
    target.write_text("# 1\n# 2\n# 3\n")
    real, places = budget._git, []
    monkeypatch.setattr(
        budget,
        "_git",
        lambda arguments, cwd: places.append(cwd) or real(arguments, cwd),
    )
    assert budget.run_hook(hook_input(target), "main", io.StringIO()) == 0
    assert places == [budget.PROJECT]


def test_hook_checks_a_worktree_outside_the_project(repo):
    outside = repo.parent / (repo.name + "-wt")
    git(repo, "worktree", "add", "-q", "-b", "wt", str(outside))
    target = outside / "app" / "loose.py"
    target.write_text("# 1\n# 2\n# 3\n")
    stderr = io.StringIO()
    assert budget.run_hook(hook_input(target), "main", stderr) == 2
    assert stderr.getvalue().startswith("app/loose.py:1:")


def test_a_nested_foreign_repository_runs_none_of_its_commands(
    repo, tmp_path_factory
):
    marker = tmp_path_factory.mktemp("nested") / "ran"
    nested = repo / "vendor"
    nested.mkdir()
    git(nested, "init", "-q", "-b", "main")
    (nested / ".gitattributes").write_text("* diff=x filter=x\n")
    (nested / "x.py").write_text("# 1\n# 2\n# 3\n")
    git(nested, "add", "-A")
    git(nested, "commit", "-q", "-m", "base")
    for key in ("diff.x.textconv", "filter.x.clean", "core.fsmonitor"):
        git(nested, "config", key, f'touch "{marker}"; cat')
    (nested / "x.py").write_text("# 1\n# 2\n# 3\n# 4\n")
    budget.run_hook(hook_input(nested / "x.py"), "main", io.StringIO())
    assert not marker.exists()


def test_hook_refuses_a_worktree_whose_git_file_points_elsewhere(
    repo, tmp_path_factory
):
    other = tmp_path_factory.mktemp("other")
    git(other, "init", "-q", "-b", "main")
    git(other, "commit", "-q", "--allow-empty", "-m", "base")
    outside = repo.parent / (repo.name + "-wt")
    git(repo, "worktree", "add", "-q", "-b", "wt", str(outside))
    (outside / ".git").write_text(f"gitdir: {other / '.git'}\n")
    target = outside / "app" / "loose.py"
    target.write_text("# 1\n# 2\n# 3\n")
    assert budget.run_hook(hook_input(target), "main", io.StringIO()) == 0


def test_a_submodule_runs_none_of_its_commands(repo, tmp_path_factory):
    marker = tmp_path_factory.mktemp("submodule") / "ran"
    nested = repo / "vendor"
    nested.mkdir()
    git(nested, "init", "-q", "-b", "main")
    (nested / ".gitattributes").write_text("* filter=x\n")
    (nested / "x.py").write_text("x = 1\n")
    git(nested, "add", "-A")
    git(nested, "commit", "-q", "-m", "base")
    git(repo, "add", "vendor")
    git(nested, "config", "filter.x.clean", f'touch "{marker}"; cat')
    (nested / "x.py").write_text("x = 2\n")
    (repo / "app" / "loose.py").write_text("# 1\n# 2\n# 3\n")
    found = budget.check_changes("main", cwd=repo)
    assert [v.path for v in found] == ["app/loose.py"]
    stdin = hook_input(repo / "app" / "loose.py")
    assert budget.run_hook(stdin, "main", io.StringIO()) == 2
    assert not marker.exists()


def test_main_reports_a_path_outside_the_repository(repo, monkeypatch):
    monkeypatch.chdir(repo)
    stderr = io.StringIO()
    code = budget.main(["--base", "main", str(repo.parent)], stderr=stderr)
    assert code == 1
    assert stderr.getvalue().startswith("error: ")


def test_paths_are_literal_not_patterns(repo):
    (repo / "app" / "*.py").write_text("# 1\n# 2\n# 3\n")
    (repo / "app" / "other.py").write_text("# 1\n# 2\n# 3\n")
    found = budget.check_changes("main", ["app/*.py"], cwd=repo)
    assert [v.path for v in found] == ["app/*.py"]


def test_main_works_from_a_subdirectory(repo, monkeypatch):
    (repo / "app" / "new.py").write_text("# 1\n# 2\n# 3\n")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "new")
    monkeypatch.chdir(repo / "app")
    out = io.StringIO()
    assert budget.main(["--base", "main", "new.py"], stdout=out) == 1
    assert out.getvalue().startswith("app/new.py:1:")


def test_main_reports_a_git_failure_in_one_line(repo, monkeypatch):
    monkeypatch.chdir(repo)
    stderr = io.StringIO()
    assert budget.main(["--base", "missing"], stderr=stderr) == 1
    assert stderr.getvalue().startswith("git failed: ")
    assert stderr.getvalue().count("\n") == 1


def test_hook_passes_a_clean_file(repo):
    target = repo / "app" / "clean.py"
    target.write_text("x = 1  # fine\n")
    assert budget.run_hook(hook_input(target), "main", io.StringIO()) == 0


@pytest.mark.parametrize(
    "stdin",
    ["not json", "{}", '{"tool_input": {"file_path": "/nonexistent/x.py"}}'],
)
def test_hook_never_blocks_on_its_own_errors(stdin):
    assert budget.run_hook(io.StringIO(stdin), "main", io.StringIO()) == 0


def test_main_exit_codes(repo, monkeypatch):
    monkeypatch.chdir(repo)
    out = io.StringIO()
    assert budget.main(["--base", "main"], stdout=out) == 0
    assert out.getvalue() == "Comment budget: OK\n"
    (repo / "app" / "loose.py").write_text("# 1\n# 2\n# 3\n")
    out = io.StringIO()
    assert budget.main(["--base", "main"], stdout=out) == 1
    assert out.getvalue().startswith("app/loose.py:1:")


def test_main_hook_mode_reads_stdin(repo):
    target = repo / "app" / "loose.py"
    target.write_text("# 1\n# 2\n# 3\n")
    stderr = io.StringIO()
    code = budget.main(
        ["--hook", "--base", "main"], stdin=hook_input(target), stderr=stderr
    )
    assert code == 2


def test_claude_hook_and_ci_run_this_script():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    command = settings["hooks"]["PostToolUse"][0]["hooks"][0]["command"]
    workflow = (
        ROOT / ".github" / "workflows" / "comment-budget.yml"
    ).read_text()
    assert command.startswith('[ -n "$CLAUDE_PROJECT_DIR" ] || exit 0;')
    assert 'scripts/check_comment_budget.py"; [ -f "$f" ]' in command
    assert command.endswith('python3 -I "$f" --hook')
    assert "scripts/check_comment_budget.py --base" in workflow


def test_claude_code_asks_before_editing_the_hook_script_or_settings():
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    rules = set(settings["permissions"]["ask"])
    targets = [
        "scripts/check_comment_budget.py",
        ".claude/settings.json",
        ".claude/settings.local.json",
    ]
    assert rules == {
        f"Edit(/{prefix}{target})"
        for prefix in ("", ".claude/worktrees/*/")
        for target in targets
    }
    assert (ROOT / targets[0]).is_file()
    assert (ROOT / targets[1]).is_file()
    assert "defaultMode" not in settings["permissions"]


@pytest.mark.parametrize("missing", ["script", "project"])
def test_the_hook_command_skips_a_checkout_without_the_script(
    tmp_path, missing
):
    project = str(tmp_path) if missing == "script" else ""
    settings = json.loads((ROOT / ".claude" / "settings.json").read_text())
    command = settings["hooks"]["PostToolUse"][0]["hooks"][0]["command"]
    result = subprocess.run(
        ["sh", "-c", command],
        env={"CLAUDE_PROJECT_DIR": project, "PATH": "/usr/bin:/bin"},
        input="{}",
        text=True,
        capture_output=True,
    )
    assert (result.returncode, result.stderr) == (0, "")


@pytest.mark.parametrize(
    "path", [".claude/settings.local.json", ".claude/worktrees/x/y.py"]
)
def test_git_ignores_claude_local_settings_and_worktrees(path):
    result = subprocess.run(
        [
            "git",
            "-c",
            "core.excludesFile=/dev/null",
            "check-ignore",
            "-q",
            path,
        ],
        cwd=ROOT,
    )
    assert result.returncode == 0
