# Writes one RSS feed per board with schedule items due today or earlier (UTC+3). Run daily by GitHub Actions.
import json,datetime as dt,html,re,email.utils as eu
now=(dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)+dt.timedelta(hours=3)).date()
S=json.load(open('rss/schedule.json')); B='https://ssnpinterest.github.io'
boards=sorted({s['board'] for s in S})
for b in boards:
    slug=re.sub(r'[^a-z0-9]+','-',b.lower()).strip('-')
    due=sorted([s for s in S if s['board']==b and dt.date.fromisoformat(s['date'])<=now],key=lambda s:s['date'],reverse=True)[:30]
    it=''.join(f'''<item><title>{html.escape(s["title"])}</title><link>{html.escape(s["link"])}</link><guid isPermaLink="false">{s["id"]}</guid>
<pubDate>{eu.format_datetime(dt.datetime.fromisoformat(s["date"]+"T00:00:00+00:00"))}</pubDate><description>{html.escape(s["desc"])}</description>
<enclosure url="{s["img"]}" type="image/png" length="0"/><media:content url="{s["img"]}" medium="image" type="image/png"/></item>''' for s in due)
    open(f'rss/{slug}.xml','w').write(f'''<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<title>Small Space Nest - {html.escape(b)}</title><link>{B}/</link><description>{html.escape(b)} from Small Space Nest</description><language>en-us</language>{it}</channel></rss>''')
    print(slug,len(due))
