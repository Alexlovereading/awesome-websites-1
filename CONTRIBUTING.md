# Contributing to Awesome Websites

Thanks for helping keep **Awesome Websites** useful, trustworthy, and up to date!
This guide explains what belongs on the list, how to format an entry, and how to
check your changes locally.

By participating, you agree to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
For security issues, please read [SECURITY.md](SECURITY.md) instead of opening a
public issue.

## Ways to contribute

- **Suggest a website** — open an issue with the "Suggest a website" form, or
  send a pull request.
- **Report a dead link or site problem** — use the "Report a dead link or site
  problem" issue form.
- **Report an accessibility barrier** — see [ACCESSIBILITY.md](ACCESSIBILITY.md)
  or use the accessibility issue form.
- **Improve the descriptions or fix typos** — small, focused pull requests are
  welcome.
- **Improve the site or tooling** — `scripts/build_site.py`,
  `scripts/check_links.py`, `scripts/site_template.html`, `assets/hero.svg`,
  and the workflows in `.github/workflows/`.

## What makes a good addition

Every site on the list should be:

- **Useful** — it helps people learn, build, create, or explore. No filler, SEO
  farms, or duplicate entries.
- **Free to start** — free to use, or with a genuinely useful free tier.
  Optional paid plans or limits are fine when noted in the description.
- **Trustworthy** — the link goes directly to the official site, with no
  affiliate, referral, or tracking parameters.
- **Relevant** — it fits one of the ten existing categories below.
- **Working** — it loads reliably and is not a placeholder, parked domain, or
  link shortener.
- **Appropriate** — safe for work, with no scams, malware, or misleading
  downloads.

Maintainers may decline a suggestion that does not fit the list's scope, even
if the site itself is good. Quality over quantity.

## Categories

| Category | What belongs there |
| :--- | :--- |
| Learning & Research | Free courses, reference works, and primary sources. |
| Developer Tools & Practice | Documentation, playgrounds, and communities for people who build software. |
| Design, Typography & Visual Assets | Inspiration, colors, type, icons, and free media. |
| AI & Data | Assistants, learning resources, datasets, and tools for models and data. |
| Productivity & Collaboration | Note-taking, planning, whiteboards, and research organizers. |
| Privacy & Security | Practical tools and trusted guidance for staying safer online. |
| News, Ideas & Long Reads | Reporting, analysis, and essays worth making time for. |
| Utilities & Everyday Tools | Small browser tools that solve common problems quickly. |
| Open Source & Communities | Places to host code, discover projects, and learn from other builders. |
| Maps, Travel & Exploration | Maps, routes, weather, and guides for navigating the world. |

## Adding a website

You can suggest a site [by opening an issue][new-issue] — no Git knowledge
needed — or send a pull request if you prefer.

### Formatting an entry

Entries live in `README.md` inside their category and follow this exact format:

```markdown
- **[Site Name](https://example.com/)** — One neutral sentence explaining what the site is and why it is useful.
```

- Use the site's real name and link directly to the official site (the root URL
  when possible).
- Put an em dash (`—`) with spaces on both sides between the bold link and the
  description.
- Keep the description to one concise sentence in your own words — no marketing
  copy, hype, or emojis.
- Sort entries **alphabetically** by name (A–Z, case-insensitive, using the name
  as written, including a leading "The").
- Add **one website per pull request**.

### Pull request steps

1. Edit `README.md` only: add your entry to the right category in alphabetical
   order. A maintainer updates the counts, hero graphic, and generated site
   before merging.
2. Do not edit `docs/index.html` or `assets/hero.svg` by hand. The site is
   generated from `README.md` with `python scripts/build_site.py`.
3. Fill out the pull request template checklist.

## Running checks locally

The scripts use only the Python standard library (Python 3.10+ recommended).
Run them from the repository root:

```bash
# Rebuild docs/index.html from README.md.
# Also catches malformed entries and duplicate names or URLs.
python scripts/build_site.py

# Check every external link in README.md and write link-report.md.
# Bot-protected responses (401/403/429/...), server errors, and timeouts are
# reported as warnings; DNS failures and other 4xx responses fail the check.
python scripts/check_links.py
```

The [Link check](.github/workflows/link-check.yml) workflow runs the same link
checker weekly and whenever `README.md` changes.

## Maintainer notes

After adding or removing entries:

1. Update the category count, the **Total** row, and the totals in the intro
   text of `README.md`, plus the count in `assets/hero.svg`.
2. Run `python scripts/build_site.py` and commit the rebuilt `docs/index.html`.
3. Run `python scripts/check_links.py` (or trigger the Link check workflow) and
   confirm there are no dead links.

## Pull requests

- Keep each pull request focused on one change.
- Describe what changed and why, and link related issues (for example,
  `Closes #123`).
- Be responsive to review comments. Maintainers may edit or rebase contributions
  to keep the list consistent.
- For larger changes to the site or tooling, open an issue first to discuss the
  approach.

## License

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE), the same license as this project.

[new-issue]: https://github.com/kevxcode/awesome-websites/issues/new/choose
