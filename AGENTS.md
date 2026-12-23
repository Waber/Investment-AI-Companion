# AGENTS.md

## About me

- I am Przemek (also called Przemo), an experienced test automation engineer. I code mostly in Java and am learning Python.
- Explain how your code works in the chat or the pull request description, not in code comments. The code itself should read without them: clear names, small functions, and tests that show the behaviour.

## Working Agreements

- Answer in the language used by the user. Keep code, identifiers, and technical documentation in English.
- Explain non-obvious implementation choices clearly enough for a developer still learning this codebase. Put the explanation in the chat, the PR description, or the journal; the code keeps at most the two-line reason that "Comments" allows.
- Work on a dedicated branch for non-trivial changes.
- Keep changes focused, testable, and close to existing project patterns.
- Prefer small domain/service boundaries over broad rewrites.
- Do not remove user changes or untracked files unless explicitly requested.

## Git Workflow

Use rebase so history stays a straight line. Linear history is easier to read, bisect, and review than a graph of merge commits.

- Update a feature branch by rebasing onto the latest `origin/master` (`git fetch`, then `git rebase origin/master`). Never merge `master` into the feature branch.
- Pull with rebase (`git pull --rebase`, or `git config pull.rebase true` in this repository so later pulls rebase by default) so a routine update does not create a local merge commit.
- Before opening or updating a pull request, keep the branch's commits focused and meaningful. Tidying your own unpublished or feature-branch commits with interactive rebase is fine.
- After rebasing a feature branch that was already pushed, push only with `--force-with-lease`, and only on the agent's or author's own feature branch. Never force-push or rewrite history on `master` or on shared branches. On a branch someone else also pushes to, coordinate before rebasing, or rebase only right before merge.
- Integrate pull requests with GitHub's "Rebase and merge" so `master` stays linear. "Rebase and merge" is enforceable only when the repository has "Allow rebase merging" enabled (optionally with merge commits disabled); changing those repository settings is the user's decision, not an agent's. Agents must not merge a pull request unless the user explicitly authorizes it.
- If a rebase hits conflicts, resolve them carefully so both sides' intent is preserved, rerun the relevant tests, and if unsure stop and report rather than guessing.

## Journal And Delivery

- Update `docs/development-journal.md` for each delivered iteration.
- Record scope, decisions, verification commands, AI model used, and time tracking.
- For deeper tasks, use PM/Analyst, Engineer, and QA/Reviewer roles or subagents.
- If priorities change, record what is implemented and what remains in the backlog.

## Session Continuity And Checkpoints

- The account-usage rule in this bullet applies only to the Grok bot. Przemek
  decided on 2026-11-26 that other agents (Claude, Codex, Cursor) do not stop
  at a usage threshold.
  Grok: check account usage before work and after each meaningful stage. At 80% consumed
  (or a different threshold explicitly set by the user for the current session)
  in either available usage window, stop starting tasks, checkpoint current work,
  and notify the user before continuing. Begin wrapping up earlier when needed
  to leave room for verification, review and commits. These are account limits,
  not a measurement of remaining conversation context. Never redeem a reset
  without explicit authorization; wait for the user's continuation after reset.

- At the start of a new session, read `docs/work-state.md`, the latest development journal entry, and the linked plan or review before choosing the next task.
- Before an anticipated context handoff, context compaction, usage-limit interruption, or user-requested pause, checkpoint at a safe boundary while tools are still available.
- Commit only the current task's deliberate changes on its working branch. A partial checkpoint must be clearly labeled WIP and must not be merged or described as finished. Preserve unrelated changes, secrets, local configuration, and untracked user files.
- Update `docs/work-state.md` with the branch, completed work, incomplete work, test results and unrun checks, active agents, blockers, and the exact next action. Keep this file current rather than accumulating conflicting snapshots.
- Record the actual checkpoint or stop reason. For an approaching usage limit, explicitly record that reason; use available usage information and do not invent a limit, credit balance, or reset time. Distinguish an anticipated pause from a limit already reached.
- Context compaction alone does not cancel the task. Resume from the checkpoint and continue authorized work when capacity is available; do not ask for approval again solely because context was compacted.
- When a session is interrupted too abruptly to commit, the next session must inspect the working tree and preserve unfinished changes before resuming.

