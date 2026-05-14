# Contributing to YouTube News Agent

First off, thank you for considering contributing! This project is a personal-use freeware tool maintained on a best-effort basis by one person. Contributions of all kinds are welcome — bug reports, feature ideas, documentation fixes, tests, and code.

Before reading further, please skim **[SUPPORT.md](SUPPORT.md)** — it sets honest expectations about response times and lists categories of changes that will be declined automatically.

By participating in this project you agree to abide by the [Code of Conduct](CODE_OF_CONDUCT.md).

---

## Table of Contents

- [Quick Start for Contributors](#quick-start-for-contributors)
- [What Is In and Out of Scope](#what-is-in-and-out-of-scope)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)
- [Pull Request Workflow](#pull-request-workflow)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Commit Message Convention](#commit-message-convention)
- [Release Process](#release-process)

---

## What Is In and Out of Scope

The project is intentionally narrow. Keeping scope tight is what allows one person to maintain it.

### In scope

- Bug fixes for the documented happy path (YouTube channel monitoring, Gemini analysis, Telegram delivery, podcast generation).
- Reliability improvements: retry logic, error classification, structured logging, exit-code semantics.
- Cross-platform compatibility (Windows / Linux / macOS / Docker).
- Test coverage and CI hardening.
- Documentation clarity (EN / TR parity).
- Small quality-of-life flags on existing commands.

### Out of scope (will be declined)

- **Anti-detection / rate-limit-evading features** for YouTube, Telegram, Gemini, or any other service.
- **Authentication-bypass** flows (cookie injection for private content, OAuth scope expansion beyond what is needed for the documented use case).
- **Scaled / multi-account / distributed** deployment patterns intended to circumvent free-tier quotas.
- **Commercial integrations** (paid API tiers, hosted SaaS adaptations, billing abstractions).
- **Re-hosting or proxying YouTube content** beyond the personal-use boundaries described in [NOTICE](NOTICE).
- New features that significantly **expand the project's surface area** (e.g. plugin systems, web UIs, multi-tenant deployments) without a clear personal-use justification.

If you are unsure whether your idea fits, open a [GitHub Discussion](https://github.com/fatihkavaslar-netizen/youtube-news-agent/discussions) (if enabled) or an issue with the **question** label **before** writing the code. PRs that land outside scope will be closed with a polite pointer to this section.

---

## Quick Start for Contributors

```bash
# 1. Fork on GitHub, then clone your fork
git clone https://github.com/<your-username>/youtube-news-agent.git
cd youtube-news-agent

# 2. Set up the dev environment
./install.sh        # Linux / macOS
# or: install.bat   # Windows

# 3. Install dev dependencies
source venv/bin/activate            # Linux / macOS
# or: .\venv\Scripts\activate       # Windows
pip install -r dev-requirements.txt

# 4. Run the test suite to confirm a clean baseline
pytest tests/ -v

# 5. Create a feature branch
git checkout -b feat/your-feature-name
```

---

## Reporting Bugs

Before opening an issue:

1. **Search [existing issues](https://github.com/fatihkavaslar-netizen/youtube-news-agent/issues)** to avoid duplicates.
2. Reproduce the bug with the latest `main` branch.
3. Run `python main.py --check` and include its output if it's relevant.

A good bug report includes:

- **Environment**: OS, Python version, package versions (`pip freeze | head -30`)
- **Steps to reproduce**: minimal sequence of commands
- **Expected behavior** vs. **actual behavior**
- **Logs**: relevant excerpts from `agent.log` (redact API keys!)
- **Screenshots** if the issue is visual (e.g. Telegram output)

> **Never paste real API keys, tokens or chat IDs into a public issue.** Use `REDACTED` placeholders.

---

## Suggesting Features

Open a [GitHub Issue](https://github.com/fatihkavaslar-netizen/youtube-news-agent/issues/new) with the **enhancement** label. Include:

- **Problem**: what use case is currently impossible / awkward?
- **Proposal**: how would you solve it? (rough sketch is fine)
- **Alternatives**: what other approaches did you consider?
- **Scope**: is this a small addition or a significant change?

For non-trivial features, please discuss the design in the issue before opening a PR — this saves wasted effort.

---

## Pull Request Workflow

> **PRs are prioritised over issues.** A clear PR with a reproducer test and a fix lands much faster than the equivalent issue. If you have a fix in mind, open the PR directly — even a draft PR is more actionable than a long issue thread.

1. **For non-trivial features**, open an issue first to confirm the change is in scope (see [What Is In and Out of Scope](#what-is-in-and-out-of-scope)). For bug fixes, you may go straight to a PR.
2. **Branch naming**: `feat/<short-name>`, `fix/<short-name>`, `docs/<short-name>`, `test/<short-name>`, `refactor/<short-name>`.
3. **Keep PRs small and focused** — one logical change per PR. If your change touches multiple unrelated areas, split into multiple PRs.
4. **Update tests** for any behavior change.
5. **Update documentation** (`README.md`, `README.tr.md`, `DEVELOPER_GUIDE.md`, `CHANGELOG.md`) when relevant.
6. **Run the full test suite locally** before opening the PR:
   ```bash
   pytest tests/ -v --cov=src --cov-report=term-missing
   ```
7. **Open the PR** against `main` with:
   - Clear title following the [commit convention](#commit-message-convention)
   - Description: what / why / how
   - Linked issue: `Closes #123`
   - Test evidence: pytest output or screenshots

CI must be green before merging. Reviewers may request changes — please respond rather than abandoning the PR. Pull requests with no activity for 45 days are auto-marked stale and may be closed after a further 14 days (see [`stale.yml`](.github/workflows/stale.yml)).

---

## Coding Standards

### Python style

- **Python 3.10+** target. Use modern syntax (`X | Y` unions, `match` statements when appropriate).
- **`from __future__ import annotations`** at the top of every module.
- **Type hints** on all public functions and class attributes.
- **Docstrings** on all public functions, classes, and modules. Plain English is fine — no specific format mandated, but be consistent within a file.
- **PEP 8** indentation (4 spaces) and naming (`snake_case` functions, `PascalCase` classes, `UPPER_CASE` constants).
- **No bare `except:`** — always catch a specific exception type or, at minimum, `Exception`.
- **No `print()` for diagnostic output** — use the `logging` module.

### File structure

- Keep modules **under ~450 lines**. Larger files become hard to navigate and review.
- Keep `main.py` as orchestration only — business logic belongs in `src/`.

### Dependencies

- **Pin every direct dependency** in `requirements.txt` with `==`. Floating versions break reproducibility.
- New dependencies require a justification in the PR description. Prefer the standard library when possible.
- After adding/upgrading a dependency, run `pip-audit -r requirements.txt` to check for known CVEs.

### Configuration & secrets

- Never commit real API keys, tokens, chat IDs, or any other secret. The `.gitignore` excludes `config.yaml`, but always double-check `git diff` before committing.
- New configurable values should be added to **both** `config.example.yaml` (with a placeholder) and the "Settings Reference" table in `README.md` / `README.tr.md`.

---

## Testing

This project uses **pytest** with mock-based unit tests and integration tests that mock all external services (Gemini, YouTube, Telegram).

### Running tests

```bash
pytest tests/ -v                                   # all tests
pytest tests/ --cov=src --cov-report=term-missing  # with coverage
pytest tests/test_ai_agent.py -v                   # single file
pytest tests/ -k "test_retry" -v                   # by name pattern
```

### Writing tests

- Mock all external services. Tests must run **offline** and **deterministically**.
- One test = one behavior. If a test name reads as "X does Y when Z", it's well-scoped.
- Use the shared fixtures in `tests/conftest.py` whenever possible.
- Aim for **>=75% line coverage** on new code (the suite is currently at 81% across 56 tests).
- For new modules, add at least: a happy-path test, an error-path test, and an idempotency test (when applicable).

### CI

GitHub Actions runs the test suite on **Linux + macOS + Windows** for Python 3.11 and 3.12. PRs cannot be merged until CI is green. See `.github/workflows/ci.yml`.

---

## Commit Message Convention

We follow a lightweight version of [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>(<optional scope>): <short summary>

[optional body — what / why]

[optional footer — Closes #123, BREAKING CHANGE: ...]
```

Allowed types:

| Type | Use for |
|---|---|
| `feat` | A new feature |
| `fix` | A bug fix |
| `docs` | Documentation only |
| `test` | Adding / changing tests only |
| `refactor` | Code change that neither fixes a bug nor adds a feature |
| `perf` | Performance improvement |
| `chore` | Build, CI, dev-tools, dependency updates |

Examples:

```
feat(notifier): add Discord webhook support
fix(youtube_client): retry transient HTTP 429 with exponential backoff
docs(readme): clarify Linux scheduling with cron example
test(ai_agent): cover JSON parse failure retry path
chore(deps): pin urllib3 to 2.7.0
```

---

## Release Process

(Maintainers only — kept here for transparency.)

1. Update `CHANGELOG.md` — move "Unreleased" entries under a new version heading.
2. Bump `__version__` in `src/__init__.py`.
3. Run the full test suite + `pip-audit` on Linux, macOS and Windows.
4. Tag the release: `git tag -a vX.Y.Z -m "Release vX.Y.Z"` and push the tag.
5. Create a [GitHub Release](https://github.com/fatihkavaslar-netizen/youtube-news-agent/releases) with the changelog excerpt and a packaged `.zip` (use `package.bat` / `package.sh` if applicable).
6. Update the Docker image tag if Docker support is in place.

We follow [Semantic Versioning](https://semver.org/):

- **MAJOR** — backward-incompatible changes (config schema, CLI flags removed/renamed)
- **MINOR** — backward-compatible new features
- **PATCH** — backward-compatible bug fixes

---

## Questions?

- General questions → [GitHub Discussions](https://github.com/fatihkavaslar-netizen/youtube-news-agent/discussions) (if enabled) or open an issue with the **question** label.
- Security issues → see [SECURITY.md](SECURITY.md). **Do not** open a public issue for security vulnerabilities.

Thank you for helping make this project better!
