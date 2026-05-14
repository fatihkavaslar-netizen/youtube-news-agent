# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] - 2026-05-14

### Added

- Initial public release with end-to-end runtime validation against the live YouTube + Gemini stack (12 videos discovered, 12 transcripts downloaded, retry/fail-fast paths exercised before publishing).
- YouTube channel monitoring via `yt-dlp` (extract_flat) and `youtube-transcript-api`.
- Per-video AI analysis (summary, importance score, key claims) via Google Gemini (`gemini-2.5-flash`, `gemini-2.5-flash-lite`, `gemini-2.0-flash`) with automatic model fallback when free quota is exhausted.
- Daily digest synthesis from all per-video analyses.
- Turkish/English text-to-speech podcast via Microsoft Edge TTS.
- Telegram delivery (text report + MP3 podcast) via `python-telegram-bot`.
- SQLite-backed processed-video memory for idempotent re-runs (`agent_memory.db`).
- CLI flags: `--check` (environment validation, fully offline), `--version`.
- Cross-platform launcher scripts: `install.bat` / `install.sh`, `run_daily.bat` / `run.sh`. `run_daily.bat` forwards CLI arguments (`%*`) and propagates Python's exit code so smoke tests behave identically on Windows and Unix.
- Windows Task Scheduler integration via `setup_scheduler.bat`.
- Distribution packager: `package.bat`.
- Docker image (`python:3.12-slim`, non-root `appuser` UID 1000, `tini` PID 1, healthcheck via `--check`) and `docker-compose.yml` for containerized deployment with host-side scheduling.
- Comprehensive pytest suite: 56 tests, 81% line coverage on `src/`.
- GitHub Actions CI: matrix (Ubuntu 22.04 + macOS 13 + Windows 2022 x Python 3.11 + 3.12) with linting, pytest (`--cov-fail-under=75`), launcher smoke tests, `package.bat` dependency check, and a dedicated `pip-audit==2.7.3 --strict` CVE-scan job.
- Bilingual documentation (EN + TR): `README.md` + `README.tr.md` with Mermaid `flowchart LR` data-flow diagram in `DEVELOPER_GUIDE.md` and a sample Telegram output snippet.
- Community files: `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1), `NOTICE` (trademark / affiliation disclaimer + dependency license summary), `SUPPORT.md` (best-effort maintenance expectations + out-of-scope categories).
- GitHub repository hygiene: form-based issue templates (`.github/ISSUE_TEMPLATE/bug_report.yml` + `feature_request.yml`) with mandatory reproduction fields; blank issues disabled (`config.yml`) to redirect questions to Discussions / SECURITY; `actions/stale@v9` workflow (`.github/workflows/stale.yml`) auto-marks issues stale after 30 days and closes after 7 more (PRs: 45 + 14 days), keeping the tracker manageable for a one-person maintenance team.
- README banner block (EN + TR) with explicit "personal, educational use only" framing, "not affiliated with YouTube/Google/Telegram/Microsoft" trademark notice, and a "Project Status and Support" table that publishes realistic response-time expectations.
- `CONTRIBUTING.md` "What Is In and Out of Scope" section: explicitly declines anti-detection, authentication-bypass, scaled scraping, multi-account, and commercial-integration contributions before they are written.

### Reliability (runtime-validated)

- `GeminiAgent._classify_error()` now recognises `PERMANENT` errors (`API_KEY_INVALID`, `PERMISSION_DENIED`, `UNAUTHENTICATED`, HTTP 401/403). Previously these were silently treated as `TRANSIENT`, causing every video to burn 3 retries x 4 fallback models (~7 minutes of wasted backoff per run with zero success). PERMANENT now triggers immediate fail-fast (no retry, no fallback, all models exhausted).
- `main()` returns an explicit exit code (0 / 1 / 2) and counts `videos_discovered`, `videos_already_processed`, `videos_no_transcript`, `videos_analysis_failed`. When eligible videos were found but every AI analysis failed, the run now exits **1** with a structured log line instead of a misleading exit 0 - this prevents Windows Task Scheduler / cron from silently masking a production outage.
- Windows console output forced to UTF-8 via `sys.stdout.reconfigure(encoding="utf-8", errors="replace")` so Turkish characters in logs (`Kanal taraniyor`, `Yeni video isleniyor`) render correctly on cp1254/cp437 terminals.
- 8 new pytest cases covering all `_classify_error` states (PERMANENT x 3 markers, TRANSIENT, DAILY_QUOTA, MINUTE_QUOTA, EXHAUSTED) and a fail-fast assertion (single attempt, all FALLBACK_MODELS exhausted).

### Security

- All runtime dependencies pinned to specific versions in `requirements.txt`.
- `pip-audit==2.7.3 --strict` integrated into both the development workflow and CI.
- API keys can be supplied via environment variables (preferred for CI / containers) instead of `config.yaml`.
- `pip-system-certs` automatically installed by `install.bat` / `install.sh` to mitigate corporate-network SSL certificate issues.
- `install.bat` upgrades `pip wheel setuptools` (parity with `install.sh`) so secure packaging defaults are aligned across platforms.

[Unreleased]: https://github.com/fatihkavaslar-netizen/youtube-news-agent/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/fatihkavaslar-netizen/youtube-news-agent/releases/tag/v1.0.0
