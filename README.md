# Project Fermat

A volunteer initiative helping middle-school students (Classes 6–8) in underserved
schools across Delhi NCR build a foundation in **olympiad mathematics**, from NMTC
toward IOQM and RMO. Less about solving a particular problem, more about learning how
to look at one.

**Live site:** [projectfermat.vercel.app](https://projectfermat.vercel.app)
· **Get involved:** [theprojectfermat@gmail.com](mailto:theprojectfermat@gmail.com)

[![The Project Fermat home page](.github/screenshot.png)](https://projectfermat.vercel.app)

This repository holds the source for the website.

## At a glance

- **Static HTML + CSS.** No build step, no framework, no dependencies.
- **No client-side JavaScript.** The only `<script>` on each page is its JSON-LD
  structured data.
- **One stylesheet** (`styles.<hash>.css`) shared by every page.
- **Hosted on Vercel.** Every push to `main` deploys automatically.

## Quick start

```bash
git clone https://github.com/aksbhaskar/project-fermat.git
cd project-fermat
npx serve .        # or: python3 -m http.server
```

Then open the URL it prints (usually <http://localhost:3000>).

> Use a local server rather than opening the files directly. Pages use root-absolute
> paths (`/styles.<hash>.css`, `/logos/…`, `/mission`), and these break under `file://`.
> `npx serve` also handles clean URLs, so `/mission` serves `mission.html`, the same
> as on Vercel.

## Structure

```
index.html            Home: intro, "Who teaches with us", logo wall, volunteer call
mission.html          Mission
founders.html         Founders
privacy.html          Privacy Policy
terms.html            Terms & Conditions
404.html              Not found (served by Vercel for unknown routes)
styles.<hash>.css     All styles, shared by every page
robots.txt            Crawling rules (search and AI crawlers allowed)
sitemap.xml           Sitemap for search engines
llms.txt              Short plain-text summary of the site for AI assistants
llms-full.txt         Full text of every page for AI assistants
fonts/                Self-hosted Fraunces (woff2), referenced from the stylesheet
og/                   Share images (1200 × 630), one per page
vercel.json           Clean URLs (/mission, not /mission.html), no trailing slash
.github/              CI workflow, its check script and the README screenshot
logos/                Affiliation logos for the logo wall
photos/               Founder portraits
logo-256.png          Brand mark used in the lockup
favicon.ico, favicon-32.png, apple-touch-icon.png, icon-512.png
                      Favicons, touch icon and Open Graph image
```

## Design

A quiet, dark, editorial layout.

- **Type:** everything is set in [Fraunces](https://fonts.google.com/specimen/Fraunces)
  at weight 400, self-hosted from `fonts/`. One family and one weight; the
  optical-size axis separates headings from body text.
- **Colour:** a warm **gold** is the only accent. All colours are CSS variables at the
  top of the stylesheet:

  | Token       | Value     | Use                       |
  | ----------- | --------- | ------------------------- |
  | `--bg`      | `#0a0a0f` | Page background           |
  | `--ink`     | `#f4f1ea` | Body text                 |
  | `--muted`   | `#8a8778` | Secondary text            |
  | `--accent`  | `#e8c547` | Links, buttons, highlights |

- **Layout:** a fixed **left sidebar** (navigation, a Volunteer button, contact and
  copyright) sits beside a left-aligned **content column** that opens with the brand
  lockup. On narrow screens the sidebar collapses to a top bar.
- **Restraint:** no boxes, cards or panels, just type, generous spacing and hairline
  rules. The affiliations logo wall is the only bright element.

## Editing

There is no template engine, so **shared markup is copied onto every page**: the
`<head>` (fonts, favicons), the `<aside class="sidebar">` and the lockup. When you
change one of these, change it on all pages. Mark the current page's nav link with
`aria-current="page"`.

### Adding a page

1. Copy an existing page (for example `mission.html`) to `new-page.html`.
2. Update `<title>`, the meta description, `<link rel="canonical">`, the `og:` and
   `twitter:` tags and the JSON-LD block. Keep the JSON-LD to facts visible on the page.
3. Move `aria-current="page"` to the new nav link.
4. If it belongs in the nav, add the link to the sidebar on **every** page.
5. Add a `<url>` entry to `sitemap.xml` and a line to `llms.txt`.

Thanks to `cleanUrls`, the page is served at `/new-page`. Link to it that way, without
the `.html` extension.

### Adding an affiliation logo

Use SVG when available, otherwise export a WebP that fits within 400 × 144 pixels
without upscaling and preserves transparency. Put it in `logos/`. Add an
`<img>` with its intrinsic `width` and `height`, descriptive `alt` text, and
`loading="lazy"` if it is below the first row on desktop.

### Editing the stylesheet or images

Vercel caches versioned styles, logos, and portraits for a year. After changing
one, use the first 12 characters of its SHA-256 (from `shasum -a 256 FILE`) as
the filename's middle segment: `styles.<hash>.css`,
`logos/<name>.<hash>.webp` (or `.svg`), or `photos/<name>.<hash>.webp`.
Update every HTML reference to the old filename. Founder portraits are 168 × 168
pixel WebPs displayed at 84 × 84 pixels.

### Before you push

- Click through every page in the local preview, at desktop width and at phone width.
- If you changed a page's content, update its `<lastmod>` in `sitemap.xml`.
- If you changed visible text, make the same change in `llms.txt`, `llms-full.txt`
  and that page's JSON-LD (the home page FAQ appears in all three).
- Check that all internal links use clean paths (`/founders`, not `founders.html`).

### Automated checks

Every push and pull request runs `.github/scripts/check_site.py` (Python standard
library only). Run it locally with:

```bash
python3 .github/scripts/check_site.py
```

It fails if:

- an internal link, image, stylesheet `url()` or share image points at a page, file
  or `#id` that does not exist, or uses a relative or `.html` path;
- `sitemap.xml` lists a page that does not exist, misses one that does, or a page's
  canonical URL does not match its path;
- a hashed file name (`name.<hash>.ext`) no longer matches the first 12 characters of
  the file's SHA-256, or a file in `fonts/`, `logos/` or `photos/` has no hash.

## Deploy

The Vercel GitHub integration deploys every push to `main` to
[projectfermat.vercel.app](https://projectfermat.vercel.app). For larger changes,
open a pull request from a branch. Vercel normally builds a preview deployment for
each PR, which you can review before merging.

## License

The website code (HTML, CSS and configuration) is released under the
[MIT License](LICENSE), © Akshat Bhaskar.

The MIT License does **not** cover the following:

- The documents in `pdfs/` and the photographs in `photos/` remain
  © Akshat Bhaskar, all rights reserved. Do not copy, modify or redistribute them
  without written permission.
- The logos in `logos/` belong to their respective institutions and appear here only
  to show affiliation.
- The Fraunces font files in `fonts/` are licensed separately under the
  [SIL Open Font License](https://openfontlicense.org).

---

An initiative by [Akshat Bhaskar](https://akshatb.com) and
[Ishaan Harish](https://ishaanharish.me).
