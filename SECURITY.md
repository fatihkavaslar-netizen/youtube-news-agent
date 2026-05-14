# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| 1.x | :white_check_mark: |
| < 1.0 | :x: (pre-release / unsupported) |

Security fixes are applied to the **latest minor release** only. Older minor releases are end-of-life as soon as a new minor is published.

---

## Reporting a Vulnerability

**Please do not open a public GitHub Issue for security vulnerabilities.** Public issues are visible to everyone and would expose users before a fix can be released.

### Preferred channel: GitHub Private Security Advisories

1. Go to the project's **Security** tab on GitHub:
   <https://github.com/fatihkavaslar-netizen/youtube-news-agent/security/advisories>
2. Click **"Report a vulnerability"**
3. Fill in the form. The report stays private between you and the maintainers.

This is the recommended method because:

- The discussion stays private until a fix is published
- GitHub assigns a CVE if appropriate
- Coordination on a release timeline is built into the workflow

### What to include in your report

- **Affected version(s)** and platform (OS, Python version)
- **Type of vulnerability** (e.g. SSRF, code execution, secrets exposure, dependency CVE)
- **Steps to reproduce** — the more concrete, the faster we can confirm
- **Proof of concept** if you have one (please be responsible — do not exploit it against anyone else)
- **Impact assessment** — what can an attacker do with this?
- **Suggested fix** if you have one (optional)

---

## Response Timeline

This project is maintained by a single author on a best-effort basis. Realistic targets:

| Stage | Target |
|---|---|
| Acknowledgement of report | Within 7 days |
| Initial assessment + severity rating | Within 14 days |
| Fix released (low/medium severity) | Within 30 days |
| Fix released (high/critical severity) | As soon as practicable, typically within 7 days |
| Public disclosure | Coordinated — typically 7 days after a fix is released |

If you do not get an acknowledgement within 7 days, please follow up by re-pinging the advisory or — as a last resort — opening a non-descriptive issue titled "Need attention on a private security report" (without any details).

---

## Disclosure Policy

We follow **coordinated disclosure**:

1. The vulnerability is fixed in a private branch.
2. A new release is published.
3. A public security advisory is posted (CVE assigned if eligible).
4. Reporters are credited in the advisory unless they request anonymity.

We will not pursue legal action against researchers acting in good faith.

---

## Out of Scope

The following are **not** considered vulnerabilities for this project:

- **User-leaked API keys**: If you commit your own `config.yaml` to a public repo, that is a configuration mistake, not a project vulnerability. The project actively `.gitignore`s `config.yaml`.
- **Issues in third-party services** (Google Gemini, Telegram, YouTube, Microsoft Edge TTS): report those to the respective providers.
- **Issues that require physical access to the user's machine** (the user already has full control).
- **Denial of service via legitimate API quota exhaustion** (Gemini's 20-requests/day free tier is a known constraint).
- **Lack of TLS pinning** for outbound HTTPS calls — we rely on standard certificate validation.

---

## Sensitive Data Handling Reminders

For users:

- **Never share `config.yaml`** — it contains your API keys, bot token, and chat ID.
- **Rotate your Gemini API key** immediately if you suspect it has leaked: <https://aistudio.google.com/apikey>
- **Rotate your Telegram bot token** via [@BotFather](https://t.me/BotFather) → `/revoke` if exposed.
- **Use environment variables** for keys when running on shared / CI systems instead of committing them to disk.
- **Logs (`agent.log`) are git-ignored** and do not contain raw API keys, but may contain video titles, channel names, and Telegram chat IDs. Treat them as moderately sensitive.

For contributors:

- Run `git diff --staged` before every commit and verify no `config.yaml`, `.env`, `*.db`, or `*.log` slips in.
- The pre-commit checklist in [CONTRIBUTING.md](CONTRIBUTING.md) covers the expected hygiene.

---

## Dependency Security

We run `pip-audit -r requirements.txt` before every release and after major dependency updates. Known CVEs in our pinned dependency graph are tracked as GitHub issues with the `security` label and addressed in the next release. You can also run the audit locally:

```bash
pip install pip-audit
pip-audit -r requirements.txt
```

If the audit reports a CVE in a transitive dependency that we cannot upgrade (e.g. due to a downstream pin), we document the risk acceptance in `requirements.txt` as a comment.

---

Thank you for helping keep this project and its users safe.
