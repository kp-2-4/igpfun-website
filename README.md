# iGPFun website

The static site that replaces the old WordPress site at `www.igpfun.com`.
Plain HTML, CSS and one small JavaScript file. No framework, no build step, no
npm. Everything served to visitors lives in `website/`.

---

## Changing the weekly race briefing

This is the one thing that needs doing every week, and it is a one word edit.

1. Open [`website/data/current-briefing.json`](website/data/current-briefing.json) on GitHub.
2. Click the pencil icon.
3. Change the value of `"current"` to this week's track:

   ```json
   { "current": "suzuka" }
   ```

4. Commit. The site redeploys itself in about a minute.

The valid track names are listed in the `_slugs` array inside that same file,
and they match the file names in `website/briefings/`. All 49 briefings already
exist, so you never need to create one, only point at it.

If you type a track name that does not exist, the site does not break: the Race
Briefing page keeps showing the schedule and the rules, and adds a note pointing
people at Discord. The mistake is visible but harmless.

---

## Editing page text

Every page has a marked region. Edit only what sits between these two lines:

```html
<!-- content:start -->
   ...this is yours to edit...
<!-- content:end -->
```

Everything outside it (the red menu bar, the footer, the `<head>`) is generated
and will be overwritten. To change the menu or footer, edit
`tools/shell/nav.html` or `tools/shell/footer.html`, then run:

```bash
python3 tools/reshell.py
```

That rewrites the shell around all 58 pages while leaving the content regions
untouched. It is safe to run repeatedly; running it twice changes nothing.

The first line inside the content region sets the page title and description:

```html
<!-- meta: title=Calendar | desc=The 2026 Season 2 schedule -->
```

---

## Previewing locally

```bash
python3 tools/serve.py
```

Then open <http://localhost:8000/>.

**Do not** preview by double clicking an HTML file. Browsers block local file
reads from a page, so the Race Briefing page cannot load its config over a
`file://` URL and will show a "cannot load" notice. It works fine once served
over http.

---

## Two house rules for content

1. **No long dashes.** Use commas, colons, periods or parentheses instead of
   the `—` and `–` characters.
2. **No `em` units in CSS.** Use `rem`, `px`, `%`, `vw`, `vh` or `ch`.

Both are checkable, and both should print nothing:

```bash
grep -rnE '[0-9.]+em\b' website/assets/css/
```

---

## Layout

```
website/            everything that gets published
  *.html            the eight main pages, plus 404
  briefings/        one page per track, 49 of them
  data/             current-briefing.json, the weekly switch
  assets/           css, js, self hosted Abel font, images, track maps
tools/              maintenance scripts, never published
  reshell.py        regenerates the shared shell around every page
  serve.py          local preview server
  shell/            the head, nav and footer templates
```

Deployment is handled by [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml),
which publishes the contents of `website/` as the site root on every push to
`main`. The GitHub repository must have **Settings > Pages > Source** set to
**GitHub Actions** for this to work.

---

## Things to be careful about

- **Never create a folder called `uploads`, `themes`, `plugins`, `cache` or
  `languages` inside `website/`.** `.gitignore` excludes those names at the
  repository root to keep the old WordPress export out of the repo. The rules
  are anchored so they only match the root, but the names are still worth
  avoiding to prevent confusion.
- **The old WordPress export is not in the repo.** `database.sql`, `uploads/`,
  `themes/`, `plugins/` and the 464 MB `.wpress` archive in `original/` all sit
  on disk as reference material and are deliberately ignored. The archive alone
  exceeds the 100 MB per file limit GitHub enforces, so a commit containing it
  would be rejected.
- **Track maps came from the WordPress export** and are already copied into
  `website/assets/img/maps/`. Adding a new one means dropping a PNG in there
  named after the track slug.

---

## Content that was not carried over

The old site had around 143 pages. This one covers the eight the league actually
needs. Still sitting in the WordPress export if you ever want them: the racing
school and setup guides, liveries and race numbers, broadcasts and donations,
the gallery, Formula Giving, the SFL Team Cup, and the per track "track info"
pages that were separate from the briefings.
