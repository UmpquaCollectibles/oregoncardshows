"""Run after editing shows.js:  python3 tools/update.py
Rebuilds the show lists and event tags saved inside index.html and calendar/index.html,
so search engines and slow phones see the shows right away.
Needs: pip install playwright, plus Chrome or Chromium (set CHROME to its path if it isn't found)."""
import asyncio, datetime, json, os, re, shutil, sys
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGIONS = {'Portland Metro','Willamette Valley','Southern Oregon','Central Oregon','Coast','Eastern Oregon'}
NEED = ('name','city','region','venue','addr','url','hours','fee','dates')
raw = open(f'{ROOT}/shows.js', encoding='utf-8').read()
shows = json.loads(raw[raw.index('['):raw.rindex(']')+1])
events, bad = [], []
for s in shows:
    miss = [k for k in NEED if not s.get(k)]
    if miss: bad.append(f"{s.get('name','(no name)')}: missing {', '.join(miss)}"); continue
    if s['region'] not in REGIONS: bad.append(f"{s['name']}: unknown region {s['region']}")
    for d in s['dates']:
        m = {**s, **d}; a, _, b = d['on'].partition('/'); b = b or a
        try:
            if datetime.date.fromisoformat(b) < datetime.date.fromisoformat(a): raise ValueError
        except ValueError: bad.append(f"{s['name']}: bad date {d['on']}"); continue
        q = re.match(r'(.*), ([^,]+), OR (\d{5})$', m['addr'])
        if not q: bad.append(f"{s['name']}: address must end like 'Salem, OR 97301'"); continue
        if not m['url'].startswith('https://'): bad.append(f"{s['name']}: link must start with https://")
        events.append({'@context':'https://schema.org','@type':'Event','name':m['name'],'startDate':a,'endDate':b,'eventStatus':'https://schema.org/EventScheduled','eventAttendanceMode':'https://schema.org/OfflineEventAttendanceMode','url':m['url'],'description':f"{m['hours']}. Admission: {m['fee']}.",'location':{'@type':'Place','name':m['venue'],'address':{'@type':'PostalAddress','streetAddress':q[1],'addressLocality':q[2],'addressRegion':'OR','postalCode':q[3],'addressCountry':'US'}}})
if bad: sys.exit('Nothing changed. Fix these in shows.js:\n- ' + '\n- '.join(bad))
def put(html, id_, value):
    m = re.search(r'<(\w+) id="' + id_ + r'"[^>]*>', html); tag = m[1]
    end = html.index({'cnt':'</p>','soon':'</ul>','months':'</div>\n<p class="fine">'}[id_], m.end())
    return html[:m.end()] + value + html[end:]
async def main():
    async with async_playwright() as p:
        exe = os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium')
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox'])
        for f, ids in (('index.html', ['cnt','soon']), ('calendar/index.html', ['months'])):
            path = f'{ROOT}/{f}'; html = open(path, encoding='utf-8').read(); errs = []
            pg = await b.new_page(timezone_id='America/Los_Angeles'); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('file://' + path); await pg.wait_for_timeout(300)
            if errs: sys.exit(f'{f} has a script error, not saved: {errs}')
            for i in ids: html = put(html, i, await pg.evaluate('i=>document.getElementById(i).innerHTML', i))
            if ids == ['months']:
                j = json.dumps(events, ensure_ascii=False).replace('</', '<\\/')
                html = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m[1] + j + m[2], html, flags=re.S)
            open(path, 'w', encoding='utf-8').write(html)
        await b.close()
    print(f'Updated: {len(shows)} shows, {len(events)} dates')
asyncio.run(main())
