# 長輩版：python3 home_src/build_home.py <已建好的網站資料夾> <輸出資料夾 home>
import re, sys, os, json, html, ast, shutil, glob
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); SITE, OUT = sys.argv[1:3]
sys.path.insert(0, HERE); from content import DAYS; from photos import P
os.makedirs(OUT, exist_ok=True)
src = open(f'{HERE}/../site_src/build.py').read()
m = re.search(r'^CLIMATE = (\{.*?^\})', src, re.S | re.M); CL = {k: dict(lat=float(a), lon=float(b), hi=float(c), lo=float(d)) for k, a, b, c, d in re.findall(r"'(\w+)':\s*dict\(n='[^']*', lat=([\d.]+), lon=([\d.]+), hi=([\d.]+), lo=([\d.]+)", m[1])}
figs = {}
for p in ['d0105','d0106','d0107','d0109','d0110','d0111','d0112','d0113','d0120','valley']:
    t = open(f'{SITE}/{p}.html').read()
    for f in re.findall(r'<figure.*?</figure>', t, re.S):
        i = re.search(r'src="([^"]+)"', f); c = re.search(r'<figcaption[^>]*>(.*?)</figcaption>', f, re.S)
        if not (i and c): continue
        cap = re.sub(r'<[^>]+>', '', c[1]); cr = re.search(r'data-credit="([^"]*)"', f)
        cred = html.unescape(cr[1]) if cr else (cap.split('照片：')[1] if '照片：' in cap else '')
        figs.setdefault(cap, (html.unescape(i[1]), cred))
ov = open(f'{HERE}/../site_src/ovmap_part.py').read()
PIN = {k: (n, float(x), float(y)) for k, n, x, y in re.findall(r"'(\w+)':\s*dict\(n='([^']+)', x=([\d.]+), y=([\d.]+)", ov)}
AT = dict(zip([d[0] for d in DAYS], ['', 'giza','giza','wd','wd','giza','abu','luxor','luxor','hurg','dahab','dahab','sinai','dahab','dahab','sharm','giza','giza','']))
used, days, creds = set(), [], []
def loc(f):
    if f not in used:
        used.add(f); im = Image.open(f'{SITE}/{f}').convert('RGB'); im.thumbnail((1600, 1600)); im.save(f'{OUT}/{f}', quality=84)
    return f
for d, title, place, wx, sleep, items in DAYS:
    out = []
    for key, h, t in items:
        if not key: s = ''
        elif key[0] == '@': s, c = P[key[1:]]; creds.append((h, c))
        elif key.endswith('.jpg'): s = loc(key)
        else:
            hit = [v for k, v in figs.items() if key in k]; assert hit, key
            s = hit[0][0]; assert hit[0][1], ('no credit', key)
            if (h, hit[0][1]) not in creds: creds.append((h, hit[0][1]))
        out.append(dict(s=s, h=h, t=t))
    c = CL.get(wx)
    days.append(dict(d=d, t=title, p=place, sl=sleep, at=AT[d], i=out, w=dict(la=c['lat'], lo=c['lon'], h=round(c['hi']), l=round(c['lo'])) if c else None))
loc('ovmap.jpg'); im = Image.open(f'{SITE}/hero.jpg').convert('RGB'); W, H = im.size
im.crop((0, int(H*.42), W, int(H*.86))).save(f'{OUT}/top.jpg', quality=86); shutil.copy(f'{SITE}/icon.png', f'{OUT}/icon.png')
# 照片授權要求註明作者：頁面上不顯示，另存一份文字檔
open(f'{OUT}/credits.txt', 'w').write('照片來源（Wikimedia Commons）\n' + '\n'.join(f'{a}：{b}' for a, b in creds) + '\n天氣：Open-Meteo\n')
data = json.dumps(dict(days=days, pin=PIN), ensure_ascii=False).replace('</', '<\\/')
open(f'{OUT}/index.html', 'w').write(open(f'{HERE}/page.html').read().replace('__DATA__', data))
open(f'{OUT}/manifest.webmanifest', 'w').write(json.dumps(dict(id='./', name='埃及旅行', short_name='埃及旅行', start_url='./', scope='./', display='standalone', background_color='#fdf8ec', theme_color='#fdf8ec', icons=[dict(src='icon.png', sizes='512x512', type='image/png')]), ensure_ascii=False))
print(len(days), 'days', len(used), 'local', len(creds), 'credits')