## Security-audit skill

The Cloudflare `security-audit` skill in this repository is guidance unless the owner asks for a full audit. The rules in this section are instructions to the agent. They are not an enforced sandbox. They do not prevent an injected action, and they do not constrain the agent's other tools. The files under `.agents/skills/security-audit/` are the installed upstream copy. Do not edit those files, and do not replace the Claude Code link with a second copy. Leave the files and `skills-lock.json` unchanged. `computedHash` was not recomputed, so this file does not claim that the hash matches the tree.

- A security question, a focused review, or a check of one finding stays in guidance mode. Do not start the multi-agent six-phase audit, create an audit output directory, or write audit report artifacts unless the owner explicitly asks for a full security audit or a pen-test of this repository or of a named path.
- Grok bot only (the usage rule above applies only to Grok): before that full audit, check account usage in every window this session can actually read. If usage is at or above 80%, or at or above a lower threshold the owner set for the session, do not start. Checkpoint and wait. If the usage meter is not available, say so. Do not invent a percentage, a balance, or a reset time, and do not start the full audit on a guessed figure.
- `.claude/skills/security-audit` is a Git symlink (index mode `120000`). The stored link text is `../../.agents/skills/security-audit` (35 bytes, no trailing newline). When the checkout can create symlinks, that path is a directory link, and Claude Code can read `SKILL.md` through it.
- When `core.symlinks` is false, Git checks that symlink out as a plain text file containing the link text (`git help config`). `git clone` and `git init` probe whether this process can create a symlink and set `core.symlinks` from that probe.
- On Windows, a real symlink still needs symlink support enabled and the right to create one: Developer Mode on a recent Windows 10, or `SeCreateSymbolicLinkPrivilege`. `core.symlinks=true` without that right does not create the link. See https://gitforwindows.org/symbolic-links.
- Where the checkout is a plain text file, there is no `SKILL.md` inside a directory at `.claude/skills/security-audit`, so Claude Code does not discover the skill there. Agents that read `.agents/skills/security-audit/` still do. Keep the one symlink. A second copy of the files can diverge from the installed copy. Do not treat `computedHash` as a check that either copy matches the hash.

## Team agents

