# YouTube News Agent

> **Language / Dil:** **English** | [Türkçe](README.tr.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Status: Personal Project](https://img.shields.io/badge/status-personal--project-lightgrey)](SUPPORT.md)
[![Maintenance: Best-effort](https://img.shields.io/badge/maintenance-best--effort-orange)](SUPPORT.md)
[![CI](https://github.com/fatihkavaslar-netizen/youtube-news-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/fatihkavaslar-netizen/youtube-news-agent/actions/workflows/ci.yml)
[![Code of Conduct](https://img.shields.io/badge/Contributor%20Covenant-2.1-blueviolet)](CODE_OF_CONDUCT.md)

> ### Personal, educational use only
>
> This is a **personal hobby project** maintained best-effort by one person. It is **not affiliated with YouTube, Google, Telegram, or Microsoft** (see [NOTICE](NOTICE)). Distributed under the MIT License **without warranty of any kind**. Before opening an issue, please read [SUPPORT.md](SUPPORT.md) - it sets honest expectations about response times and scope.

A Python tool that automatically follows YouTube channels, analyzes new videos with AI, summarizes them into a daily report, converts the report to a podcast, and delivers everything to Telegram.

## What It Does

1. Discovers the latest videos from the YouTube channels you configure
2. Downloads each video's transcript (subtitles or auto-captions)
3. Analyzes every video with **Google Gemini** (summary, importance score, key claims)
4. Synthesizes a single "Daily Digest" report from all analyses
5. Converts the digest into a spoken podcast (any language supported by Microsoft Edge TTS)
6. Sends the report and the podcast to a Telegram chat

Designed for **personal use** — researchers, journalists, analysts, podcast listeners and anyone who wants to keep up with several YouTube channels without watching every video.

---

## Requirements

- **Python 3.10+** — install from [python.org](https://www.python.org/) (check "Add Python to PATH" on Windows)
- **Google Gemini API key** (free tier works — 20 requests/day per model)
- **Telegram bot** (free)
- **Internet connection**
- *(Optional)* **FFmpeg** in `PATH` only if you want audio post-processing; not required for the default flow.

---

## Quick Start

### Windows

1. Copy the project to your machine, e.g. `C:\Projects\youtube-news-agent`.
2. Double-click `install.bat` — it creates a virtual environment, installs dependencies and seeds `config.yaml` from the example.
3. Fill in `config.yaml` with your API keys and channels (see "Configuration" below).
4. Verify the environment: `.\venv\Scripts\python.exe main.py --check`
5. Run manually: double-click `run_daily.bat`.
6. *(Optional)* Schedule daily runs: right-click `setup_scheduler.bat` → "Run as administrator".

### Linux / macOS

```bash
git clone https://github.com/fatihkavaslar-netizen/youtube-news-agent.git
cd youtube-news-agent
chmod +x install.sh run.sh
./install.sh
# Edit config.yaml with your API keys and channels
./run.sh --check     # environment validation
./run.sh             # actual run
```

To schedule a daily run on Linux/macOS, add a cron entry pointing to the project's `run.sh` (see "Scheduling" below).

### Docker

```bash
# Build
docker build -t youtube-news-agent .

# Run (config and output mounted from host)
docker run --rm \
    -v "$PWD/config.yaml:/app/config.yaml:ro" \
    -v "$PWD/data:/app/data" \
    -v "$PWD/output:/app/output" \
    -e GEMINI_API_KEY \
    -e TELEGRAM_BOT_TOKEN \
    -e TELEGRAM_CHAT_ID \
    youtube-news-agent
```

Or with `docker compose`:

```bash
cp config.example.yaml config.yaml   # then edit
docker compose run --rm app
```

The container is **stateless on its own**; the SQLite database, logs and podcast files are kept on the host through volumes. The container does not run a scheduler — invoke it from your host's cron / Task Scheduler / systemd timer.

---

## Configuration

### 1. Get the API keys

#### Google Gemini

1. Go to <https://aistudio.google.com/apikey>
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key (looks like `AIzaSyB...`)

#### Telegram bot

1. Open Telegram and chat with [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts (give it a display name and a username ending in `_bot`)
3. BotFather replies with a **token** (looks like `7956738479:AAEUq...`) — copy it

#### Telegram chat ID

1. Open Telegram and chat with [@userinfobot](https://t.me/userinfobot)
2. Send `/start` — the bot replies with your numeric **Id** — copy it
3. **Important:** open a chat with your own bot (the one you created with BotFather) and send `/start`, otherwise the bot is not allowed to message you.

### 2. Fill `config.yaml`

```yaml
api_keys:
  gemini: "AIzaSyB...your_key_here..."
  telegram_bot_token: "7956738479:AAEUq...your_token_here..."
  telegram_chat_id: "2025634812"
```

#### Alternative: environment variables (CI / server use)

If set, environment variables **override** values from `config.yaml`:

| Environment variable | Replaces config field |
|---|---|
| `GEMINI_API_KEY` | `api_keys.gemini` |
| `TELEGRAM_BOT_TOKEN` | `api_keys.telegram_bot_token` |
| `TELEGRAM_CHAT_ID` | `api_keys.telegram_chat_id` |

PowerShell example:

```powershell
$env:GEMINI_API_KEY     = "AIzaSy..."
$env:TELEGRAM_BOT_TOKEN = "1234:ABC..."
$env:TELEGRAM_CHAT_ID   = "123456789"
.\run_daily.bat
```

Bash example:

```bash
export GEMINI_API_KEY=AIzaSy...
export TELEGRAM_BOT_TOKEN=1234:ABC...
export TELEGRAM_CHAT_ID=123456789
./run.sh
```

### 3. Add channels to follow

In the same `config.yaml`:

```yaml
channels:
  - name: "BBC News"
    url: "https://www.youtube.com/@BBCNews/videos"
  - name: "TED"
    url: "https://www.youtube.com/@TED/videos"
```

> **How to find a channel URL:** open the channel on YouTube, click the "Videos" tab, and copy the URL from your browser.

---

## Customizing the Output Language

The default configuration is tuned for **Turkish** (analysis prompts and TTS voice). To produce English output:

```yaml
settings:
  language: en
  tts_voice: en-US-GuyNeural   # or en-US-JennyNeural for female voice
```

Other supported languages follow the same `<lang>` / `<voice>` pattern (e.g. `de`, `fr`, `es`, `ar`). Microsoft Edge TTS provides voices for 70+ locales — see [the full list](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support#prebuilt-neural-voices).

| Voice | Language | Gender |
|---|---|---|
| `en-US-GuyNeural` | English (US) | Male |
| `en-US-JennyNeural` | English (US) | Female |
| `en-GB-RyanNeural` | English (UK) | Male |
| `en-GB-SoniaNeural` | English (UK) | Female |
| `de-DE-ConradNeural` | German | Male |
| `fr-FR-HenriNeural` | French | Male |
| `tr-TR-AhmetNeural` | Turkish | Male |
| `tr-TR-EmelNeural` | Turkish | Female |

---

## Usage

### Environment validation (no real work)

Verify config + dependencies + DB writability before any actual run:

```bash
# Linux / macOS
./run.sh --check

# Windows
.\venv\Scripts\python.exe main.py --check
```

Print the version:

```bash
./run.sh --version
```

### Manual run

A typical run does the following in sequence:

1. Scans channels (~10 s per channel)
2. Downloads transcripts (~3 s per video)
3. AI analysis (~10 s per video)
4. Builds the daily report
5. Generates the podcast (~15 s)
6. Sends everything to Telegram

**Total time:** ~3–5 minutes for 9 videos.

#### Sample Telegram output

The Telegram message looks like a Markdown bulletin: a one-line "Daily Digest" headline, a synthesised paragraph that ties the day's videos together, and per-video sections with importance scores and key claims.

```markdown
# Daily Digest - 2026-05-14

Today's nine videos cluster around three themes: macroeconomic outlook
(Fed minutes, EUR/USD), AI policy (EU AI Act enforcement timelines), and
a long-form interview on circular economy.

---

## BBC News - "Inside the Fed minutes" (importance: 8/10)

Key claims:
- Two governors hinted at a 25 bp cut by Q3.
- Wage growth projections revised down to 3.4%.
- ...
```

The accompanying MP3 podcast is generated by Edge TTS in the language configured by `tts_voice` and arrives as a separate Telegram audio attachment.

### Scheduling

| OS | Recommended scheduler |
|---|---|
| Windows | Run `setup_scheduler.bat` as admin — registers a Windows Task Scheduler job |
| Linux | `crontab -e` → e.g. `0 7 * * * cd /opt/youtube-news-agent && ./run.sh >> logs/cron.log 2>&1` |
| macOS | `crontab -e` (same as Linux), or a `launchd` plist |
| Docker host | Same idea — invoke `docker compose run --rm app` from your host scheduler |

To remove the Windows task: `schtasks /delete /tn "YouTubeHaberAjani" /f`

---

## Settings Reference

All keys in `config.yaml`:

| Setting | Default | Description |
|---|---|---|
| `model_name` | `gemini-2.5-flash` | AI model to use |
| `language` | `tr` | Analysis language |
| `tts_voice` | `tr-TR-AhmetNeural` | Podcast voice |
| `lookback_hours` | `168` | How far back to look for videos (168 = 1 week) |
| `max_videos_per_channel` | `3` | Max videos processed per channel per run |
| `log_level` | `INFO` | Log verbosity |
| `db_path` | `agent_memory.db` | SQLite database path |
| `podcast_path` | `output/daily_podcast.mp3` | Generated MP3 output path |

### AI model options

| Model | Speed | Free quota |
|---|---|---|
| `gemini-2.5-flash` | Fast | 20 requests/day |
| `gemini-2.5-flash-lite` | Very fast | 20 requests/day |
| `gemini-2.0-flash` | Fast | 20 requests/day |

> When one model's free quota is exhausted, the agent automatically falls back to the next configured model.

---

## FAQ

### "No transcript, skipping" warnings

Some videos do not have subtitles (live streams, very short clips). The agent skips them and continues — this is normal.

### "RESOURCE_EXHAUSTED" error

Your daily Gemini free quota is exhausted. Either wait until tomorrow (quota resets daily) or reduce `max_videos_per_channel`.

### "Video already processed" on the second run

By design — the agent records processed video IDs in `agent_memory.db`. Delete that file to start fresh (older videos will then be re-processed and re-sent to Telegram).

### Telegram does not receive messages

1. Make sure you have sent `/start` to **your bot** (not just to BotFather) at least once.
2. Double-check `telegram_chat_id` and `telegram_bot_token` in `config.yaml`.

### `[SSL: CERTIFICATE_VERIFY_FAILED]` error

Common in corporate networks where Python's default certificate bundle does not see the Windows certificate store. `install.bat` already installs `pip-system-certs` to mitigate this. Manual fix:

```powershell
.\venv\Scripts\python.exe -m pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org pip-system-certs
```

### Backup / reset `agent_memory.db`

| Action | Command |
|---|---|
| Backup | `cp agent_memory.db agent_memory_backup.db` |
| Restore | `cp agent_memory_backup.db agent_memory.db` |
| Reset (re-process everything) | `rm agent_memory.db` |

---

## File Structure

```
youtube-news-agent/
|-- main.py                    Entry point + orchestration
|-- config.yaml                Your settings (API keys, channels) — git-ignored
|-- config.example.yaml        Example settings
|-- requirements.txt           Runtime dependencies (pinned)
|-- dev-requirements.txt       Development dependencies (pytest, pip-audit)
|-- install.bat / install.sh   First-time setup
|-- run_daily.bat / run.sh     Manual / scheduled run
|-- setup_scheduler.bat        Windows Task Scheduler installer
|-- package.bat                Distribution packager
|-- Dockerfile                 Container image
|-- docker-compose.yml         Compose stack (config/data volumes)
|-- README.md / README.tr.md   This file (EN / TR)
|-- DEVELOPER_GUIDE.md         Architecture, internals, tests
|-- CHANGELOG.md               Release history
|-- CONTRIBUTING.md            Contribution guide
|-- SECURITY.md                Security policy
|-- CODE_OF_CONDUCT.md         Community guidelines
|-- LICENSE                    MIT
|-- .github/workflows/         GitHub Actions CI
+-- src/                       Source modules
    |-- __init__.py
    |-- ai_agent.py            Google Gemini integration
    |-- youtube_client.py      Video & transcript fetcher
    |-- notifier.py            Telegram notifier
    |-- reporter.py            Report formatter
    |-- audio_service.py       TTS (Edge) wrapper
    +-- database.py            Processed-videos memory (SQLite)
```

### Runtime-generated files

| File | Description | Safe to delete? |
|---|---|---|
| `agent_memory.db` | Processed-videos DB | Yes (will re-process older videos) |
| `agent.log` | Run logs | Yes |
| `output/daily_podcast.mp3` | Latest podcast | Yes |

---

## Developer Notes

### Run the test suite

```bash
# Windows
.\venv\Scripts\activate
pip install -r dev-requirements.txt
pytest tests/ -v
pytest tests/ --cov=src --cov-report=term-missing

# Linux / macOS
source venv/bin/activate
pip install -r dev-requirements.txt
pytest tests/ -v
```

### Security (CVE) scan

Before any release, scan the dependency graph for known vulnerabilities:

```bash
pip-audit -r requirements.txt
```

Critical / high findings: either upgrade the package or document a justified pin override.

### Architecture

See [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) for module breakdown, data flow, the 3-stage transcript fallback strategy, and the AI retry/backoff pattern.

---

## Distributing to Another Machine

Run `package.bat` (Windows). It creates a clean `youtube-news-agent_DIST/` folder without `venv`, logs, DB or MP3 files — ready to copy via USB to a target machine.

On the target machine:

1. Run `install.bat` (Windows) or `install.sh` (Linux/macOS)
2. Fill in `config.yaml`
3. Test with `run_daily.bat` / `./run.sh`
4. Optionally schedule with `setup_scheduler.bat` (Windows) or cron (Linux/macOS)

---

## Project Status and Support

This is a **personal hobby project** maintained best-effort by one person. Read [SUPPORT.md](SUPPORT.md) before opening an issue - it explains what to expect.

| | |
|---|---|
| **Maintenance level** | Best-effort, sporadic. Sometimes weeks of activity, sometimes months of silence. |
| **Issue response time** | Usually 1-4 weeks. Sometimes longer. Sometimes never - this is not personal. |
| **Fastest path to a fix** | Open a Pull Request with a reproducer test and the fix. PRs are always prioritised over issues. |
| **What is out of scope** | Anti-detection / rate-limit-evading features, scaled scraping, multi-account flows, commercial integrations. See [SUPPORT.md](SUPPORT.md). |
| **Forking** | Encouraged. The MIT license allows it without permission. If maintenance ever stops, fork freely. |

---

## Contributing

Contributions, bug reports and feature requests are welcome but **scope is intentionally narrow**. Please:

1. Read [SUPPORT.md](SUPPORT.md) first - it lists what is out of scope.
2. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow.
3. Read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — we follow Contributor Covenant 2.1.
4. Use the [issue templates](.github/ISSUE_TEMPLATE) - issues without minimal reproduction steps may be closed without comment.
5. Open a Pull Request rather than an issue when possible - PRs are reviewed faster than issue requests.
6. For security-related issues, see [SECURITY.md](SECURITY.md) — please do **not** open a public issue.

---

## Disclaimer

This software is provided **"AS IS"** under the [MIT License](LICENSE), without any warranty of any kind. See [NOTICE](NOTICE) for the full statement on affiliation, trademarks, and intended use.

- **Personal, educational use only**: This tool is intended for personal, non-commercial, educational and research use. It is **not** designed for commercial deployment, mass scraping, content redistribution, or operating at a scale that materially impacts any third-party service. By using this software you accept that compliance with each third-party platform's Terms of Service is **your responsibility**.
- **YouTube content**: This tool uses [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) and [`youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) - independent open-source projects - to fetch publicly available video metadata and subtitles. This project is **not affiliated with, endorsed by, or sponsored by YouTube or Google LLC**. "YouTube" is a trademark of Google LLC.
- **AI-generated summaries**: Summaries and reports are produced by a Large Language Model and may contain inaccuracies, hallucinations, or biases. **Always verify with the original source before relying on the output for important decisions.**
- **Third-party services**: This project depends on Google Gemini, Telegram, and Microsoft Edge TTS. Service availability, quotas, and terms are governed by those providers. The author is **not affiliated** with any of them.
- **No liability**: The author and contributors are not liable for any direct or indirect damages arising from the use of this software, including but not limited to data loss, service suspension, account termination, or contractual disputes with third-party providers.
- **No warranty**: There is no SLA and no support obligation. See [SUPPORT.md](SUPPORT.md) for what to realistically expect.

---

## A Note from the Maintainer

I started coding back in the 1990s as an Electronics Engineering student at ITU, when floppy disks of my C simulation assignments would pass from hand to hand and I had practically memorized "Numerical Recipes in C." In 1995, I wrote a C++ simulator for an [IEEE paper on the numerical analysis of a 2D array of Chua circuits as a neural network][chua-1995]. Unfortunately, GitHub didn't exist back then, so none of my student projects ever made it out as open source.

Later in my professional career at companies like Siemens, Inform, Mavisis, and Storemate, I wrote real-time MCU code in C and assembler — mostly bare-metal — for power electronics products such as UPS systems, solar inverters, PCS, and BMS. All of these were under strict NDAs, so again, nothing could be open-sourced.

In the last few years, alongside MCU work, I've started building small in-house agents through vibe coding. These too remained private — both for confidentiality reasons and because they wouldn't really be useful to anyone outside the company.

Because my busy schedule rarely lets me sit and watch news videos on YouTube for hours, I vibe-coded an agent that summarizes videos from my favorite news channels and sends them to my phone via Telegram. I named it "youtube-news-agent." I've been using it for a couple of years now — I catch up on selected news in about fifteen minutes while driving. It's the first project I've had the chance to share openly on GitHub. No big claims here; I just wanted to build something personally useful through vibe coding, and this is what came out. It also became the reason I finally published my first open-source code on GitHub at the age of 58. I hope you find it useful too.

[chua-1995]: https://people.eecs.berkeley.edu/~chua/papers/Kavaslar95.pdf

---

## License

[MIT](LICENSE) © 2026 Fatih KAVASLAR
