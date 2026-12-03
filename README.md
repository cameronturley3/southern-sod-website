# Southern Sod website (static HTML/CSS)

- Edit copy in `_build/content.py` and templates/config in `_build/build.py`, then run `python3 _build/build.py` to regenerate every page, `sitemap.xml`, `robots.txt` and `llms.txt`.
- Preview locally: `python3 -m http.server 8080` in this folder, then open http://localhost:8080
- Deploy: drag this folder to Netlify (Forms auto-detects the `quote` form) or connect it to Cloudflare Pages (publish directory `.`; Cloudflare Pages needs a different form handler).

## Placeholders to replace before launch
| What | Where | Current value |
|---|---|---|
| Domain | `SITE` in `_build/build.py` (used in canonicals, OG, sitemap, robots, llms.txt, schema) | https://www.southernsod.example |
| Phone | `PHONE` / `PHONE_TEL` in `_build/build.py` | (404) 555-XXXX / +1404555XXXX |
| Email | `EMAIL` in `_build/build.py` | hello@southernsod.example |
| Hours | `HOURS` / `HOURS_SCHEMA` | Mon–Sat, 7am–6pm |
| Street address | Not on the site (service-area business). Add only if it will match your Google Business Profile exactly. | Atlanta, GA only |
| Testimonial | homepage, "What Atlanta Homeowners Say" | labeled SAMPLE, replace with a real review |
| About / bio page | founder story, photo, year founded, licenses & insurance, warranty, financing, social links, response time, credentials | yellow [bracketed] placeholders |
| About FAQ | "Are you licensed and insured?" and owner listing confirmation | placeholder answers, fill in or delete |
| Photos | `assets/img/` | Pexels free-license stock, swap for real job photos when available |

Name, phone, email, hours and "Atlanta, GA" all come from the config block. After launch they must match your Google Business Profile and other listings exactly (NAP consistency).

## IndexNow (do at launch, after the site is on your real domain)
Do not invent or commit a live IndexNow key before the domain is live.

1. Generate a key, for example `uuidgen` (a GUID with no braces).
2. Put a file at the site root named `{your-key}.txt` whose only contents are that same key.
3. Verify the site in [Bing Webmaster Tools](https://www.bing.com/webmasters), submit `sitemap.xml`, and enable IndexNow (or POST URLs to `https://api.indexnow.org/indexnow` with that key).
4. After you change `SITE` to the real domain, run `python3 _build/build.py` again so canonicals, the sitemap, robots.txt and llms.txt use it.

## AI crawlers and host settings
`robots.txt` explicitly allows Googlebot, Bingbot, OAI-SearchBot, ChatGPT-User, PerplexityBot and Google-Extended, and disallows `/thank-you/`. After you deploy, check Cloudflare Bot Fight Mode / Super Bot Fight Mode (and any Netlify bot or security plugins) so those crawlers are not blocked.

Image credits (Pexels License, free for commercial use): photos 5178034, 5231236, 9996541, 4030037, 21297784, 37601618, 36551708, 31127395, 35420341, 35996696 on pexels.com.

Homepage process and service-area photos, also Pexels License:
- https://www.pexels.com/photo/a-person-measuring-the-ground-with-a-tape-measure-7763709/ (Grégory Costa) — measuring a yard
- https://www.pexels.com/photo/a-woman-removing-the-grass-from-the-soil-7728043/ (Greta Hoffman) — soil prep
- https://www.pexels.com/photo/5231237/ (Anna Shvets) — laying a sod roll
- https://www.pexels.com/photo/close-up-of-a-sprinkler-25283561/ (Q. Hưng Phạm) — watering a finished lawn
- https://www.pexels.com/photo/residential-house-4469146/ (Curtis Adams) — brick suburban house and lawn
