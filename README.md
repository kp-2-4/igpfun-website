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
   { "current": "montreal" }
   ```

4. Commit. The site redeploys itself in about a minute.

The valid track names are listed in the `_slugs` array inside that same file,
and they match the file names in `website/briefings/`. The round by round order
for the current season is in `_season_2026_s3` in the same file. 51 briefings
exist, so normally you only point at one rather than writing a new one.

If you type a track name that does not exist, the site does not break: the Race
Briefing page keeps showing the schedule and the rules, and adds a note pointing
people at Discord. The mistake is visible but harmless.

---

## At the start of a new season

Four things, once per season:

1. **Rewrite the table in [`website/calendar.html`](website/calendar.html).** Each
   row needs `data-race="YYYY-MM-DD"` set to the **Sunday** of that iRacing week.
   iRacing weeks start on a Tuesday, so the race Sunday is five days after the
   week start date shown on the official schedule.
2. **Update the season name** in the calendar hero and the `<!-- meta: -->` line.
3. **Update `_season_2026_s3`** in `current-briefing.json` to the new round order,
   and rename the key.
4. **Check every track on the calendar has a briefing.** If one does not, copy an
   existing file in `website/briefings/`, edit it, and add the new slug to **both**
   the `_slugs` list in `current-briefing.json` **and** the `TRACKS` array in
   `website/assets/js/briefing.js`. Those two lists and the files on disk must
   always agree.

The "Next race" marker on the calendar moves along on its own as dates pass, so
it does not need touching mid season.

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

- **The old WordPress export is not in this repo.** It lives in the sibling
  `Wordpress/` folder alongside this one:

  ```
  iGPFun/
    igpfun-website/     <- this repo, the new site
    Wordpress/          <- the old export, reference only, never committed
      database.sql, uploads/, themes/, plugins/, original/*.wpress
  ```

  Keep it. It is the source for anything else you ever want to migrate. Do not
  add it to this repo: the `.wpress` archive alone is 464 MB, well over the
  100 MB per file limit GitHub enforces, so the push would be rejected.
- **Do not create folders named `uploads`, `themes`, `plugins`, `cache` or
  `languages` at the root of this repo.** `.gitignore` blocks those names as a
  guard rail. They are anchored to the root, so `website/assets/img/` and
  friends are unaffected, but the names are still worth avoiding.
- **Track maps came from the WordPress export** and are already copied into
  `website/assets/img/maps/`. Adding a new one means dropping a PNG in there
  named after the track slug.
- **The hero photo is deliberately unbranded.** `hero-race.jpg` is used because
  it has no wordmark burnt into it. `hero-sfl-2024.jpg` is the current car and
  looks better, but it carries the old iGPFun wordmark and a "20 years" badge in
  its top left corner, which collides with the page heading at the screen sizes
  where the crop leaves that corner in frame. If you can crop that corner off it,
  swap the filename in `website/assets/css/site.css` and use it instead.

---

## Content that was not carried over

The old site had around 143 pages. This one covers the eight the league actually
needs. Still sitting in the WordPress export (`../Wordpress/database.sql`) if you
ever want them: the racing school and setup guides, liveries and race numbers,
broadcasts and donations, the gallery, Formula Giving, the SFL Team Cup, and the
per track "track info" pages that were separate from the briefings.
