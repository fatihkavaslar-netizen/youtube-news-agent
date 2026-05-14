# Support

Thank you for using YouTube News Agent. Before opening an issue, please take a minute to read this page - it sets honest expectations and will likely save us both time.

---

## Project Status

This is a **personal hobby project**, maintained on a best-effort basis by **one person** in their spare time.

- It works for the maintainer's daily workflow. That is the bar for "done".
- It is published as open source so that other individuals with similar needs can adapt it - **not** as a commercially supported product.
- There is no SLA, no paid support tier, and no guaranteed response time.

If you need a commercially supported alternative, this project is not the right tool. Fork freely - the [MIT License](LICENSE) allows it.

---

## What You Can Expect

| Question | Realistic answer |
|----------|------------------|
| How often is this maintained? | Sporadically - typically a small batch of changes every few weeks, sometimes longer gaps. |
| How fast will my issue be answered? | Usually 1-4 weeks. Sometimes longer. Sometimes never. |
| Will every bug get fixed? | No. Bugs that block the maintainer's own use are prioritised. Other bugs are addressed when there is time, and may be closed as `wontfix` if they are out of scope. |
| Will every feature request be considered? | Yes, briefly. Most will be politely declined to keep the project narrow. |
| Will silence on my issue mean rejection? | Not necessarily. It usually means "I have not found time yet". Please do not take it personally. |

---

## How To Get Help Faster

The fastest path to a fix is, in order:

1. **Read the existing documentation** - [README.md](README.md), [README.tr.md](README.tr.md), [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md), [CONTRIBUTING.md](CONTRIBUTING.md).
2. **Run `python main.py --check`** - this catches the most common configuration mistakes (missing API key, unwritable database, malformed config).
3. **Search [existing issues](https://github.com/fatihkavaslar-netizen/youtube-news-agent/issues?q=is%3Aissue)** - your problem may already be tracked.
4. **Open a Pull Request with a fix** - this is by far the highest-priority path. A PR with a reproducer test and the fix will almost always be reviewed faster than an issue with the same content.
5. **Use the issue templates** - they ask for the information needed to triage. Issues without minimal reproduction steps may be closed without comment.

---

## What Is Out of Scope

The maintainer will not accept issues or pull requests that:

- Add anti-detection / rate-limit-evading / authentication-bypass features for any third-party service.
- Add multi-account, distributed, or scaled-out deployment patterns intended to circumvent free-tier quotas.
- Bundle proprietary credentials, paid API tiers, or commercial integrations.
- Re-host, redistribute, or proxy YouTube content beyond the personal use described in [NOTICE](NOTICE).

If you are not sure whether your idea fits, open a [GitHub Discussion](https://github.com/fatihkavaslar-netizen/youtube-news-agent/discussions) (if enabled) or an issue with the **question** label before doing the work.

---

## Security Issues

**Do not** open a public issue for security-sensitive reports. See [SECURITY.md](SECURITY.md) for the private disclosure process.

---

## If The Maintainer Stops Maintaining

This project is small enough that, if maintenance stops, the most likely path forward is **forking**:

- The MIT license allows you to do this without permission.
- The repository structure (rules, skills, tests, CI) is documented in [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) so a new maintainer can pick up cleanly.
- Please drop a note on the upstream issue tracker if you publish an actively maintained fork - other users may benefit from finding it.

Thank you for understanding.
