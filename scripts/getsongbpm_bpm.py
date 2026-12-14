"""Fill tempo gaps using the GetSongBPM API (https://getsongbpm.com/api).

Usage: GETSONGBPM_KEY=... python3 getsongbpm_bpm.py <data_dir>
Reads lib.tsv and deezer_cache.json; writes getsongbpm_cache.json.
Only songs without a Deezer BPM are looked up.
"""
import csv, json, os, re, sys, time, urllib.request, urllib.parse, unicodedata
D = sys.argv[1]; KEY = os.environ['GETSONGBPM_KEY']
BASE = os.environ.get('GETSONGBPM_BASE', 'https://api.getsong.co')
deez = json.load(open(os.path.join(D, 'deezer_cache.json')))
cache_f = os.path.join(D, 'getsongbpm_cache.json')
cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return set(re.sub(r'[^a-z0-9 ]', ' ', s).split())
def clean_title(t):
    t = re.sub(r'\s*[\(\[](feat|ft|with|remaster|live|demo|bonus|explicit|single|album)[^\)\]]*[\)\]]', '', t, flags=re.I)
    return re.sub(r'\s+-\s+.*(remaster|version|edit|mix|live).*$', '', t, flags=re.I).strip()
def main_artist(a):
    return re.split(r'\s+(?:feat\.?|ft\.?|&|with|and)\s+|,|/', a, flags=re.I)[0].strip()
def get(path, **params):
    params['api_key'] = KEY
    url = f'{BASE}/{path}/?' + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'music-vibes/1.0'})
            return json.load(urllib.request.urlopen(req, timeout=20))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403): raise
            time.sleep(5 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None
def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None
def lookup(artist, title):
    a, t = main_artist(artist), clean_title(title)
    r = get('search', type='both', lookup=f'song:{t} artist:{a}') or {}
    hits = r.get('search')
    if not isinstance(hits, list): return {'found': False}
    for h in hits:
        ha = (h.get('artist') or {}).get('name', '')
        if norm(a) & norm(ha) and norm(t) == norm(clean_title(h.get('title', ''))):
            s = (get('song', id=h['id']) or {}).get('song') or h
            return {'found': True, 'bpm': num(s.get('tempo')), 'dance': num(s.get('danceability')),
                    'acoustic': num(s.get('acousticness')), 'match': ha + ' - ' + h.get('title', '')}
    return {'found': False}
if __name__ == '__main__':
    rows = [r for r in csv.reader(open(os.path.join(D, 'lib.tsv')), delimiter='\t') if len(r) >= 3 and r[2]]
    keys = sorted({(r[2], r[1]) for r in rows if not (deez.get(r[2] + '\t' + r[1]) or {}).get('bpm') and 'Pimsleur' not in r[2]})
    limit = int(os.environ.get('LIMIT', '0')) or len(keys)
    print(len(keys), 'songs need a tempo;', len(cache), 'cached', flush=True)
    for i, (a, t) in enumerate(keys[:limit]):
        k = a + '\t' + t
        if k in cache: continue
        cache[k] = lookup(a, t); time.sleep(0.4)
        if i % 50 == 0: json.dump(cache, open(cache_f, 'w')); print(i, flush=True)
    json.dump(cache, open(cache_f, 'w'))
    f = [v for v in cache.values() if v.get('found')]
    print('DONE found', len(f), 'of', len(cache), '; with bpm:', sum(1 for v in f if v.get('bpm')), flush=True)
