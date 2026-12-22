# Privacy mask for screen recording: blur sensitive text in the built site (run after build.py)
import re, sys, os, glob, json
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
words = ['7BMPJH', 'Pingsen Wang', 'Wanting Huang', '5651908526',
         'Narmer Pyramids View', 'Eileen Hotel Cairo', 'Eileen Hotel', 'Go Inn Backpackers', 'Go Inn',
         '娜芙蒂蒂酒店 Nefertiti Hotel', '娜芙蒂蒂酒店', 'Redcon Suites', 'Redcon', 'Beit Reihana',
         'Pickalbatros Royal Grand Sharm', 'Pickalbatros', 'Heaven Hostel', '1,300 美金']
pat = re.compile('|'.join([re.escape(w) for w in sorted(words, key=len, reverse=True)]
                          + [r'Nefertiti Hotel', r'\b(?:EY|MS|SM)\s?\d{2,4}\b', r'\+20[\d ]{8,}\d']), re.I)
def mask_html(h):
    out, skip = [], False
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<'):
            t = part.lower()
            if t.startswith('<script') or t.startswith('<style'): skip = True
            elif t.startswith('</script') or t.startswith('</style'): skip = False
            out.append(part)
        else:
            out.append(part if skip else pat.sub(lambda m: '<span class="pv">' + m.group(0) + '</span>', part))
    return ''.join(out)
n = 0
for f in glob.glob(f'{OUT}/*.html'):
    s = open(f, encoding='utf-8').read(); t = mask_html(s)
    if t != s: n += 1; open(f, 'w', encoding='utf-8').write(t)
sj = f'{OUT}/search.json'
if os.path.exists(sj):
    s = open(sj, encoding='utf-8').read(); open(sj, 'w', encoding='utf-8').write(pat.sub('●●●', s))
print('masked pages', n)
