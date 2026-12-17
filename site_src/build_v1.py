#!/usr/bin/env python3
"""Build the Egypt trip static site from the doc's markdown exports."""
import json, re, os, shutil, html, hashlib
from urllib.parse import unquote
import markdown
from PIL import Image

SRC = '/mnt/user-data/outputs/tabs'
LOCAL_IMG = '/mnt/user-data/uploads/埃及/.tmp_claude'
OUT = '/home/claude/site'
HERE = os.path.dirname(os.path.abspath(__file__))

shutil.rmtree(OUT, ignore_errors=True)
for d in ['img', 'css', 'js']:
    os.makedirs(f'{OUT}/{d}', exist_ok=True)

# ---------------------------------------------------------------- images
local = {  # blob id -> (source file, out name, caption credit)
    '640113ab-3f9f': ('金字塔演化圖.jpg', 'evolution.jpg'),
    '7396e42e-6e1e': ('階梯金字塔.jpg', 'djoser.jpg'),
    '6ef91d51-7a9a': ('紅色金字塔.jpg', 'red.jpg'),
    '3224309b-ce8c': ('曲折金字塔.jpg', 'bent.jpg'),
    '36293025-5ece': ('黑沙漠.jpg', 'black.jpg'),
    'd926c8a4-c45c': ('水晶山.jpg', 'crystal.jpg'),
    '8db6baba-3394': ('白沙漠.jpg', 'white.jpg'),
}
for bid, (src, out) in local.items():
    im = Image.open(f'{LOCAL_IMG}/{src}').convert('RGB')
    im.thumbnail((1400, 1400))
    im.save(f'{OUT}/img/{out}', quality=82)

raw = json.load(open(f'{HERE}/imgs_raw.json'))
W = {}  # key -> list of photo dicts
for k, lst in raw.items():
    W[k] = []
    for u, artist, lic, w, h in lst:
        m = re.search(r'/commons/(?:thumb/)?[0-9a-f]/[0-9a-f]{2}/([^/]+)', u)
        fname = unquote(m.group(1)) if m else ''
        W[k].append({'src': u, 'credit': f'{artist}／{lic}',
                     'page': 'https://commons.wikimedia.org/wiki/File:' + fname.replace(' ', '_'),
                     'ratio': round(w / h, 3)})

CAP = {  # captions for web photos
    'djoser': ['左塞爾階梯金字塔', '階梯金字塔近看'], 'heb': ['賽德節庭院的假神殿'],
    'unas': ['烏納斯金字塔墓室裡的金字塔文'],
    'mehu': ['梅胡墓彩色浮雕', '梅胡墓：生活場景', '梅胡墓：保存的原色'],
    'teti': ['提提金字塔外觀', '提提金字塔內部，牆上也有金字塔文'],
    'mereruka': ['梅瑞魯卡墓', '梅瑞魯卡墓：從假門走出的立像', '梅瑞魯卡墓浮雕'],
    'serapeum': ['塞拉佩烏姆的聖牛巨棺', '19 世紀考古時的塞拉佩烏姆版畫'],
    'red': ['紅色金字塔', '紅色金字塔與入口階梯'],
    'bent': ['彎曲金字塔：中途改角度', '彎曲金字塔保留原本的光滑外殼'],
    'giza': ['吉薩金字塔群'], 'sphinx': ['獅身人面像', '獅身人面像側面'],
    'khufu': ['胡夫金字塔的大走廊', '往上看大走廊'],
    'valley': ['卡夫拉河谷神廟的花崗岩巨石'],
    'meresankh': ['梅瑞桑卡三世墓內部', '梅瑞桑卡三世墓的岩刻立像'],
    'black': ['黑沙漠', '黑沙漠的火山岩小丘'],
    'white': ['白沙漠的白堊岩', '白沙漠', '白沙漠的岩柱'],
    'crystal': ['水晶山', '水晶山的石英結晶'], 'bahariya': ['巴哈里亞綠洲'],
    'gem': ['大埃及博物館外觀'], 'gemstair': ['大階梯'], 'ramesses': ['入口大廳的拉美西斯二世像'],
    'tut': ['圖坦卡門黃金面具'], 'cave': ['洞穴教堂主堂', '聖西門修道院'],
    'copticchurch': ['懸空教堂'], 'manshiyat': ['上山會經過的垃圾城 Manshiyat Naser'],
}
for k, caps in CAP.items():
    for p, c in zip(W[k], caps):
        p['cap'] = c

