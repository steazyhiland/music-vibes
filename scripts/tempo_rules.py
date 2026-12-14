import json, csv, collections
c = json.load(open('deezer_cache.json')); vibes = json.load(open('vibes.json'))
info = {}
for r in csv.reader(open('lib.tsv'), delimiter='\t'):
    if len(r) < 7: continue
    v = c.get(r[2] + '\t' + r[1]) or {}
    bpm = float(r[6]) if r[6] not in ('0', '') else (v.get('bpm') or 0)
    info[int(r[0])] = (bpm, v.get('gain'))
member = collections.defaultdict(set)
for k, ids in vibes.items():
    for i in ids: member[i].add(k)
B = lambda i: info.get(i, (0, None))[0]
G = lambda i: info.get(i, (0, None))[1]
loud = lambda i: G(i) is not None and G(i) > -8      # hot master
quiet = lambda i: G(i) is not None and G(i) < -10.5
new = {k: set(v) for k, v in vibes.items()}
# Upbeat: drop slow or quiet songs
for i in vibes['Upbeat & Feel-Good']:
    if (B(i) and B(i) < 100) or quiet(i): new['Upbeat & Feel-Good'].discard(i); new['Chill & Acoustic'].add(i)
# Chill: fast + loud songs move to Upbeat
for i in vibes['Chill & Acoustic']:
    if B(i) >= 135 and loud(i): new['Chill & Acoustic'].discard(i); new['Upbeat & Feel-Good'].add(i)
# Throwbacks / Folk / Moody: slow & quiet ones also join Chill
for k in ('Pop-Punk & Emo Throwbacks', 'Folk & Americana', 'Moody Indie & Night Drives'):
    for i in vibes[k]:
        if B(i) and B(i) < 95 and quiet(i): new['Chill & Acoustic'].add(i)
# Folk & Americana with high energy also go to Upbeat
for i in vibes['Folk & Americana']:
    if B(i) >= 120 and loud(i): new['Upbeat & Feel-Good'].add(i)
pool = [i for i in info if not ({'Focus & Instrumental', 'Worship & Faith'} & member[i]) and i in member]
new['Walking Pad (110-130 BPM)'] = {i for i in pool if 110 <= B(i) <= 130 and not quiet(i)}
new['Running (150-180 BPM)'] = {i for i in pool if 150 <= B(i) <= 180 and G(i) is not None and G(i) > -9.5}
new['Wind Down (under 95 BPM)'] = {i for i in pool if 0 < B(i) < 95 and 'Loud & Heavy' not in member[i] and not loud(i)}
order = lambda k: sorted(new[k], key=lambda i: (B(i) or 999))
out = {k: (order(k) if '(' in k else sorted(new[k])) for k in new}
json.dump(out, open('vibes2.json', 'w'))
for k in out: print(len(vibes.get(k, [])), '->', len(out[k]), k)
