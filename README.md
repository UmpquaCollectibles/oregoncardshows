# oregoncardshows.com

Oregon card shows on one calendar, plus the front door to the Oregon Cards & Collectibles Community Discord.

- `shows.js`: every show on the site. This is the only file to edit when a show is added or changed.
- `index.html`: front page
- `calendar/index.html`: the calendar
- `submit/index.html`: short link (oregoncardshows.com/submit) to the "Submit a show" form
- `tools/update.py`: run it after editing `shows.js`. It checks the entries and refreshes the lists saved in both pages.
- `share.png`, `icon.png`: link preview image and site icon

When adding shows past March, or rechecking details, also update the month range and "gathered on" date in the text of `calendar/index.html`.

Visits are counted with Cloudflare Web Analytics (no cookies). The snippet sits just before `</body>` in all three pages; counts are in the Cloudflare dashboard under Web Analytics.
