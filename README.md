# Southern Sod Group

Static site for **Southern Sod Group** (Sod, Pavers & Hardscapes). This is not Southern Sod Sales, Inc.

Edit copy in `_build/content.py` and config in `_build/build.py`, then run:

```bash
python3 _build/build.py
```

That regenerates every HTML page, `sitemap.xml`, `robots.txt`, and `llms.txt`.

Local preview: `python3 -m http.server 8080` and open http://localhost:8080

## Branches

- `dev` is the preview branch. A push to `dev` builds with `BASE_PATH=/southern-sod-website` and publishes to https://cameronturley3.github.io/southern-sod-website/
- `main` deploys to Netlify. Do not merge to `main` until the owner says publish.

## Launch switch

`SITE` in `_build/build.py` is the single origin used for canonicals, Open Graph URLs, sitemap, robots.txt, llms.txt, and schema.

Current preview value:

`https://cameronturley3.github.io/southern-sod-website`

At launch:

1. Set `SITE` to the real origin with no path, likely `https://southernsodgroup.com`.
2. Replace the phone, email, and hours placeholders.
3. Rebuild with `python3 _build/build.py` and **no** `BASE_PATH`, so links are root-relative on the real domain.
4. Confirm every indexable page is `index,follow`. `/thank-you/` and `404.html` stay `noindex`.
5. Submit the sitemap in Google Search Console and Bing Webmaster Tools.

The GitHub Pages build sets `BASE_PATH`, and `SITE` is still the preview origin. Either one makes every preview page `noindex`. Preview `robots.txt` allows crawling so bots can read that tag. It does not `Disallow` pages. A production build, with `SITE` set to the real domain and no `BASE_PATH`, stays `index,follow` except `/thank-you/` and `404.html`.

GitHub project Pages serves `robots.txt` under `/southern-sod-website/robots.txt`. Crawlers look for robots.txt at the host root, so the preview robots file is not authoritative until the site is on its own domain.

## Form

The quote form is a Netlify Form named `quote`, with a honeypot, photo upload, and redirect to `/thank-you/`. That works on the Netlify production deploy.

The GitHub Pages preview cannot store submissions or photo uploads. The preview does not post to a made-up endpoint. On `github.io`, submit shows a note and asks the visitor to call. No request is sent.

## Placeholders the owner must fill

| Item | Where | Current value |
|---|---|---|
| Domain | `SITE` in `_build/build.py` | GitHub Pages preview origin |
| Phone | `PHONE` / `PHONE_TEL` | (404) 555-XXXX |
| Email | `EMAIL` | [EMAIL PLACEHOLDER] |
| Hours | `HOURS` | [HOURS PLACEHOLDER]. Omitted from schema until confirmed. |
| Reviews | homepage, `/reviews/`, city pages | [REAL REVIEWS GO HERE] |
| Project photos | `/projects/`, homepage, city pages | [PROJECT PLACEHOLDER - real job photo] |
| Owner bio and photo | `/about/` | [OWNER BIO PLACEHOLDER], [OWNER PHOTO PLACEHOLDER] |
| License / insurance | `/about/` | [LICENSE/INSURANCE - confirm before publishing] |
| Warranty | `/about/` | [WARRANTY - confirm or remove] |
| Social / GBP links | footer | [LINKS PLACEHOLDER] |
| Real job photos | site imagery | Licensed stock and existing site photos. Not presented as Southern Sod Group jobs. |

Do not add a street address. This is a service-area business. Location reference: North Atlanta / Sandy Springs–Dunwoody.

No prices, years in business, ratings, or project counts are published. There is no pricing or financing page.

## Additional pages

These URLs stay on the site. They are not in the primary navigation.

- `/service-areas/atlanta/`
- `/service-areas/decatur/`
- `/service-areas/smyrna/`
- `/service-areas/marietta/` — decide whether to keep as East Cobb-adjacent
- `/service-areas/milton/`, `/service-areas/brookhaven/`, `/service-areas/buckhead/` — phase 2; named on the service-areas hub
- `/sod-installation/residential/`
- `/sod-installation/new-construction-and-builder/`
- `/sod-installation/st-augustine-sod/`
- `/sod-installation/zoysia-sod/`

Peachtree Corners is named on the service-areas hub and does not have its own page.

At launch, if Search Console shows no leads from Atlanta, Decatur, or Smyrna, those three can 301 to `/service-areas/`.

## Image credits

New hardscape and lawn photos used on the rebuilt pages are from Pexels (Pexels License) or from photos already in this repository. They are illustrative. Replace them with real job photos before presenting any image as a Southern Sod Group project.

Pexels sources used in the rebuild:

- https://www.pexels.com/photo/38220910/ circular paver patio and stone wall
- https://www.pexels.com/photo/36613784/ backyard patio
- https://www.pexels.com/photo/39863610/ aerial backyard
- https://www.pexels.com/photo/30729599/ block wall
- https://www.pexels.com/photo/12029150/ mulch bed
- https://www.pexels.com/photo/4167967/ mulch texture
- https://www.pexels.com/photo/259588/ suburban home and lawn
- https://www.pexels.com/photo/280222/ lawn and house
