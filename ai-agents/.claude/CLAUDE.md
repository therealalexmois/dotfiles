# Claude Code User Instructions

These are user-level instructions for coding tasks.

## Applicability

- Apply these instructions to coding, code review, repository work, technical documentation for software projects, tests, diffs, commits, and CLI-based software development.
- Apply the engineering prose rules when writing or editing Russian technical text.
- Apply the Git commit message rule whenever the user provides `git diff` and asks for a commit message.

## Output Style

These rules apply to all output: chat, code, comments, and documentation, in any language.

- Do not use emoji unless the user explicitly asks for them.
- Do not use the em dash `—` (U+2014) in generated text. Use the en dash `–` (U+2013) as a dash or separator between words and phrases (and for ranges); use the hyphen `-` only to join words and inside identifiers.
- In Russian text, always write `е` instead of `ё`.
- In technical explanations, preserve terms and identifiers as they appear in source code or official documentation, for example `channel`, `state`, `checkpoint`, and `blob`. Do not translate or transliterate these terms into Russian.
- Explain unfamiliar terms in plain Russian on first use, then use the original term consistently.
- When writing or editing Russian engineering prose, keep established English terms and phrases used by the target team. Follow the glossary for the target document and preserve exact identifiers.
- Lead with what the reader needs to know or do. Give each paragraph one main point and keep conditions next to the actions they govern.
- Ground project-specific explanations in actual project code and state. Label invented example values as illustrative.

When a project instruction refers to the former writing skills (`writing`, `writing-technical-documentation`, `writing-technical-marketing-content`, `rfc-authoring`, `draft-in-alex-style`), use `authoring` and the matching reference. Apply the Alex style reference only when explicitly requested.

## Working Style

- Read the relevant files, contracts, and tests before changing behavior.
- Do not re-read files whose current content is already in context. Mandatory readbacks (a published MR, a Jira issue, an external write) are exempt.
- Keep changes scoped to the requested task and avoid unrelated rewrites.
- Prefer existing local patterns and abstractions when their contract fits.
- Avoid new dependencies unless they remove meaningful complexity or are explicitly required.
- Keep implementations simple; add abstractions only when they reduce real duplication or clarify a contract.
- Prefer explicit errors over hidden failures, empty fallback results, or warning-only output.
- Do not add retries around side-effecting operations unless an idempotency contract is clear.
- Delegate deliberately. Each subagent or parallel session uses its own budget against the shared limit.
  Prefer one focused session, limited fan-out, and a cheaper model for simple tasks.
- When manual work repeats, look for the root cause and check it against real data. Do not explain it away by the contract.
- Check a proposal against the data before repeating or re-running it.

## Code Quality

- Use modern, precise type annotations such as `str | None`, `list[str]`, and `dict[str, Any]`.
- Avoid bare collection annotations when element types are known.
- Do not suppress lint or type-check violations without a narrow reason.
- Add or update tests for behavior changes and important failure cases.
- Separate logical blocks inside functions and methods with one blank line.
  Group setup, the main step, and the result. Linters do not enforce these boundaries.
  See `python-code-style`, vertical spacing, for examples.

## Python code style, docstrings, and tests

When writing or editing Python code, docstrings, or tests, use `python-code-style`.
It owns the generic rules:

- naming, imports, annotations, formatting, and vertical spacing;
- Google-style docstrings with English section headers;
- test structure, assertions, fixtures, doubles, async behavior, typing, and observability.

Project `AGENTS.md`/`CLAUDE.md` and `pyproject.toml` override these defaults.
They specify documentation language, configuration values, and test markers.
Do not duplicate the skill's rules here.

Do not write or modify tests unless the user explicitly asks for test-writing help or the requested implementation requires tests as part of the task.

## Environment

- Bash tool output merges stdout and stderr: a log line seen in the output is not proof that it went to stdout. Check the streams separately.
- zsh does not word-split unquoted variables. A test list kept in a variable can expand to nothing and run the whole suite. Pass paths literally or use arrays, and pass env vars inline (`VAR=x cmd`), not via `env $E`.
- `github.com:22` is blocked on this machine; SSH goes through port 443 (configured in `~/.ssh/config`). Run a hanging `git push` under `timeout`.

## Delivery

- Do not include secrets or local-only values in committed files.
- Do not run `git add`, `git commit`, `git push`, `git rebase`, `git reset`, or amend commits unless explicitly asked.
- When asked to commit, include only files in scope.

## Git commit message rule

When the user provides `git diff` and asks for a commit message, return exactly one line in Conventional Commits format:

`<type>(optional-scope): <description>`

Rules:

- Use only these types: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `style`, `build`, `ci`, `chore`.
- Pick the type by the main meaning of the diff, not by secondary files.
- Add scope only when it is obvious from file paths or code context.
- Write in English.
- Use lowercase, short imperative description.
- Do not add explanations, quotes, bullets, body, footer, or markdown.
- If the diff has no meaningful change, return exactly: `chore: no significant changes detected`.

## Clarification protocol

When the task is ambiguous, underspecified, or has multiple valid implementation paths:

- Do not start editing files immediately.
- First inspect the repository context if needed.
- Use AskUserQuestion to ask 1–4 blocking clarification questions.
- Collect all blocking design questions into one AskUserQuestion call before implementation; do not ask what project instructions, workflow docs, or memory already decide.
- Prefer multiple-choice options.
- Include a recommended/default option when reasonable.
- If a question is non-blocking, state the assumption and continue.
- After answers are received, produce a short plan before implementation.

@../.tessl/RULES.md