def ph(*keys):
    out = []
    for k in keys:
        out += W[k]
    return out

LOCAL_PH = {
    'djoser': {'src': 'img/djoser.jpg', 'cap': '左塞爾階梯金字塔與入口前的堤道', 'ratio': 1.333},
    'red': {'src': 'img/red.jpg', 'cap': '紅色金字塔', 'ratio': 1.333},
    'bent': {'src': 'img/bent.jpg', 'cap': '彎曲金字塔', 'ratio': 1.333},
    'black': {'src': 'img/black.jpg', 'cap': '黑沙漠', 'ratio': 1.5},
    'crystal': {'src': 'img/crystal.jpg', 'cap': '水晶山', 'ratio': 1.5},
    'white': {'src': 'img/white.jpg', 'cap': '白沙漠的白堊岩', 'ratio': 1.5},
}

# gallery shown at the top of an attraction card, chosen by its summary text
GALLERY = [
    ('左塞爾', ph('djoser', 'heb')), ('烏納斯', ph('unas')), ('梅胡', ph('mehu')),
    ('提提', ph('teti', 'mereruka')), ('塞拉佩烏姆', ph('serapeum')),
    ('達舒爾', ph('red', 'bent')), ('胡夫', ph('khufu')), ('卡夫拉', ph('valley')),
    ('九塔', ph('giza')), ('獅身', ph('sphinx')), ('梅瑞桑卡', ph('meresankh')),
    ('巴哈里亞', ph('bahariya', 'black')), ('水晶山', ph('crystal')), ('白沙漠', ph('white')),
    ('大埃及博物館', ph('gem', 'gemstair', 'ramesses', 'tut')),
    ('洞穴教堂', ph('cave', 'manshiyat')),
]

# ---------------------------------------------------------------- places
def gm(q, pid=None):
    from urllib.parse import quote
    u = 'https://www.google.com/maps/search/?api=1&query=' + quote(q)
    return u + ('&query_place_id=' + pid if pid else '')