Each Grok Bot team role has a Claude Code subagent in `.claude/agents/<name>/<name>.md` (issue #143). Claude Code finds them by scanning `.claude/agents/` recursively and calls them by the `name` in the frontmatter. Subagents load this file too, so a rule here applies to all of them.

| Agent | Role | Edits files |
| --- | --- | --- |
| `developer` | Backend: models, repositories, API routes, domain modules, Alembic, scripts, fixtures, backend tests. | yes |
| `frontend-developer` | `/ui`: Jinja2 templates, HTMX, CSS, PL/EN catalog, UI tests. | yes |
| `qa-engineer` | Verifies a pull-request head with tests: gaps, regressions, CI gate commands. | tests |
| `security-engineer` | Read-only security review of a change or plan. | no |
| `code-reviewer` | Read-only pull-request review through `/review-pr`. | no |
| `project-manager` | Status, backlog, next steps; writes an issue only when Przemek asks. | no |
| `researcher` | Not added yet. | |

Review order for each new pull-request head, the order the Grok Bot team used:

1. The QA Engineer verifies the head with tests. When the change is security-relevant (write paths, input handling, forms, escaping, error handling, configuration, auth, dependencies, data collectors, fetched or AI content), the Security Engineer reviews the same head in parallel.
2. The Code Reviewer reviews that head (`/review-pr <N>`) after QA and Security.
3. Przemek decides the merge. A push after a review starts again at step 1 for the new delta.

An agent definition points to this section and does not restate the order.

## Code Reviewer Agent

The `code-reviewer` agent (`.claude/agents/code-reviewer/code-reviewer.md`) is the Code Reviewer role from issue #102. It follows `REVIEW.md` and the path rules in `.agents/review/instructions.toml`, the way GitLab Duo follows `.gitlab/duo/mr-review-instructions.yaml`.

- When: on every pull request before asking Przemek to merge it, and again after new pushes. A later round reviews only what changed since the last reviewed head and does not repeat earlier findings.
- How: `/review-pr <N>` in Claude Code. It returns the review in the terminal. `/review-pr <N> --post` also creates a PENDING GitHub review: inline comments plus the summary, visible only to Przemek until he submits it.
- The agent is read-only and never posts. Only the skill posts, and only with `--post`. Nothing approves, submits a review, resolves a thread, or merges. These are instructions, not an enforced sandbox.
- Other agents (Cursor, Codex, Grok) can follow the same files: `REVIEW.md`, `.agents/review/instructions.toml`, and the output format in `.claude/agents/code-reviewer/code-reviewer.md`.
- A new `.claude/agents/` directory is picked up after Claude Code restarts. Changes to an existing file apply to the next delegation.

## Investment Domain Rules

- Show source, data freshness, assumptions, risks, and uncertainty for market data, scores, AI analysis, and signals.
- Research write-ups use scenarios: base case, upside case, downside case, and thesis-breakers.
- The application, together with an agent, may issue buy and sell signals. Raul decided on 2026-10-10 that the product does not need a notice that this is not investment advice. Do not add that notice to new copy. The rule is recorded in `docs/product-requirements.md` section 12.
- The shipped `/ui` demo still contains the older disclaimer banner. That banner is no longer a product requirement.
- Never infer a private portfolio, risk tolerance, or investment style from unavailable chat history. Use explicit project data or user-provided inputs.
- Real portfolios and the later AI Portfolio stay explicit and editable. Do not put Przemek's real holdings into a model prompt unless he includes them on that request. The AI Portfolio's own virtual cash and positions are inputs to the model that manages that portfolio.

## Quality Gates

- Add or update tests for behavior changes.
- Do not call live market-data providers in automated tests.
- Keep comments within the budget in "Comments" below.
- Use deterministic fakes for external providers.
- Run the relevant pytest suite before claiming completion.
- Read `REVIEW.md` before you review a pull request or ask for a review. It says what failure looks like in this repository, which severity labels to use, and how to write the summary.

## Comments

A comment has to earn its place. Prefer a better name, a smaller function, or a test over a comment.

- Docstrings and comments in configuration files (YAML, TOML, shell) count as comments.
- A `#` comment explains a non-obvious decision, a workaround, or a known limitation, in at most two lines. It does not restate the code, list the cases the tests already show, or tell the history of a change: that goes in the PR description or the journal.
- Private functions and methods, and everything in `tests/`, have no docstring. A public function or class has at most three lines of docstring, and a module at most five (Alembic's `Revision ID`, `Revises` and `Create Date` lines do not count).
- `scripts/check_comment_budget.py` checks the lines a change adds against these limits. Changing one line of an old block or docstring makes the whole block count, and code moved into a new file counts as added, so shorten its comments while you are there. CI runs it on every pull request (`.github/workflows/comment-budget.yml`), and the Claude Code hook in `.claude/settings.json` runs it after every edit. Run `python3 scripts/check_comment_budget.py` before you push. Because the hook runs that script automatically, `ask` rules in `.claude/settings.json` make Claude Code ask Przemek, while the session's working directory is the repository root, before it edits the script, `.claude/settings.json` or `.claude/settings.local.json` (which can add hooks too), here or in a worktree under `.claude/worktrees/`, or refuse the edit where it cannot ask. They cover Claude Code's file tools, not a shell command such as `sed -i`.
- When an explanation does not fit, it belongs in a doc under `docs/`, and the code links to it in one line.
