/* Loads whichever race briefing data/current-briefing.json points at.
 *
 * To change the live briefing you edit that JSON file, not this script.
 *
 * Local preview: browsers block fetch() on file:// URLs, so opening
 * race-briefing.html straight off disk cannot work. Run the site over http:
 *     python3 tools/serve.py
 * then visit http://localhost:8000/race-briefing.html
 *
 * Every failure path leaves the static schedule and rules on the page and adds
 * a notice pointing at Discord. The page is never blank.
 */
(function () {
  "use strict";

  /* Allow-list. A slug from the JSON is only ever used after matching one of
   * these, so a typo (or a bad edit to the JSON) can never be interpolated
   * into a URL and walked out of the briefings directory. */
  var TRACKS = [
    "adelaide-street-circuit", "algarve-portimao", "barber-motorsports-park",
    "barcelona-gp", "barcelona-historic", "brands-hatch",
    "cota", "detroit", "donington-gp", "donington-national", "fuji",
    "hockenheim", "hungaroring", "imola", "indianapolis", "interlagos",
    "jerez", "laguna-seca", "long-beach", "magny-cours", "miami", "misano",
    "montreal", "monza", "mosport", "motegi", "mount-panorama-bathurst",
    "mugello", "nurburgring-gp", "okayama", "oulton-park", "phillip-island",
    "red-bull-ring", "road-america", "road-atlanta", "rudskogen", "sebring",
    "silverstone", "silverstone-historic", "snetterton-300", "sonoma-cup",
    "sonoma-indy", "spa-gp", "spa-classic", "suzuka", "vimala-daytona-road",
    "virginia-international-raceway", "watkins-glen-boot-chicane",
    "watkins-glen-classic-boot", "zandvoort", "zolder"
  ];

  var DISCORD = "https://discord.gg/pAduK2q";
  var target = document.getElementById("briefing-target");
  if (!target) { return; }

  function notice(html) {
    var box = document.createElement("div");
    box.className = "briefing-fallback";
    box.innerHTML = html;
    target.innerHTML = "";
    target.appendChild(box);
  }

  function cannotLoad(why) {
    if (why) { console.warn("[briefing] " + why); }
    notice(
      "<p><strong>This week's briefing could not be loaded.</strong></p>" +
      '<p>It is always posted in the <a href="' + DISCORD + '">iGPFun Discord</a> ' +
      "as well, so check there for the lap 1 no pass zone and the fuel numbers " +
      "before you race.</p>"
    );
  }

  /* Cache busting matters: GitHub Pages serves through a CDN with a ten minute
   * max-age, so without this an admin's change can take that long to appear. */
  function bust(url) {
    return url + (url.indexOf("?") === -1 ? "?" : "&") + "t=" + Date.now();
  }

  function fetchText(url) {
    return fetch(bust(url), { cache: "no-store" }).then(function (res) {
      if (!res.ok) { throw new Error(url + " returned " + res.status); }
      return res.text();
    });
  }

  if (location.protocol === "file:") {
    notice(
      "<p><strong>Local file preview cannot load the briefing.</strong></p>" +
      "<p>Browsers block reading local files from a page. Serve the site over " +
      "http instead:</p><p><code>python3 tools/serve.py</code></p>" +
      '<p>then open <code>http://localhost:8000/race-briefing.html</code></p>'
    );
    return;
  }

  fetchText("data/current-briefing.json")
    .then(function (text) {
      var slug;
      try {
        slug = JSON.parse(text).current;
      } catch (e) {
        throw new Error("current-briefing.json is not valid JSON: " + e.message);
      }
      if (typeof slug !== "string" || TRACKS.indexOf(slug) === -1) {
        throw new Error('"' + slug + '" is not a known track slug. It must be ' +
                        "one of the values listed in _slugs in that file.");
      }
      return fetchText("briefings/" + slug + ".html").then(function (page) {
        return { slug: slug, page: page };
      });
    })
    .then(function (got) {
      var doc = new DOMParser().parseFromString(got.page, "text/html");
      var content = doc.getElementById("briefing-content");
      if (!content) {
        throw new Error("briefings/" + got.slug + ".html has no #briefing-content");
      }

      /* The briefing pages live one directory down, so their relative image
       * paths start with ../ . This page is at the site root. */
      Array.prototype.forEach.call(content.querySelectorAll("img"), function (img) {
        var src = img.getAttribute("src") || "";
        if (src.indexOf("../") === 0) { img.setAttribute("src", src.slice(3)); }
        img.setAttribute("loading", "lazy");
      });
      Array.prototype.forEach.call(content.querySelectorAll("a[href]"), function (a) {
        var href = a.getAttribute("href");
        if (href.indexOf("../") === 0) { a.setAttribute("href", href.slice(3)); }
      });

      target.innerHTML = "";
      target.appendChild(content);

      var heading = content.querySelector("h2");
      if (heading) { document.title = heading.textContent + " | iGPFun"; }

      var perma = document.createElement("p");
      perma.innerHTML = '<small><a href="briefings/' + got.slug + '.html">' +
                        "Permanent link to this briefing</a></small>";
      target.appendChild(perma);
    })
    .catch(function (err) { cannotLoad(err && err.message); });
}());
