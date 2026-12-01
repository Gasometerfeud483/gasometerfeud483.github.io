import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET, email.utils, datetime
Q = ['بوروسيا دورتموند', 'دورتموند الدوري الألماني']
items, seen = [], set()
for q in Q:
    url = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q + ' when:30d', 'hl': 'ar', 'gl': 'EG', 'ceid': 'EG:ar'})
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:
        print('fail', q, e); continue
    for it in root.iter('item'):
        t = (it.findtext('title') or '').strip()
        l = (it.findtext('link') or '').strip()
        src = it.findtext('source') or ''
        if src and t.endswith(' - ' + src): t = t[:-(len(src) + 3)]
        if not src and ' - ' in t: t, src = t.rsplit(' - ', 1)
        try: d = email.utils.parsedate_to_datetime(it.findtext('pubDate')).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        except Exception: continue
        if t in seen or not l.startswith('https://'): continue
        seen.add(t); items.append({'t': t, 'l': l, 's': src, 'd': d})
items.sort(key=lambda x: x['d'], reverse=True)
items = items[:30]
if items:
    json.dump({'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'items': items}, open('news.json', 'w'), ensure_ascii=False, indent=1)
print(len(items))
