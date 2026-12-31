# aitoolsbox
🚀 Welcome to AI Tools Box! Your Ultimate Destination for AI Tools & Automation
Discover, explore, and use the best AI tools to boost creativity, automate tasks, and improve productivity.
✨ 100+ AI Tools  
🤖 AI & Automation  
✍️ Writing & Content Creation  
💻 Coding & Development  
🎨 Image & Video Generation  
⚡ Productivity & Innovation
Explore AI. Discover Possibilities. Build the Future.

---

## Website documentation

A fast, responsive, dependency-free directory of **120 tools** in **12 categories**.

## Features

- Search tool names, descriptions, categories, use cases and capabilities.
- Pricing filters, alphabetical sorting, and grid/list layouts.
- Bookmark tools using browser-local storage.
- Individual, crawlable tool pages and dedicated category pages.
- Original tool descriptions, typical capabilities, use cases, official links and indicative pricing models.
- Canonical URLs, unique page titles and descriptions, structured data, XML sitemap, robots.txt and mobile-friendly HTML.
- Plain HTML, CSS and JavaScript; no paid hosting, API keys, database or build step needed for deployment.

## Run locally

Open `index.html` directly in a browser, or start a local server:

```bash
python3 -m http.server 8000
```

Open http://localhost:8000/ in your browser.

## Publish to GitHub Pages

The project is configured for GitHub username **aitoolsbox7000-digital** and repository name **aitoolsbox**. Its expected public URL **after successful deployment** is:

https://aitoolsbox7000-digital.github.io/aitoolsbox/

1. Create a new GitHub repository at https://github.com/new. Use the repository name `aitoolsbox`. Select public visibility if using a free GitHub plan.
2. Extract the ZIP and upload **all contents inside** the `aitoolsbox` folder (not the enclosing folder) to the repository's main branch. Include hidden `.nojekyll`. Commit the files.
3. Open repository **Settings → Pages**. In **Build and deployment** choose **Deploy from a branch**, select **main** and **/(root)**, then click **Save**.
4. Watch the Pages deployment in the Actions tab. Once it succeeds, open the URL shown by GitHub Pages.

Alternatively, with Git and the GitHub CLI authenticated, run in the extracted source folder:

```bash
git init -b main
git add .
git commit -m "Launch AItoolsbox directory"
gh repo create aitoolsbox --public --source=. --remote=origin --push
```

Make sure the authenticated account is the intended owner before creating the repository. If a repository with that name already exists, do not overwrite it; review its contents first.

Official GitHub documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## Edit the directory

Edit `data/tools.txt` (one pipe-separated record per line):

```text
Category|Name|Official URL|Pricing|Description|Best for|Capability 1;Capability 2
```

Use one of these pricing values: `Free`, `Freemium`, `Paid`, `Free / Self-hosted`. Run:

```bash
python3 scripts/build.py
```

Commit all generated files, including `data/tools.json`, categories, tools, sitemap.xml and index.html.

If your deployed domain or repository name changes, regenerate with your real website URL:

```bash
SITE_URL=https://example.com/ python3 scripts/build.py
```

For Google Search Console, verify your actual deployed website using a supported method, then submit `sitemap.xml`. On a project-subpath site, the domain-root robots.txt controls crawler rules; the included project robots.txt is directly useful if the site is hosted at a domain root.

## Data and privacy notes

This is an independently created initial catalogue, not live pricing or a comprehensive provider audit. The descriptions and pricing categories are indicative and should be reviewed against official product websites before a public launch. Exact currency amounts are intentionally omitted because plans and limits change. No ratings, testimonials or affiliate links are fabricated.

No analytics, cookies or API keys are preconfigured. Saved tools are stored in each visitor's local browser. Hosting providers may retain standard access logs. Add your own contact details, privacy requirements, editorial review process and analytics only if they are appropriate for your project.

## Structure

- `index.html` – main searchable directory
- `tools/` – individual tool detail pages
- `categories/` – standalone category pages
- `about/` – directory methodology and privacy information
- `assets/` – CSS, JavaScript and favicon
- `data/tools.txt` – editable source catalogue
- `data/tools.json` – generated machine-readable catalogue
- `scripts/build.py` – zero-dependency generator
- `scripts/test.py` – structural validation
- `sitemap.xml`, `robots.txt`, `.nojekyll` – hosting and SEO files

## Directory v1 editorial workflow

This development branch adds a practical three-step workflow to every listing. Edit `data/guides.json` (one entry per exact tool name) and `data/pricing-reviewed.json` (only verified plan summaries and official citations). Run `python3 scripts/build.py` and `python3 scripts/test.py` after edits. Pricing information is indicative. Listings without a recent source-backed review explicitly show "Plan review pending"; review these before real launch. Guides are example starting points, not independently tested product walkthroughs. Preserve the published demo until release approval.

