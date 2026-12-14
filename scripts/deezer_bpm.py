import csv, json, os, re, sys, time, urllib.request, urllib.parse, unicodedata
D = sys.argv[1]
lib = os.path.join(D, 'lib.tsv'); cache_f = os.path.join(D, 'deezer_cache.json')
cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9 ]', ' ', s).split()
def clean_title(t):
    t = re.sub(r'\s*[\(\[](feat|ft|with|remaster|live|demo|acoustic version|bonus|explicit|single|album)[^\)\]]*[\)\]]', '', t, flags=re.I)
    t = re.sub(r'\s+-\s+.*(remaster|version|edit|mix|live).*$', '', t, flags=re.I)
    return t.strip()
def main_artist(a):
    return re.split(r'\s+(feat\.?|ft\.?|&|with|and)\s+|,|/', a, flags=re.I)[0].strip() if a else a
last = [0.0]
def get(url):
    wait = 0.13 - (time.time() - last[0])
    if wait > 0: time.sleep(wait)
    last[0] = time.time()
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'music-bpm-lookup/1.0'})
            r = json.load(urllib.request.urlopen(req, timeout=15))
            if isinstance(r, dict) and r.get('error', {}).get('code') == 4:  # quota
                time.sleep(5); continue
            return r
        except Exception:
            time.sleep(2 * (attempt + 1))
    return None
def artist_ok(want, got):
    w, g = set(norm(want)), set(norm(got))
    return bool(w) and (w <= g or g <= w or len(w & g) / max(len(w), 1) >= 0.5)
def lookup(artist, title):
    a, t = main_artist(artist), clean_title(title)
    best = None; tried = 0
    for q in (f'artist:"{a}" track:"{t}"', f'{a} {t}'):
        r = get('https://api.deezer.com/search?' + urllib.parse.urlencode({'q': q, 'limit': 10}))
        for hit in (r or {}).get('data', []):
            if not artist_ok(a, hit['artist']['name']): continue
            if set(norm(clean_title(hit['title']))) != set(norm(t)) and best: continue
            tr = get(f"https://api.deezer.com/track/{hit['id']}") or {}
            res = {'id': hit['id'], 'bpm': tr.get('bpm', 0) or 0, 'gain': tr.get('gain'), 'match': hit['artist']['name'] + ' - ' + hit['title']}
            best = best or res; tried += 1
            if res['bpm']: return res
            if tried >= 3: return best
        if best: return best
    return {'id': None}
rows = [r for r in csv.reader(open(lib), delimiter='\t') if len(r) >= 3 and r[2] and 'Pimsleur' not in r[2]]
keys = sorted({(r[2], r[1]) for r in rows})
print(len(keys), 'unique songs;', len(cache), 'cached', flush=True)
for i, (a, t) in enumerate(keys):
    k = a + '\t' + t
    if k in cache: continue
    cache[k] = lookup(a, t)
    if i % 100 == 0:
        json.dump(cache, open(cache_f, 'w')); print(i, flush=True)
json.dump(cache, open(cache_f, 'w'))
found = [v for v in cache.values() if v.get('id')]
print('DONE matched', len(found), 'of', len(cache), '; with bpm>0:', sum(1 for v in found if v.get('bpm')), flush=True)
