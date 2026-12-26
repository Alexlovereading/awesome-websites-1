# Security Policy

## Supported Versions

Awesome Websites is a static curated directory published from the `main`
branch. Only the latest commit on `main` receives security fixes.

| Version | Supported |
| --- | --- |
| `main` (latest) | ✅ |
| Older commits and forks | ❌ |

## Reporting a Vulnerability

Please **do not** report security vulnerabilities through public GitHub issues.

If you find a security issue in this repository — for example in `scripts/`,
the GitHub Actions workflows, or the generated site under `docs/` — report it
privately:

1. Open the repository's **Security** tab and select **Report a vulnerability**
   (GitHub private vulnerability reporting), or
2. Email **kevxcode@gmail.com** with a description, steps to reproduce, and the
   potential impact.

You can expect an acknowledgement as soon as possible and updates while the
report is reviewed. Please give us a reasonable opportunity to fix the issue
before disclosing it publicly.

## Scope

**In scope:**

- Automation scripts (`scripts/build_site.py`, `scripts/check_links.py`)
- GitHub Actions workflows (`.github/workflows/`)
- The static site and its template (`docs/`, `scripts/site_template.html`)

**Out of scope:**

- Third-party websites linked in the directory. If a listed site becomes
  malicious, compromised, or serves unwanted content, please open an issue
  with the "Report a dead link or site problem" form so we can review the
  entry.
- Vulnerabilities in third-party services such as GitHub Pages or GitHub
  Actions runners; report those to the respective vendor.