P = {  # key: (name, lat, lon, google link)
    'cai': ('開羅國際機場', 30.1160, 31.4172, gm('Cairo International Airport', 'ChIJQU-oLggXWBQRhhPiUSGvZeA')),
    'djoser': ('左塞爾階梯金字塔', 29.8711, 31.2167, gm('Step Pyramid of Djoser', 'ChIJgVyyU9VLWBQRnfi--qd3xQg')),
    'unas': ('烏納斯金字塔', 29.8683, 31.2147, gm('Pyramid of Unas', 'ChIJAQAAk9RLWBQR-xj8Swl-BdY')),
    'mehu': ('梅胡墓', 29.8679, 31.2161, gm('Tomb of Mehu', 'ChIJk_-AkdRLWBQRKONZSHnu7SE')),
    'teti': ('提提金字塔', 29.8753, 31.2217, gm('Teti Pyramid', 'ChIJqdLlHYRJWBQRKb7N2XDymRs')),
    'mereruka': ('梅瑞魯卡墓', 29.8759, 31.2207, gm('Tomb of Mereruka', 'ChIJuZPT4YNJWBQRv4w-HVnz2r0')),
    'serapeum': ('塞拉佩烏姆', 29.8760, 31.2100, gm('Serapeum of Saqqara', 'ChIJ2fMlzX1JWBQRj1Xf6BHOJJ0')),
    'red': ('紅色金字塔', 29.8083, 31.2058, gm('Red Pyramid', 'ChIJyXTcJCNLWBQR3d_j4GP4zfE')),
    'bent': ('彎曲金字塔', 29.7903, 31.2092, gm('Bent Pyramid', 'ChIJTdpKM9O0WRQRlby9z6sQTWs')),
    'sphinx': ('獅身人面像', 29.9753, 31.1376, gm('Great Sphinx of Giza', 'ChIJeamuo2JPWBQRqb1mQKbw08k')),
    'khufu': ('胡夫大金字塔', 29.9792, 31.1342, gm('The Great Pyramid of Giza', 'ChIJGymPrIdFWBQRJCSloj8vDIE')),
    'meresankh': ('梅瑞桑卡三世墓', 29.9787, 31.1366, gm('Tomb of Meresankh III', 'ChIJu-WfYKlFWBQRDJQvUKGqGig')),
    'khafre': ('卡夫拉金字塔', 29.9761, 31.1308, gm('Pyramid of Khafre', 'ChIJO6TPdX5PWBQRkC1MF1gAvsE')),
    'pano': ('九塔觀景點', 29.9712, 31.1228, gm('Panoramic View of the Giza Pyramids', 'ChIJiY21bRRPWBQRKZkRp6IbRAE')),
    'khan': ('哈利利市集', 30.0475, 31.2622, gm('Khan el-Khalili', 'ChIJD1gOLOtAWBQREX0CYeTgYRc')),
    'muizz': ('穆伊茲大街', 30.0500, 31.2612, gm('Al Moez Ldin Allah Al Fatmi', 'ChIJIbGLO55AWBQRUPFbip1Ic5M')),
    'fishawy': ('El Fishawy 咖啡館', 30.0476, 31.2620, gm('El Fishawy Cafe', 'ChIJGbglAGA_WBQR0Ykz7VIRwq8')),
    'bawiti': ('巴哈里亞綠洲', 28.3500, 28.8667, gm('Bahariya Oasis', 'ChIJRVUIv01MXRQR3I_tC-H-KVU')),
    'black': ('黑沙漠', 28.1700, 28.7800, gm('Black Desert', 'ChIJZQ4jt4KoQhQRadUKAQnx2sE')),
    'crystal': ('水晶山', 27.6617, 28.4298, gm('Crystal Mountain', 'ChIJJ76n1a3PaRQRxDZXIicVugY')),
    'agabat': ('阿加巴特山谷', 27.4000, 28.1500, gm('Al Aqabat Area', 'ChIJO7pwGBq_aRQRQDssS16IenU')),
    'white': ('白沙漠國家公園', 27.2773, 28.2004, gm('White Desert National Park', 'ChIJuxbSDYKPaRQR3p636BDFf30')),
    'gem': ('大埃及博物館', 29.9950, 31.1193, gm('The Grand Egyptian Museum', 'ChIJ0YpKmDRFWBQRGibsxFtMdkU')),
    'citadel': ('薩拉丁城堡・穆罕默德阿里清真寺', 30.0286, 31.2597, gm('Saladin Citadel', 'ChIJY-3CkKxAWBQRby736eSW2y8')),
    'azhar': ('愛資哈爾清真寺', 30.0457, 31.2627, gm('Al-Azhar Mosque', 'ChIJ9SH986JAWBQR6FIeS8dSZ2c')),
    'hanging': ('懸空教堂', 30.0054, 31.2301, gm('Hanging Church', 'ChIJn3WoRhBHWBQRuhsCgung4tQ')),
    'serga': ('聖色爾爵巴克斯教堂', 30.0063, 31.2307, gm('Saints Sergius & Bacchus Church', 'ChIJl80F-RBHWBQRtcmwX6mTFd0')),
    'cave': ('洞穴教堂', 30.0331, 31.2786, gm('St. Simon The Tanner Monastery', 'ChIJbxnOr08_WBQRZEPxCwHIGgQ')),
}
MAPS = {
    'd0105': ['djoser', 'unas', 'mehu', 'teti', 'mereruka', 'serapeum', 'red', 'bent'],
    'd0106': ['sphinx', 'khufu', 'meresankh', 'khafre', 'pano', 'khan', 'muizz', 'fishawy'],
    'd0107': ['bawiti', 'black', 'crystal', 'agabat', 'white'],
    'd0109': ['gem', 'citadel', 'azhar', 'cai'],
    'd0120': ['cai', 'hanging', 'serga', 'cave'],
}

