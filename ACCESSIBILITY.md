# Accessibility Statement

Awesome Websites is a curated directory for everyone. We want the website,
documentation, and contribution process to be usable by as many people as
possible — including people who use screen readers, keyboard-only navigation,
magnification, or reduced motion.

## Our commitment

- We aim to follow the [Web Content Accessibility Guidelines (WCAG) 2.1][wcag]
  at Level AA as a practical target for the GitHub Pages site.
- Accessibility barriers are treated as bugs. Reports are welcome and reviewed
  like any other bug report.
- Contributions that improve accessibility are welcome — see
  [CONTRIBUTING.md](CONTRIBUTING.md).

## What the site currently does

- Uses semantic HTML landmarks (`header`, `nav`, `main`, `footer`) and a
  "Skip to directory" link.
- Supports keyboard navigation with visible focus styles.
- Announces search result updates through a polite live region and exposes
  category filter state with `aria-pressed`.
- Respects `prefers-reduced-motion` for visitors who prefer less animation.
- Uses plain HTML, CSS, and JavaScript with no tracking scripts or third-party
  embeds.

## Known limitations

- The directory, search, and category filters require JavaScript. The same list
  is available as plain Markdown in [README.md](README.md).
- The site has not been independently audited, so some WCAG 2.1 AA criteria may
  not be fully met yet.
- Linked third-party websites follow their own accessibility practices, which
  we cannot control.
- Images and graphics may have incomplete or missing alternative text in some
  places; please report anything that blocks you.

## Supported environments

The site is tested in current desktop and mobile versions of major browsers
(Chrome, Edge, Firefox, and Safari). It should work in other modern browsers
that support ES6 JavaScript and CSS custom properties.

## Reporting an accessibility barrier

If something on the site, in the README, or in the contribution process creates
a barrier for you, please tell us:

- Open an issue using the **Report an accessibility barrier** template, or
- Email **kevxcode@gmail.com** with the page or URL, what you tried to do, what
  happened, and what would have helped. Please do not include sensitive personal
  information in public issues.

We review accessibility reports as soon as we can and welcome suggestions for
how to remove the barrier.

[wcag]: https://www.w3.org/TR/WCAG21/