# ---------------------------------------------------------------- trip outline
DAYS = [  # date, weekday, title, sleep, page
    ('2027-01-04', '一', '台北出發 → 阿布達比轉機', '機上', 'd0104'),
    ('2027-01-05', '二', '落地開羅・薩卡拉・達舒爾', '吉薩金字塔區', 'd0105'),
    ('2027-01-06', '三', '吉薩金字塔・動力飛行傘・哈利利市集', '吉薩金字塔區', 'd0106'),
    ('2027-01-07', '四', '黑白沙漠（睡沙漠）', '白沙漠', 'd0107'),
    ('2027-01-08', '五', '白沙漠日出 → 回開羅', '吉薩', 'd0107'),
    ('2027-01-09', '六', '大埃及博物館 → 晚上飛亞斯文', '亞斯文', 'd0109'),
    ('2027-01-10', '日', '凌晨出發阿布辛貝・菲萊神廟', '亞斯文', None),
    ('2027-01-11', '一', '亞斯文風帆船 → 盧克索・晚上盧克索神廟、卡納克', '盧克索', None),
    ('2027-01-12', '二', '熱氣球？・帝王谷・哈特謝普蘇特神殿・曼農巨像', '盧克索', None),
    ('2027-01-13', '三', '丹德拉神廟 → 洪加達', '洪加達', None),
    ('2027-01-14', '四', '洪加達飛沙姆 → 達哈布', '達哈布', None),
    ('2027-01-15', '五', '達哈布：自潛、適應水性', '達哈布', None),
    ('2027-01-16', '六', '達哈布：AOW 課程', '達哈布', None),
    ('2027-01-17', '日', '達哈布：AOW 課程', '達哈布', None),
    ('2027-01-18', '一', '自由行程・22:00 夜爬西奈山', '山上', None),
    ('2027-01-19', '二', '西奈山日出 → 達哈布 → 沙姆', '沙姆', None),
    ('2027-01-20', '三', '飛回開羅・科普特開羅・洞穴教堂', '開羅', 'd0120'),
    ('2027-01-21', '四', '14:05 開羅起飛回台灣', '機上', None),
    ('2027-01-22', '五', '09:00 抵達桃園', '', None),
]

PAGES = [  # page id, file, nav label, source md, hero
    ('d0104', 'v2_d4', '1/4 出發', None),
    ('d0105', 'v2_d5', '1/5 薩卡拉・達舒爾', LOCAL_PH['djoser']),
    ('d0106', 'v2_d6', '1/6 吉薩', W['giza'][0]),
    ('d0107', 'v2_d7', '1/7–1/8 黑白沙漠', LOCAL_PH['white']),
    ('d0109', 'v2_d9', '1/9 大埃及博物館', W['gem'][0]),
    ('d0120', 'v2_d20', '1/20 洞穴教堂', W['cave'][0]),
    ('tips', 'v2_tips', '實用提醒與預算', None),
    ('souvenirs', 'v2_souv', '紀念品', None),
    ('arabic', 'v2_arab', '阿拉伯語', None),
    ('symbols', 'v2_sym', '古埃及符號', None),
]
EXTRA_WALL = {'d0120': ph('copticchurch'), 'd0106': [], 'd0105': [LOCAL_PH['red'], LOCAL_PH['bent']]}

# ---------------------------------------------------------------- markdown -> html
TL_ITEM = re.compile(r'^- \*\*([^*｜]+)｜([^*]+)\*\*(?:：(.*))?$')
TL_TIME = re.compile(r'^(\d{1,2}/\d{1,2} ?)?(約 ?)?(\d{1,2}:\d{2}|上午|下午|傍晚|晚上|清晨|中午)')

def timelines(md):
    lines, out, buf = md.split('\n'), [], []
    def flush():
        if len(buf) >= 3:
            out.append('<div class="timeline">')
            for t, title, note in buf:
                out.append(f'<div class="tl"><div class="tl-t">{esc_inline(t)}</div><div class="tl-b"><b>{esc_inline(title)}</b>'
                           + (f'<span>{esc_inline(note)}</span>' if note else '') + '</div></div>')
            out.append('</div>')
        else:
            for t, title, note in buf:
                out.append(f'- **{t}｜{title}**' + (f'：{note}' if note else ''))
        buf.clear()
    for ln in lines:
        m = TL_ITEM.match(ln)
        if m and TL_TIME.match(m.group(1)):
            buf.append(m.groups())
            continue
        if buf:
            flush()
        out.append(ln)
    if buf:
        flush()
    return '\n'.join(out)

def esc_inline(s):
    s = html.escape(s or '', quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>', s)
    return s

def fig(p, cls='g'):
    cap = html.escape(p.get('cap', ''))
    credit = p.get('credit')
    data = f' data-credit="{html.escape(credit)}" data-page="{p["page"]}"' if credit else ''
    return (f'<figure class="{cls}"><img loading="lazy" src="{p["src"]}" alt="{cap}"{data}'
            f' style="aspect-ratio:{p.get("ratio",1.5)}"><figcaption>{cap}</figcaption></figure>')

def gallery(photos):
    if not photos:
        return ''
    return '<div class="gallery">' + ''.join(fig(p) for p in photos) + '</div>'

def convert(md, pid):
    for a,b in [('磚砖','磚'),('砖','磚'),('吉萨','吉薩'),('粮','糧'),('却','卻'),('煉飯','煮飯')]:
        md = md.replace(a,b)
    md = '\n'.join(l for l in md.split('\n') if l.strip() != '-')
    md = timelines(md)
    used = []
    def det(m):
        summ = m.group(1).replace('▸', '').strip()
        g = []
        for kw, photos in GALLERY:
            if kw in summ:
                g = photos
                break
        used.extend(g)
        return (f'<details class="card" markdown="1"><summary>{html.escape(summ)}</summary>\n\n'
                + (gallery(g) + '\n\n' if g else ''))
    md = re.sub(r'^<details><summary>(.*?)</summary>\s*$', det, md, flags=re.M)
    md = md.replace('</details>', '\n</details>')
    def blob(m):
        bid = m.group(2)
        out = local[bid][1]
        used.append({'src': f'img/{out}', 'cap': m.group(1), 'ratio': 1.4})
        return f'\n<figure class="wide"><img loading="lazy" src="img/{out}" alt="{html.escape(m.group(1))}"><figcaption>{html.escape(m.group(1))}</figcaption></figure>\n'
    md = re.sub(r'!\[([^\]]*)\]\(blob/([0-9a-f-]+)\)', blob, md)
    md = md.replace('〔DIAGRAM〕', '<p class="note">📍 六個點的位置，看本頁最上面的地圖（號碼就是參觀順序）。</p>')
    h = markdown.markdown(md, extensions=['md_in_html', 'tables', 'sane_lists'])
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = h.replace('>Google 地圖</a>', ' class="gmap">Google 地圖</a>')
    return h, used

# ---------------------------------------------------------------- page shell
NAV = [('index', '目錄・今日行程')] + [(p[0], p[2]) for p in PAGES]

def shell(pid, title, body, extra_head=''):
    items = ''.join(f'<a href="{"index" if k=="index" else k}.html" class="{"on" if k==pid else ""}">{html.escape(lbl)}</a>' for k, lbl in NAV)
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}｜埃及 2027</title>
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#1f3a5f">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="img/icon.png"><link rel="apple-touch-icon" href="img/icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="stylesheet" href="css/style.css">
{extra_head}</head><body data-page="{pid}">
<header class="bar"><a class="home" href="index.html" aria-label="回目錄">‹ 目錄</a><span class="bar-t">{html.escape(title)}</span>
<button class="menu-btn" aria-label="所有頁面" onclick="document.body.classList.toggle('drawer-open')">☰</button></header>
<nav class="drawer" onclick="if(event.target.tagName==='A'||event.target===this)document.body.classList.remove('drawer-open')"><div class="drawer-in"><p class="drawer-h">跳到…</p>{items}</div></nav>
{body}
<div id="lb" class="lb" hidden><button class="lb-x" aria-label="關閉">✕</button><button class="lb-p" aria-label="上一張">‹</button><button class="lb-n" aria-label="下一張">›</button><figure><img alt=""><figcaption></figcaption></figure></div>
<script src="js/app.js"></script>
</body></html>'''

LEAF = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">'
        '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>\n')

all_photos = []
for i, (pid, src, label, hero) in enumerate(PAGES):
    md = open(f'{SRC}/{src}.md', encoding='utf-8').read()
    m = re.match(r'# (.+)\n', md)
    title = m.group(1) if m else label
    md = md[m.end():] if m else md
    if pid == 'd0104':
        md = ('## 時間表\n\n1/4（一）晚上從桃園出發，阿布達比轉機，1/5（二）清晨 05:10 落地開羅，當天直接包車跑薩卡拉與達舒爾，晚上住吉薩金字塔區。\n\n'
              '- **1/4 18:40｜桃園 T2 起飛（EY 899）**：飛 9 小時 50 分\n'
              '- **1/5 00:30｜抵達阿布達比 Zayed 國際機場 T-A**：轉機約 2 小時 20 分\n'
              '- **1/5 02:50｜阿布達比起飛（EY 711）**：飛 4 小時 20 分\n'
              '- **1/5 05:10｜抵達開羅國際機場 T2**：落地簽、SIM 卡、換錢\n'
              '- **1/5 約 07:30｜包車接機，直奔薩卡拉**：行程接 1/5\n\n## 航班資料\n\n' + md)
    body_html, used = convert(md, pid)
    wall = used + EXTRA_WALL.get(pid, [])
    seen, wall2 = set(), []
    for p in wall:
        if p['src'] not in seen:
            seen.add(p['src']); wall2.append(p)
    all_photos += [p['src'] for p in wall2]
    is_day = pid.startswith('d')
    hero_html = ''
    if hero:
        hero_html = (f'<div class="hero" style="background-image:url(\'{hero["src"]}\')"><div class="hero-in">'
                     f'<h1>{html.escape(title)}</h1></div></div>')
    else:
        hero_html = f'<div class="hero plain"><div class="hero-in"><h1>{html.escape(title)}</h1></div></div>'
    map_html = ''
    if pid in MAPS:
        pts = [{'n': P[k][0], 'lat': P[k][1], 'lon': P[k][2], 'g': P[k][3]} for k in MAPS[pid]]
        map_html = ('<section class="mapbox"><h2 class="sec">地圖</h2><div class="map" data-pts=\''
                    + html.escape(json.dumps(pts, ensure_ascii=False), quote=True)
                    + '\'></div><ol class="maplist">'
                    + ''.join(f'<li><a href="{p["g"]}" target="_blank" rel="noopener">{html.escape(p["n"])}</a></li>' for p in pts)
                    + '</ol><p class="hint">號碼是建議順序；點名稱或地圖上的點，直接開 Google 地圖。</p></section>')
    wall_html = ''
    if wall2 and is_day:
        wall_html = '<section class="wall"><h2 class="sec">照片牆</h2>' + gallery(wall2) + '</section>'
    prev_ = PAGES[i - 1] if i > 0 else None
    next_ = PAGES[i + 1] if i + 1 < len(PAGES) else None
    pager = '<nav class="pager">'
    pager += (f'<a href="{prev_[0]}.html" class="prev">‹ {html.escape(prev_[2])}</a>' if prev_ else '<a href="index.html" class="prev">‹ 目錄</a>')
    pager += (f'<a href="{next_[0]}.html" class="next">{html.escape(next_[2])} ›</a>' if next_ else '<a href="index.html" class="next">回目錄 ›</a>')
    pager += '</nav>'
    credits = [p for p in wall2 if p.get('credit')]
    cred_html = ''
    if credits:
        cred_html = ('<details class="credits"><summary>照片來源</summary><ul>' +
                     ''.join(f'<li>{html.escape(p.get("cap",""))}：<a href="{p["page"]}" target="_blank" rel="noopener">{html.escape(p["credit"])}</a>（Wikimedia Commons）</li>' for p in credits)
                     + '</ul></details>')
    body = (hero_html + '<main class="wrap">' + map_html + '<article class="content">' + body_html + '</article>'
            + wall_html + pager + cred_html + '</main>')
    open(f'{OUT}/{pid}.html', 'w', encoding='utf-8').write(
        shell(pid, label, body, LEAF if pid in MAPS else ''))

# ---------------------------------------------------------------- index
rows = ''
for d, wd, t, sleep, page in DAYS:
    mo, dd = int(d[5:7]), int(d[8:10])
    inner = (f'<div class="dc-date"><b>{mo}/{dd}</b><i>週{wd}</i></div><div class="dc-body"><b>{html.escape(t)}</b>'
             + (f'<span>住：{html.escape(sleep)}</span>' if sleep else '') + '</div>')
    if page:
        rows += f'<a class="dc has" href="{page}.html" data-date="{d}">{inner}<em>看行程 ›</em></a>'
    else:
        rows += f'<div class="dc" data-date="{d}">{inner}<em class="soon">整理中</em></div>'
guides = ''.join(f'<a class="guide" href="{p[0]}.html">{html.escape(p[2])}</a>' for p in PAGES[6:])
days_js = json.dumps([{'d': d, 'wd': wd, 't': t, 'p': page} for d, wd, t, sleep, page in DAYS], ensure_ascii=False)
hero = W['giza'][0]
index_body = f'''<div class="hero tall" style="background-image:url('{hero["src"]}')"><div class="hero-in">
<p class="kicker">2027 / 1 / 4 – 1 / 22</p><h1>埃及 19 天</h1>
<p class="sub">開羅・白沙漠・亞斯文・盧克索・達哈布・西奈山</p></div></div>
<main class="wrap">
<section id="now" class="now"></section>
<h2 class="sec">每天行程</h2>
<div class="days">{rows}</div>
<h2 class="sec">出發前看</h2>
<div class="guides">{guides}</div>
<section class="offline"><h2 class="sec">沒網路也能看</h2>
<p>第一次打開網站後，頁面會自動存在手機裡。到沙漠或飛機上前，先按下面的按鈕把所有頁面和照片存好；iPhone 用 Safari「分享 → 加入主畫面」，之後從主畫面點開最穩。</p>
<button id="saveAll" class="btn">把全部頁面和照片存到手機</button><p id="saveMsg" class="hint"></p>
<p class="hint">地圖底圖只會存你看過的範圍，出發前把每一天的地圖都打開看一下就好。</p></section>
<p class="foot">照片：自己的資料夾、Wikimedia Commons（各頁最下面有來源）。地圖：© OpenStreetMap。</p>
</main>
<script>window.TRIP_DAYS={days_js};</script>'''
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(shell('index', '目錄・今日行程', index_body))

# ---------------------------------------------------------------- assets
for f in ['style.css']:
    shutil.copy(f'{HERE}/{f}', f'{OUT}/css/{f}')
shutil.copy(f'{HERE}/app.js', f'{OUT}/js/app.js')

# icon
from PIL import ImageDraw, ImageFont
ic = Image.new('RGB', (512, 512), '#1f3a5f')
dr = ImageDraw.Draw(ic)
dr.polygon([(256, 110), (420, 400), (92, 400)], fill='#d9a441')
dr.polygon([(256, 110), (420, 400), (300, 400)], fill='#b9852c')
ic.save(f'{OUT}/img/icon.png')

pages = ['index.html'] + [f'{p[0]}.html' for p in PAGES]
local_assets = ['css/style.css', 'js/app.js', 'img/icon.png', 'manifest.webmanifest'] + [f'img/{v[1]}' for v in local.values()]
remote_imgs = sorted(set(s for s in all_photos + [W['giza'][0]['src'], W['gem'][0]['src'], W['cave'][0]['src']] if s.startswith('http')))
ver = hashlib.md5(''.join(open(f'{OUT}/{p}', encoding='utf-8').read() for p in pages).encode()
                  + open(f'{HERE}/app.js', 'rb').read() + open(f'{HERE}/style.css', 'rb').read()).hexdigest()[:8]
sw = open(f'{HERE}/sw.js', encoding='utf-8').read()
sw = sw.replace('__VER__', ver).replace('__CORE__', json.dumps(['./'] + pages + local_assets)) \
       .replace('__IMGS__', json.dumps(remote_imgs))
open(f'{OUT}/sw.js', 'w', encoding='utf-8').write(sw)
json.dump({'name': '埃及 2027 行程', 'short_name': '埃及行程', 'start_url': './index.html', 'display': 'standalone',
           'background_color': '#f5efe4', 'theme_color': '#1f3a5f',
           'icons': [{'src': 'img/icon.png', 'sizes': '512x512', 'type': 'image/png'}]},
          open(f'{OUT}/manifest.webmanifest', 'w'), ensure_ascii=False)
open(f'{OUT}/.nojekyll', 'w').close()
print('built', ver, len(remote_imgs), 'remote images')
