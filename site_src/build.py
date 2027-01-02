#!/usr/bin/env python3
"""Build the Egypt trip static site from the doc's markdown exports."""
import json, re, os, shutil, html, hashlib
from urllib.parse import unquote
import markdown
from PIL import Image

SRC = os.environ.get('TABS_DIR', '/mnt/user-data/outputs/tabs')
LOCAL_IMG = '/mnt/user-data/uploads/埃及/.tmp_claude'
OUT = os.environ.get('OUT_DIR', '/home/claude/site')
HERE = os.path.dirname(os.path.abspath(__file__))

shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
for d in []:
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
    if not os.path.exists(f'{LOCAL_IMG}/{src}') and os.environ.get('PREV_SITE'):
        shutil.copy(os.path.join(os.environ['PREV_SITE'], out), f'{OUT}/{out}')
        continue
    im = Image.open(f'{LOCAL_IMG}/{src}').convert('RGB')
    im.thumbnail((1400, 1400))
    im.save(f'{OUT}/{out}', quality=82)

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
    'khan': ['哈利利市集的巷弄', '哈利利市集', '巴迪斯坦門 Bab al-Badistan', 'El Fishawy 咖啡館'],
    'philae': ['菲萊神廟', '菲萊神廟的伊西絲神殿'], 'philae2': ['圖拉真涼亭'], 'nub': ['努比亞村的彩色房子', '努比亞民宅'],
    'abusimbel': ['阿布辛貝大神殿', '大神殿門口的拉美西斯二世坐像'], 'abusmall': ['奈菲爾塔利小神殿'], 'abusanct': ['大神殿最深處的四尊神像'],
    'felucca': ['亞斯文的三角帆船'], 'karnak': ['卡納克列柱大廳', '卡納克神廟'], 'karnakram': ['公羊頭人面獅身像大道'], 'karnakob': ['卡納克的方尖碑'],
    'luxort': ['盧克索神廟塔門與方尖碑'], 'luxornight': ['夜晚打燈的盧克索神廟'], 'vok': ['從上方看帝王谷'], 'kv9': ['KV9 拉美西斯五世與六世墓'],
    'kv11': ['KV11 拉美西斯三世墓'], 'kv17': ['KV17 塞提一世墓'], 'kv62': ['KV62 圖坦卡門墓室壁畫'], 'memnon': ['曼農巨像'],
    'hatshepsut': ['哈特謝普蘇特神殿'], 'balloon': ['盧克索的熱氣球'],
    'djoser': ['左塞爾階梯金字塔', '階梯金字塔近看'], 'heb': ['賽德節庭院的假神殿'],
    'unas': ['烏納斯金字塔墓室裡的金字塔文'],
    'mehu': ['梅胡墓：抬供品的人', '梅胡墓：整面牆的彩色浮雕'],
    'teti': ['提提金字塔外觀', '提提金字塔內部：盡頭是石棺，兩邊牆上刻滿金字塔文'],
    'mereruka': ['梅瑞魯卡墓裡的假門', '梅瑞魯卡墓浮雕：趕牛的人，下面是一排排的鶴', '梅瑞魯卡墓浮雕：搬供品的人'],
    'serapeum': ['塞拉佩烏姆的聖牛巨棺', '19 世紀考古時的塞拉佩烏姆版畫'],
    'red': ['紅色金字塔', '遠看紅色金字塔'],
    'bent': ['彎曲金字塔：中途改角度', '彎曲金字塔保留原本的光滑外殼'],
    'giza': ['吉薩金字塔群'], 'sphinx': ['獅身人面像', '獅身人面像側面'],
    'khufu': ['胡夫金字塔的大走廊', '往上看大走廊'],
    'valley': ['卡夫拉河谷神廟的花崗岩巨石'],
    'meresankh': ['梅瑞桑卡三世墓內部', '梅瑞桑卡三世墓：直接從岩壁刻出來的一排女性立像'],
    'black': ['黑沙漠', '黑沙漠地上的黑色火山石'],
    'white': ['白沙漠的白堊岩', '白沙漠', '白沙漠的岩柱'],
    'crystal': ['水晶山中間的天然穿洞', '水晶山的結晶，近看是一顆一顆的'], 'bahariya': ['巴哈里亞綠洲'],
    'gem': ['大埃及博物館外觀：入口是一座金字塔造型的大門'], 'gemstair': ['大階梯'], 'ramesses': ['入口大廳的拉美西斯二世像'],
    'tut': ['圖坦卡門黃金面具'], 'cave': ['洞穴教堂主堂：從最裡面往外看', '洞穴教堂主堂：一層一層往上的座位'],
    'copticchurch': ['懸空教堂院子裡的馬賽克：聖家族逃到埃及'], 'manshiyat': ['上山會經過的垃圾城 Manshiyat Naser'],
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
    'djoser': {'src': 'djoser.jpg', 'cap': '左塞爾階梯金字塔與入口前的堤道', 'ratio': 1.333},
    'red': {'src': 'red.jpg', 'cap': '紅色金字塔', 'ratio': 1.333},
    'bent': {'src': 'bent.jpg', 'cap': '彎曲金字塔', 'ratio': 1.333},
    'black': {'src': 'black.jpg', 'cap': '黑沙漠', 'ratio': 1.5},
    'crystal': {'src': 'crystal.jpg', 'cap': '水晶山', 'ratio': 1.5},
    'white': {'src': 'white.jpg', 'cap': '白沙漠的白堊岩', 'ratio': 1.5},
}

# gallery shown at the top of an attraction card, chosen by its summary text
GALLERY = [
    ('拉美西斯二世巨像', ph('ramesses')), ('阿布辛貝', ph('abusimbel', 'abusmall', 'abusanct')), ('菲萊', ph('philae', 'philae2')),
    ('努比亞', ph('nub', 'felucca')), ('盧克索神廟', ph('luxort', 'luxornight')), ('卡納克', ph('karnak', 'karnakram', 'karnakob')),
    ('帝王谷 Valley', ph('vok')), ('開放的墓室', ph('kv9', 'kv11', 'kv17')), ('圖坦卡門', ph('kv62', 'tut')),
    ('哈特謝普蘇特', ph('hatshepsut')), ('曼農', ph('memnon')), ('熱氣球', ph('balloon')),
    ('左塞爾', ph('djoser', 'heb')), ('烏納斯', ph('unas')), ('梅胡', ph('mehu')),
    ('提提', ph('teti', 'mereruka')), ('塞拉佩烏姆', ph('serapeum')),
    ('達舒爾', ph('red', 'bent')), ('三座金字塔', ph('giza')), ('哈利利', ph('khan')),
    ('獅身', ph('sphinx', 'valley')), ('梅瑞桑卡', ph('meresankh')),
    ('黑沙漠', ph('black')), ('水晶山', ph('crystal')), ('白沙漠', ph('white')),
    ('大埃及博物館', ph('gem', 'gemstair', 'ramesses', 'tut')),
    ('洞穴教堂', ph('cave', 'manshiyat')),
]

# ---------------------------------------------------------------- places
def gm(q, pid=None):
    from urllib.parse import quote
    u = 'https://www.google.com/maps/search/?api=1&query=' + quote(q)
    return u + ('&query_place_id=' + pid if pid else '')

P = {  # key: (name, lat, lon, google link)
    'memphis': ('孟菲斯露天博物館', 29.8494, 31.2550, gm('Mit Rahina Museum', 'ChIJxUNnBg9KWBQR_iz0YAOkx2g')),
    'asw': ('亞斯文（出發）', 24.0889, 32.8998, gm('Aswan')),
    'abus': ('阿布辛貝神殿', 22.3372, 31.6258, gm('Abu Simbel Temples', 'ChIJWwUmsYipOhQR0pj4GGbM06c')),
    'philae': ('菲萊神廟', 24.0254, 32.8844, gm('Philae Temple Aswan', 'ChIJv5wpvr9iNhQRRwF484vvcdU')),
    'nubian': ('努比亞村 Gharb Soheil', 24.1140, 32.8870, gm('Gharb Soheil Nubian Village Aswan')),
    'luxort': ('盧克索神廟', 25.6995, 32.6391, gm('Luxor Temple', 'ChIJYd_aHsQVSRQRgX1sNFyJk3Y')),
    'karnak': ('卡納克神廟', 25.7188, 32.6573, gm('Karnak Temple Luxor', 'ChIJzcD-KJIVSRQR2FnCCMDoGsc')),
    'souk': ('盧克索市集 El-Souk', 25.6991, 32.6411, gm('El - Souk Luxor', 'ChIJ2Rbqos0VSRQRRdkYQjBZQgA')),
    'vok': ('帝王谷', 25.7402, 32.6014, gm('Valley of the Kings Luxor', 'ChIJ1_7etYo9SRQR2qnjovbMj3E')),
    'hat': ('哈特謝普蘇特神殿', 25.7383, 32.6065, gm('Mortuary Temple of Hatshepsut', 'ChIJ3ae_xxgWSRQR07VjFXrhHwM')),
    'memnon': ('曼農巨像', 25.7204, 32.6104, gm('Colossi of Memnon', 'ChIJCQiffGsWSRQRO-o7fYKJVwc')),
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
    'd0110': ['asw', 'abus', 'philae'],
    'd0111': ['karnak', 'souk'],
    'd0112': ['luxort', 'vok', 'hat', 'memnon'],
    'd0105': ['djoser', 'unas', 'mehu', 'teti', 'mereruka', 'serapeum', 'red', 'bent'],
    'd0106': ['sphinx', 'khufu', 'meresankh', 'khafre', 'pano', 'khan', 'muizz', 'fishawy'],
    'd0107': ['bawiti', 'black', 'crystal', 'agabat', 'white'],
    'd0109': ['gem', 'citadel', 'azhar', 'cai'],
    'd0120': ['cai', 'hanging', 'serga', 'cave'],
}

# ---------------------------------------------------------------- trip outline
DAYS = [  # date, weekday, title, sleep, page
    ('2027-01-04', '一', '台北出發 → 阿布達比轉機', '機上', 'd0104'),
    ('2027-01-05', '二', '落地開羅・薩卡拉・達舒爾', 'Narmer Pyramids View（吉薩）', 'd0105'),
    ('2027-01-06', '三', '動力飛行傘・吉薩金字塔・哈利利市集', 'Narmer Pyramids View（吉薩）', 'd0106'),
    ('2027-01-07', '四', '黑白沙漠（睡沙漠）', '白沙漠', 'd0107'),
    ('2027-01-08', '五', '白沙漠日出 → 回開羅', 'Eileen Hotel（開羅市區）', 'd0107'),
    ('2027-01-09', '六', '大埃及博物館 → 晚上飛亞斯文', 'Go Inn Backpackers（亞斯文）', 'd0109'),
    ('2027-01-10', '日', '凌晨出發阿布辛貝・菲萊神廟', 'Go Inn Backpackers（亞斯文）', 'd0110'),
    ('2027-01-11', '一', '亞斯文 → 盧克索・卡納克神廟・市集', '娜芙蒂蒂酒店（盧克索）', 'd0111'),
    ('2027-01-12', '二', '熱氣球・帝王谷・三角帆船・盧克索神廟夜景', '娜芙蒂蒂酒店（盧克索）', 'd0112'),
    ('2027-01-13', '三', '丹德拉神廟 → 洪加達', 'Redcon Suites（洪加達）', 'd0113'),
    ('2027-01-14', '四', '洪加達飛沙姆 → 達哈布', 'Beit Reihana（達哈布）', 'd0114'),
    ('2027-01-15', '五', '達哈布休息・晚上夜爬西奈山', '夜爬西奈山（Beit Reihana 房間保留）', 'd0115'),
    ('2027-01-16', '六', '西奈山日出・聖凱瑟琳修道院 → 達哈布', 'Beit Reihana（達哈布）', 'd0115'),
    ('2027-01-17', '日', '達哈布：AOW 課程', 'Beit Reihana（達哈布）', 'd0118'),
    ('2027-01-18', '一', '達哈布：AOW 課程', 'Beit Reihana（達哈布）', 'd0118'),
    ('2027-01-19', '二', '達哈布 → 沙姆', 'Airbnb 公寓（沙姆）', 'd0118'),
    ('2027-01-20', '三', '飛回開羅・科普特開羅・洞穴教堂', 'Heaven Hostel（開羅市區）', 'd0120'),
    ('2027-01-21', '四', '13:50 開羅起飛回台灣', '機上', 'd0121'),
    ('2027-01-22', '五', '09:00 抵達桃園', '', 'd0121'),
]

PAGES = [  # page id, file, nav label, source md, hero
    ('d0104', 'v2_d4', '1/4 出發', {'src': 'dh_d0104.jpg'}),
    ('d0105', 'v2_d5', '1/5 薩卡拉・達舒爾', LOCAL_PH['djoser']),
    ('d0106', 'v2_d6', '1/6 吉薩', W['giza'][0]),
    ('d0107', 'v2_d7', '1/7–1/8 黑白沙漠', LOCAL_PH['white']),
    ('d0109', 'v2_d9', '1/9 大埃及博物館', W['gem'][0]),
    ('d0110', 'v2_d10', '1/10 阿布辛貝・菲萊', W['abusimbel'][0]),
    ('d0111', 'v2_d11', '1/11 卡納克神廟', W['karnak'][1]),
    ('d0112', 'v2_d12', '1/12 西岸・盧克索神廟', W['hatshepsut'][0]),
    ('d0113', 'v2_d13', '1/13 丹德拉・洪加達', {'src': 'dh_d0113.jpg'}),
    ('d0114', 'v2_d14', '1/14 飛沙姆・達哈布', {'src': 'dh_d0114.jpg'}),
    ('d0115', 'v2_d15', '1/15–1/16 西奈山・修道院', {'src': 'dh_d0115.jpg'}),
    ('d0118', 'v2_d18', '1/17–1/19 潛水 AOW・沙姆', {'src': 'dh_d0118.jpg'}),
    ('d0120', 'v2_d20', '1/20 科普特開羅・洞穴教堂', W['cave'][0]),
    ('d0121', 'v2_d21', '1/21 回台灣', {'src': 'dh_d0121.jpg'}),
    ('mind', 'v2_mind', '埃及旅遊應有的心態', None),
    ('valley', 'v2_valley', '帝王谷導覽', None),
    ('hotels', 'v2_hotels', '住宿', None),
    ('budget', 'v2_budget', '旅費預估', None),
    ('tips', 'v2_tips', '實用提醒', None),
    ('souvenirs', 'v2_souv', '紀念品採購指南', None),
    ('food', 'v2_food', '餐廳推薦', None),
    ('arabic', 'v2_arab', '阿拉伯語', None),
    ('glance', 'v2_glance', '一頁看懂', None),
    ('hiero', 'v2_hiero', '聖書體速成', None),
    ('symbols', 'v2_sym', '古埃及符號', None),
    ('gods', 'v2_gods', '埃及眾神', None),
    ('timeline', 'v2_timeline', '古埃及年表', None),
    ('people', 'v2_people', '這趟會遇到的人', None),
    ('guide', 'v2_guide', '導遊知識筆記', None),
]
EXTRA_WALL = {'d0110': ph('felucca'), 'd0120': ph('copticchurch'), 'd0106': [], 'd0105': [LOCAL_PH['red'], LOCAL_PH['bent']]}

# ---------------------------------------------------------------- markdown -> html
TL_ITEM = re.compile(r'^- \*\*([^*｜]+)｜([^*]+)\*\*(?:：(.*))?$')
TL_TIME = re.compile(r'^(\d{1,2}/\d{1,2} ?)?(約 ?)?(\d{1,2}:\d{2}|上午|下午|傍晚|晚上|清晨|中午|早上|白天|全天)')

def timelines(md):
    lines, out, buf = md.split('\n'), [], []
    def flush():
        if len(buf) >= 3:
            t0 = TL_TIME.match(buf[0][0]); t1 = re.findall(r'\d{1,2}:\d{2}', buf[-1][0])
            span = (t0.group(3) if t0 else buf[0][0]) + ('–' + t1[-1] if t1 else '')
            out.append(f'<details><summary>▸ {span}，共 {len(buf)} 項</summary>')
            out.append('')
            out.append('<div class="timeline">')
            for t, title, note in buf:
                out.append(f'<div class="tl"><div class="tl-t">{esc_inline(t)}</div><div class="tl-b"><b>{tl_link(esc_inline(title))}</b>'
                           + (f'<span>{tl_link(esc_inline(note))}</span>' if note else '') + '</div></div>')
            out.append('</div>')
            out.append('')
            out.append('</details>')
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

TL_LINKS = [('左塞爾階梯金字塔', 'djoser'), ('烏納斯金字塔', 'unas'), ('梅胡墓', 'mehu'), ('提提金字塔', 'teti'), ('塞拉佩烏姆', 'serapeum'), ('梅瑞魯卡墓', 'mereruka'),
    ('提提金字塔', 'teti'), ('紅色金字塔', 'red'), ('彎曲金字塔', 'bent'), ('孟菲斯露天博物館', 'memphis'), ('獅身人面像', 'sphinx'),
    ('胡夫大金字塔', 'khufu'), ('胡夫金字塔', 'khufu'), ('卡夫拉', 'khafre'), ('梅瑞桑卡三世墓', 'meresankh'), ('九塔觀景點', 'pano'), ('哈利利市集', 'khan'), ('穆伊茲大街', 'muizz'),
    ('大埃及博物館', 'gem'), ('薩拉丁城堡', 'citadel'), ('開羅機場', 'cai'), ('開羅國際機場', 'cai'), ('巴哈里亞綠洲', 'bawiti'), ('黑沙漠', 'black'),
    ('水晶山', 'crystal'), ('阿加巴特山谷', 'agabat'), ('白沙漠', 'white'), ('黑白沙漠', 'white')]

def tl_link(h):
    used = set()
    for kw, k in sorted(TL_LINKS, key=lambda x: -len(x[0])):
        if kw in h and k not in used:
            # skip if inside an existing link
            pos = h.find(kw)
            before = h[:pos]
            if before.count('<a ') > before.count('</a>'):
                continue
            h = h[:pos] + f'<a class="tl-link" href="{P[k][3]}" target="_blank" rel="noopener">{kw}</a>' + h[pos+len(kw):]
            used.add(k)
    return h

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

PH_USED = set()  # 內文照片，按「存到手機」時一起存
def convert(md, pid):
    for a,b in [('磚砖','磚'),('砖','磚'),('吉萨','吉薩'),('粮','糧'),('却','卻'),('煉飯','煮飯')]:
        md = md.replace(a,b)
    md = '\n'.join(l for l in md.split('\n') if l.strip() != '-')
    md = md.replace('- [ ] ', '- ☐ ')
    md = timelines(md)
    used = []
    def det(m):
        summ = m.group(1).replace('▸', '').strip()
        g = []
        for kw, photos in (GALLERY if pid.startswith('d') and pid not in ('d0110', 'd0111', 'd0113') else []):
            if pid == 'd0112' and kw not in ('熱氣球', '圖坦卡門'):
                continue
            if kw in summ:
                g = photos
                break
        used.extend(g)
        return (f'<details class="card" markdown="1"><summary>{html.escape(summ)}</summary>\n\n'
                + (gallery(g) + '\n\n' if g else ''))
    md = re.sub(r'^<details><summary>(.*?)</summary>\s*$', det, md, flags=re.M)
    def galph(m):
        kw = m.group(1)
        for k, photos in GALLERY:
            if k == kw:
                used.extend(photos)
                return '\n' + gallery(photos) + '\n'
        return ''
    md = re.sub(r'\{\{gal:([^}]+)\}\}', galph, md)
    PHI = json.load(open(f'{HERE}/ph_img.json', encoding='utf-8'))
    PHR = json.load(open(f'{HERE}/ph_ratio.json', encoding='utf-8'))
    def phf(m):
        k, cap = m.group(1), m.group(2)
        p = PHI[k]
        PH_USED.add(p['src'])
        r = PHR.get(p['page'])  # 先留好照片的位置，載入時版面才不會跳；直的照片限制寬度，才不會被裁掉上下
        return ('\n<figure class="wide ph"><img loading="lazy"' + (f' style="aspect-ratio:auto {r}' + (f';max-width:calc(70vh*{r})' if r < 1.35 else '') + '"' if r else '') + ' src="' + p['src'] + '" alt="' + html.escape(cap) + '" data-credit="' + html.escape(p['credit'])
                + '" data-page="' + p['page'] + '"><figcaption>' + html.escape(cap) + '<span class="cr">照片：<a href="' + p['page'] + '" target="_blank" rel="noopener">'
                + html.escape(p['credit']) + '</a></span></figcaption></figure>\n')
    md = re.sub(r'\{\{ph:([\w]+)\|([^}]+)\}\}', phf, md)
    def ptf(m):  # 人物頭像
        p = PHI.get('pt_' + m.group(1))
        if not p: return ''
        PH_USED.add(p['src'])
        return ('\n<figure class="pt"><img loading="lazy" src="' + p['src'] + '" alt="" data-credit="' + html.escape(p['credit']) + '" data-page="' + p['page']
                + '"><figcaption><a href="' + p['page'] + '" target="_blank" rel="noopener">照片：' + html.escape(p['credit']) + '</a></figcaption></figure>\n')
    md = re.sub(r'\{\{pt:([\w]+)\}\}', ptf, md)
    md = md.replace('</details>', '\n</details>')
    def blob(m):
        bid = m.group(2)
        out = local[bid][1]
        used.append({'src': f'{out}', 'cap': m.group(1), 'ratio': 1.4})
        return f'\n<figure class="wide"><img loading="lazy" src="{out}" alt="{html.escape(m.group(1))}"><figcaption>{html.escape(m.group(1))}</figcaption></figure>\n'
    md = re.sub(r'!\[([^\]]*)\]\(blob/([0-9a-f-]+)\)', blob, md)
    GI = json.load(open(f'{HERE}/gods_img.json'))
    md = re.sub(r'\{\{img:(\w+)\}\}', lambda m: f'<img class="god" loading="lazy" src="{GI[m.group(1)]}" alt="">', md)
    md = re.sub(r'\{\{say:([^}]+)\}\}', lambda m: f'<button class="say" data-ar="{html.escape(m.group(1), quote=True)}" aria-label="播放發音">🔊</button>', md)
    md = md.replace('〔DIAGRAM〕', '')
    h = markdown.markdown(md, extensions=['md_in_html', 'tables', 'sane_lists'])
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    h = h.replace('>Google 地圖</a>', ' class="gmap">Google 地圖</a>')
    return h, used


# ---------------------------------------------------------------- weather data
# January averages 2016–2025 from Open-Meteo historical (ERA5) data, computed per location.
CLIMATE = {
 'cairo':    dict(n='開羅・吉薩', lat=30.04, lon=31.24, hi=19.8, lo=8.9, am=9.6, pm=19.5, ev=13.5, cold=6.2, warm=23.2, rain=1.3,
                 tip='白天穿短袖加薄外套，早晚要長袖加外套。金字塔區風大、沙多，帶頭巾或口罩。'),
 'bahariya': dict(n='巴哈里亞綠洲', lat=28.35, lon=28.87, hi=18.5, lo=7.0, am=7.6, pm=18.2, ev=12.8, cold=3.9, warm=21.8, rain=0.4,
                 tip='中午吃飯換車的地方，白天舒服，太陽很曬。'),
 'white':    dict(n='黑白沙漠（過夜）', lat=27.30, lon=28.10, hi=18.4, lo=6.3, am=7.3, pm=17.5, ev=12.9, cold=3.2, warm=21.3, rain=0.4,
                 tip='這是網格平均，沙漠紮營地實際常降到 0–5°C，日出前最冷。帶羽絨外套、毛帽、睡袋內套，晚上看星星要裹毯子。'),
 'aswan':    dict(n='亞斯文', lat=24.09, lon=32.90, hi=22.7, lo=9.0, am=9.4, pm=22.2, ev=16.8, cold=5.5, warm=27.3, rain=0.1,
                 tip='整趟最暖的地方之一，中午可以穿短袖；搭風帆船時河上有風，帶件外套。'),
 'abusimbel':dict(n='阿布辛貝', lat=22.40, lon=31.45, hi=22.2, lo=8.9, am=9.4, pm=21.7, ev=16.1, cold=5.6, warm=27.0, rain=0.1,
                 tip='凌晨 4 點出發時大約 9–10°C，車上和神廟前的清晨都冷，穿外套；中午回程就熱了。'),
 'luxor':    dict(n='盧克索', lat=25.70, lon=32.64, hi=22.3, lo=9.0, am=9.9, pm=22.0, ev=15.0, cold=5.3, warm=26.7, rain=0.3,
                 tip='熱氣球清晨起飛時大約 8–10°C，穿外套；帝王谷中午曬，帶帽子和水。'),
 'hurghada': dict(n='洪加達', lat=27.26, lon=33.81, hi=20.9, lo=13.5, am=13.9, pm=20.6, ev=16.7, cold=10.8, warm=23.7, rain=0.4,
                 tip='紅海邊溫和，但常有大風，晚上海邊有點涼。'),
 'dahab':    dict(n='達哈布', lat=28.49, lon=34.51, hi=20.4, lo=13.0, am=13.5, pm=20.2, ev=16.9, cold=10.0, warm=23.6, rain=1.5,
                 tip='海水約 22–23°C，潛水建議 5mm 防寒衣（AOW 多潛幾支會冷）；上岸風大，帶防風外套。'),
 'sinai':    dict(n='西奈山頂（約 2,285 公尺）', lat=28.539, lon=33.975, hi=7.6, lo=-2.4, am=-1.3, pm=7.4, ev=1.2, cold=-7.9, warm=12.8, rain=1.4,
                 tip='整趟最冷！看日出時約 -1°C 上下，加上風會更冷。羽絨外套、毛帽、手套、暖暖包都要帶；山頂也能租毯子。'),
 'sharm':    dict(n='沙姆沙伊赫', lat=27.97, lon=34.36, hi=21.8, lo=11.9, am=12.6, pm=21.6, ev=16.2, cold=8.5, warm=25.5, rain=0.5,
                 tip='白天溫和，晚上要一件外套。'),
}
# January averages for every hour 0–23, same years, same source: shown until the forecast reaches a date
HOURS = {
 'cairo': [11.5, 11.1, 10.9, 10.6, 10.2, 9.9, 9.6, 9.4, 10.9, 13.4, 15.7, 17.4, 18.6, 19.4, 19.5, 19.6, 19.1, 17.5, 15.8, 15, 14.2, 13.5, 12.7, 12.1],
 'bahariya': [10.5, 9.9, 9.5, 9, 8.5, 8, 7.6, 7.2, 8.1, 10.3, 12.9, 15, 16.6, 17.6, 18.2, 18.4, 18.1, 17.2, 15.6, 14.6, 13.7, 12.8, 12, 11.3],
 'white': [10.5, 9.8, 9.4, 8.8, 8.2, 7.7, 7.3, 6.8, 7, 8.6, 10.7, 12.7, 14.7, 16.2, 17.5, 18.2, 18.2, 17.3, 15.7, 14.7, 13.8, 12.9, 12.1, 11.3],
 'aswan': [13.8, 12.9, 12.3, 11.5, 10.7, 10, 9.4, 9.2, 11.2, 13.8, 16.3, 18.4, 20.1, 21.3, 22.2, 22.7, 22.5, 21.5, 19.9, 18.8, 17.8, 16.8, 15.8, 14.7],
 'abusimbel': [13.4, 12.6, 12, 11.2, 10.6, 10, 9.4, 9.1, 11.1, 13.9, 16.3, 18.1, 19.6, 20.7, 21.7, 22.1, 22, 21.1, 19.3, 18.1, 17, 16.1, 15.1, 14.2],
 'luxor': [12.7, 12.1, 11.8, 11.2, 10.8, 10.3, 9.9, 9.7, 11.8, 14.6, 16.9, 18.8, 20.3, 21.4, 22, 22.2, 21.7, 19.9, 17.8, 16.7, 15.7, 15, 14.2, 13.4],
 'hurghada': [15.3, 15, 15, 14.7, 14.4, 14.1, 13.9, 13.8, 15.3, 17, 18.4, 19.4, 20.1, 20.6, 20.6, 20.7, 20.3, 19.5, 18.7, 18.1, 17.3, 16.7, 16.1, 15.7],
 'dahab': [15.4, 14.9, 14.7, 14.5, 14.1, 13.7, 13.5, 13.6, 15.6, 17.5, 18.6, 19.4, 19.8, 20, 20.2, 20.1, 19.8, 19.2, 18.7, 18.1, 17.5, 16.9, 16.4, 15.8],
 'sinai': [-0.1, -0.5, -0.5, -0.9, -1.2, -1.3, -1.3, -1.4, 0.7, 3.5, 5.2, 6.3, 7, 7.3, 7.4, 7.1, 6.3, 4.9, 3.7, 2.7, 1.9, 1.2, 0.7, 0.2],
 'sharm': [14.4, 13.9, 13.7, 13.5, 13.2, 12.9, 12.6, 12.5, 15.1, 18, 19.3, 20.2, 21, 21.4, 21.6, 21.5, 20.9, 19.9, 18.8, 17.9, 17, 16.2, 15.6, 15],
}
DAYLOC = {'2027-01-04': None, '2027-01-05': 'cairo', '2027-01-06': 'cairo', '2027-01-07': 'white', '2027-01-08': 'white',
          '2027-01-09': 'cairo', '2027-01-10': 'abusimbel', '2027-01-11': 'luxor', '2027-01-12': 'luxor', '2027-01-13': 'hurghada',
          '2027-01-14': 'dahab', '2027-01-15': 'sinai', '2027-01-16': 'dahab', '2027-01-17': 'dahab', '2027-01-18': 'dahab',
          '2027-01-19': 'sharm', '2027-01-20': 'cairo', '2027-01-21': 'cairo', '2027-01-22': None}
WHEN = {'cairo': '1/5–1/6、1/9、1/20–1/21', 'bahariya': '1/7 中午', 'white': '1/7 晚上–1/8', 'aswan': '1/9 晚上–1/11',
        'abusimbel': '1/10', 'luxor': '1/11–1/12', 'hurghada': '1/13', 'dahab': '1/14–1/19', 'sinai': '1/15 夜爬–1/16 日出',
        'sharm': '1/19'}
PAGE_LOC = {'d0113': ['luxor', 'hurghada'], 'd0114': ['hurghada', 'dahab'], 'd0115': ['dahab', 'sinai'], 'd0118': ['dahab', 'sharm'], 'd0121': ['cairo'], 'd0110': ['abusimbel', 'aswan'], 'd0111': ['aswan', 'luxor'], 'd0112': ['luxor'], 'd0104': ['cairo'], 'd0105': ['cairo'], 'd0106': ['cairo'], 'd0107': ['white'], 'd0109': ['cairo', 'aswan'], 'd0120': ['cairo']}
PAGE_DATES = {'d0113': ['2027-01-13'], 'd0114': ['2027-01-14'], 'd0115': ['2027-01-15', '2027-01-16'], 'd0118': ['2027-01-17', '2027-01-18', '2027-01-19'], 'd0121': ['2027-01-21'], 'd0110': ['2027-01-10'], 'd0111': ['2027-01-11'], 'd0112': ['2027-01-12'], 'd0104': ['2027-01-05'], 'd0105': ['2027-01-05'], 'd0106': ['2027-01-06'], 'd0107': ['2027-01-07', '2027-01-08'],
              'd0109': ['2027-01-09'], 'd0120': ['2027-01-20']}
# dates shown per place on the weather page, and where a day page needs fewer dates than PAGE_DATES
def _jan(*d): return [f'2027-01-{x:02d}' for x in d]
LOC_DATES = {'cairo': _jan(5, 6, 9, 20, 21), 'bahariya': _jan(7), 'white': _jan(7, 8), 'aswan': _jan(9, 10, 11), 'abusimbel': _jan(10),
             'luxor': _jan(11, 12), 'hurghada': _jan(13, 14), 'dahab': _jan(14, 15, 16, 17, 18, 19), 'sinai': _jan(15, 16), 'sharm': _jan(19)}
PAGE_LOC_DATES = {('d0118', 'sharm'): _jan(19)}
WX_JS = 'window.WX=' + json.dumps({'climate': {k: dict(n=c['n'], lat=c['lat'], lon=c['lon'], hi=c['hi'], lo=c['lo'], h=HOURS[k]) for k, c in CLIMATE.items()}}, ensure_ascii=False, separators=(',', ':')) + ';'
def wx_set(d): return html.escape(json.dumps(d, separators=(',', ':')))

# a page always asks for the script and styles it was built with, never an older copy the phone still holds
FILE_V = {f: hashlib.md5(open(f'{HERE}/{f}', 'rb').read()).hexdigest()[:8] for f in ('style.css', 'app.js')}

# ---------------------------------------------------------------- icons (inline SVG sprite)
ICONS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
<symbol id="i-pyr" viewBox="0 0 24 24"><path d="M12 3 22 20H2Z"/><path d="M12 3l3.5 17"/><path d="M5.5 14h13M8.5 9h7"/></symbol>
<symbol id="i-tomb" viewBox="0 0 24 24"><path d="M2 20 8 8l4-4.5L16 8l6 12Z"/><path d="M8.5 20v-8h7v8M10.7 20v-5.6h2.6V20M7.5 12h9"/></symbol>
<symbol id="i-crown" viewBox="0 0 24 24"><path d="M3 8l4.5 4L12 4l4.5 8L21 8l-2 11H5Z"/><path d="M5.5 16h13"/></symbol>
<symbol id="i-ankh" viewBox="0 0 24 24"><path d="M12 11.5C9.6 10.3 8 8.6 8 6.3 8 4 9.7 2 12 2s4 2 4 4.3c0 2.3-1.6 4-4 5.2Z"/><path d="M12 11.5V22M6 13h12"/></symbol>
<symbol id="i-eye" viewBox="0 0 24 24"><path d="M2 10.5C5 7 8.6 5.5 12 5.5S19 7 22 10.5c-3 2.6-6.6 4-10 4s-7-1.4-10-4Z"/><circle cx="12" cy="10" r="2.6"/><path d="M3.5 6.5C6.3 4.4 9 3.6 12 3.6s5.9.8 8.5 2.9"/><path d="M10.2 14.3v3.6c0 1.7-1.3 2.7-2.8 2.4"/><path d="M14.2 14l4.3 6.2c.4.6 1.4.4 1.5-.3"/></symbol>
<symbol id="i-scarab" viewBox="0 0 24 24"><circle cx="12" cy="3.6" r="1.8"/><path d="M12 7c-2.9 0-4.8 2.6-4.8 6.6S9.2 21 12 21s4.8-3.4 4.8-7.4S14.9 7 12 7Z"/><path d="M12 10.5V21M7.4 11 3.5 9M16.6 11l3.9-2M7.2 15l-3.8.8M16.8 15l3.8.8M8.4 18.8l-2.8 2.4M15.6 18.8l2.8 2.4"/></symbol>
<symbol id="i-sun" viewBox="0 0 24 24"><circle cx="12" cy="10" r="3.4"/><path d="M8.6 10C6.2 7.8 3.7 7.3 1 7.8c2 1.7 4.2 2.8 7.4 3.2M15.4 10c2.4-2.2 4.9-2.7 7.6-2.2-2 1.7-4.2 2.8-7.4 3.2M2.5 11.6c2 1.2 4.2 1.7 6.6 1.1M21.5 11.6c-2 1.2-4.2 1.7-6.6 1.1M12 13.4v6M10 19.4h4"/></symbol>
<symbol id="i-lotus" viewBox="0 0 24 24"><path d="M12 3.5c-2.2 3.2-2.2 7.3 0 10.5 2.2-3.2 2.2-7.3 0-10.5Z"/><path d="M12 14c-3.3-.8-6.4-3.6-7.4-8 3.1.1 5.8 2 7 5M12 14c3.3-.8 6.4-3.6 7.4-8-3.1.1-5.8 2-7 5"/><path d="M3.5 15.5c3.4 3.2 13.6 3.2 17 0"/></symbol>
<symbol id="i-dawn" viewBox="0 0 24 24"><path d="M5 17a7 7 0 0 1 14 0"/><path d="M2 20h20M12 4v3M4.2 9.2l2.1 2.1M19.8 9.2l-2.1 2.1"/></symbol>
<symbol id="i-noon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></symbol>
<symbol id="i-moon" viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5Z"/><path d="M17 3.5l.6 1.4 1.4.6-1.4.6L17 7.5l-.6-1.4-1.4-.6 1.4-.6Z"/></symbol>
<symbol id="i-cloud" viewBox="0 0 24 24"><path d="M7 18.5a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.3 1.6A3.8 3.8 0 0 1 17.5 18.5Z"/></symbol>
<symbol id="i-rain" viewBox="0 0 24 24"><path d="M7 15a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.3 1.6A3.8 3.8 0 0 1 17.5 15Z"/><path d="M8 18l-1 3M12 18l-1 3M16 18l-1 3"/></symbol>
<symbol id="i-pcd" viewBox="0 0 24 24"><path d="M5.4 12.2A4 4 0 1 1 12.9 8.6"/><path d="M9 2.2v1.6M3.3 4.6l1.1 1.1M1.4 10.2H3M14.7 4.6l-1.1 1.1"/><path d="M9.3 20a3.7 3.7 0 0 1-.4-7.4 5 5 0 0 1 9.4 1.3A3.1 3.1 0 0 1 18 20Z"/></symbol>
<symbol id="i-pcn" viewBox="0 0 24 24"><path d="M5.6 12.6A5 5 0 0 1 8.3 3a4.6 4.6 0 0 0 5.2 5.6"/><path d="M9.3 20a3.7 3.7 0 0 1-.4-7.4 5 5 0 0 1 9.4 1.3A3.1 3.1 0 0 1 18 20Z"/></symbol>
<symbol id="i-fog" viewBox="0 0 24 24"><path d="M7 14a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.3 1.6A3.8 3.8 0 0 1 17.5 14Z"/><path d="M4 17.5h16M7 21h10"/></symbol>
<symbol id="i-snow" viewBox="0 0 24 24"><path d="M7 14a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.3 1.6A3.8 3.8 0 0 1 17.5 14Z"/><path d="M8.5 17.2v4M6.8 18.2l3.4 2M10.2 18.2l-3.4 2M15.5 17.2v4M13.8 18.2l3.4 2M17.2 18.2l-3.4 2"/></symbol>
<symbol id="i-storm" viewBox="0 0 24 24"><path d="M7 14a4.5 4.5 0 0 1-.5-9 6 6 0 0 1 11.3 1.6A3.8 3.8 0 0 1 17.5 14Z"/><path d="M12.8 12.5 10 17h4l-2.6 4.5"/></symbol>
<symbol id="i-plane" viewBox="0 0 24 24"><path d="M10.5 21l1.8-.6 1.2-6.9 6.2-2.2c1.3-.5 1.3-2.3 0-2.6l-6.2-1.1L12.3 1.6 10.5 1l.4 6.2-5 2-2.3-2.1L2 7.4l1.6 3.6L2 14.6l1.6.3 2.3-2.1 5 2Z"/></symbol>
<symbol id="i-cross" viewBox="0 0 24 24"><path d="M12 2v20M6 8h12"/></symbol>
<symbol id="i-wind" viewBox="0 0 24 24"><path d="M3 8h11a3 3 0 1 0-3-3M3 12h16a3 3 0 1 1-3 3M3 16h7"/></symbol>
<symbol id="i-ticket" viewBox="0 0 24 24"><path d="M3 7.5h18v3a1.8 1.8 0 0 0 0 3.6v3H3v-3a1.8 1.8 0 0 0 0-3.6Z"/><path d="M15 7.5v9.6" stroke-dasharray="1.6 1.6"/></symbol>
<symbol id="i-star" viewBox="0 0 24 24"><path d="M12 2.8l2.8 6 6.4.6-4.8 4.3 1.4 6.4L12 16.8l-5.8 3.3 1.4-6.4L2.8 9.4l6.4-.6Z"/></symbol>
<symbol id="i-trophy" viewBox="0 0 24 24"><path d="M7 3.5h10v5a5 5 0 0 1-10 0Z"/><path d="M7 5.5H3.8c0 3 1.4 4.6 3.6 4.9M17 5.5h3.2c0 3-1.4 4.6-3.6 4.9M12 13.5V18M8 20.5h8M9.5 18h5"/></symbol>
<symbol id="i-warn" viewBox="0 0 24 24"><path d="M12 3.5 22 20.5H2Z"/><path d="M12 10v4.5M12 17.4v.2"/></symbol>
<symbol id="i-bus" viewBox="0 0 24 24"><rect x="4" y="3.5" width="16" height="14" rx="2.5"/><path d="M4 11h16M7.5 17.5V20M16.5 17.5V20M8 14.3h.1M16 14.3h.1"/></symbol>
<symbol id="i-camera" viewBox="0 0 24 24"><path d="M3 8.5h4l1.6-2.5h6.8L17 8.5h4V19H3Z"/><circle cx="12" cy="13.3" r="3.4"/></symbol>
<symbol id="i-bed" viewBox="0 0 24 24"><path d="M2.5 19V6M2.5 15h19v4M21.5 15v-3.5a3 3 0 0 0-3-3H11V15"/><circle cx="6.8" cy="11.3" r="2"/></symbol>
<symbol id="i-heart" viewBox="0 0 24 24"><path d="M12 20.5C5.5 16 3 12.6 3 9a4.6 4.6 0 0 1 9-1.5A4.6 4.6 0 0 1 21 9c0 3.6-2.5 7-9 11.5Z"/></symbol>
<symbol id="i-coin" viewBox="0 0 24 24"><ellipse cx="9.5" cy="8" rx="6" ry="3"/><path d="M3.5 8v4c0 1.7 2.7 3 6 3s6-1.3 6-3V8"/><path d="M8.5 15.5v3c0 1.7 2.7 3 6 3s6-1.3 6-3v-4c0-1.6-2.4-2.9-5.5-3"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 6.5V12l3.5 2.2"/></symbol>
<symbol id="i-chat" viewBox="0 0 24 24"><path d="M4 5h16v11H10l-4.5 3.5V16H4Z"/><path d="M8 9.3h8M8 12.3h5"/></symbol>
<symbol id="i-bag" viewBox="0 0 24 24"><path d="M5 8h14l-1 13H6Z"/><path d="M9 10V6.5a3 3 0 0 1 6 0V10"/></symbol>
<symbol id="i-fork" viewBox="0 0 24 24"><path d="M7 2.5v6.5a2.5 2.5 0 0 0 5 0V2.5M9.5 2.5V21.5"/><path d="M17.5 21.5V2.5c-2.3 1-3.5 3.5-3.5 7v3.5h3.5"/></symbol>
<symbol id="i-info" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5.5M12 7.6v.2"/></symbol>
<symbol id="i-shirt" viewBox="0 0 24 24"><path d="M8.5 3.5 3 6.5l2 4.5 2.5-1.2V20.5h9V9.8L19 11l2-4.5-5.5-3a3.5 3.5 0 0 1-7 0Z"/></symbol>
</defs></svg>'''

def ic(name, cls='ic'):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{name}"/></svg>'


EMO = {'🎟️': 'ticket', '🎟': 'ticket', '✝️': 'cross', '✝': 'cross', '🏆': 'trophy', '⚠️': 'warn', '⚠': 'warn', '🚌': 'bus', '📷': 'camera', '⭐': 'star', '☀️': 'noon', '☀': 'noon'}
_EMO_RE = re.compile('|'.join(sorted(map(re.escape, EMO), key=len, reverse=True)))
def emo_icons(h):
    parts = re.split(r'(<[^>]+>)', h)
    for i in range(0, len(parts), 2):
        parts[i] = _EMO_RE.sub(lambda m: ic(EMO[m.group(0)], 'ic emo emo-' + EMO[m.group(0)]), parts[i])
    return ''.join(parts)

def divider():
    return f'<div class="div">{ic("eye")}</div>'

# ---------------------------------------------------------------- page shell
NAV = [('index', '首頁'), ('flights', '機票與航班'), ('weather', '天氣')] + [(p[0], p[2]) for p in PAGES if p[0] != 'valley']   # 帝王谷導覽只從 1/12 和景點導覽進去
NAV_IC = {'index': 'pyr', 'flights': 'plane', 'weather': 'noon', 'mind': 'heart', 'valley': 'tomb', 'hotels': 'bed', 'budget': 'coin', 'tips': 'info', 'souvenirs': 'bag', 'arabic': 'chat', 'glance': 'pyr', 'hiero': 'eye', 'symbols': 'ankh', 'gods': 'sun', 'timeline': 'clock', 'people': 'crown', 'guide': 'scarab', 'food': 'fork'}
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700&family=Noto+Sans+Egyptian+Hieroglyphs&family=Noto+Serif+TC:wght@600;900&display=swap">')

def shell(pid, title, body, extra_head=''):
    items = ''.join(f'<a href="{k}.html" class="{"on" if k==pid else ""}">{ic(NAV_IC.get(k, "ankh"))}<span>{html.escape(lbl)}</span></a>' for k, lbl in NAV)
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{"噗嚨共勇闖埃及" if pid == "index" else html.escape(title) + "｜噗嚨共勇闖埃及"}</title>
<meta name="robots" content="noindex,nofollow">
<meta name="theme-color" content="#0b0d18">
<link rel="manifest" href="manifest.webmanifest">
<link rel="icon" href="icon.png?v=3"><link rel="apple-touch-icon" href="icon.png?v=3">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
{FONTS}
<link rel="stylesheet" href="style.css?v={FILE_V["style.css"]}">
{extra_head}</head><body data-page="{pid}">
{ICONS}
<header class="bar"><a class="home" href="{"index.html" if pid == "index" else "index.html#from-" + pid}" aria-label="回首頁">{ic("pyr")}<span>首頁</span></a><span class="bar-t">{"" if pid == "index" else html.escape(title)}</span>
<button class="search-btn" aria-label="搜尋" onclick="openSearch()"><svg class="ic" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg></button>
<button class="menu-btn" aria-label="所有頁面" onclick="document.body.classList.toggle('drawer-open')"><i></i><i></i><i></i></button></header>
<nav class="drawer" onclick="if(event.target.closest('a')||event.target===this)document.body.classList.remove('drawer-open')"><div class="drawer-in"><p class="drawer-h">{ic("eye")} 跳到…</p>{items}</div></nav>
{body}
<div id="srch" class="srch" hidden><div class="srch-in"><div class="srch-bar"><svg class="ic" viewBox="0 0 24 24"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg><input id="srch-q" type="search" placeholder="搜尋：例如 小費、聖甲蟲、廁所、駱駝" autocomplete="off" enterkeyhint="search"><button class="srch-x" onclick="closeSearch()" aria-label="關閉">取消</button></div><div id="srch-r" class="srch-r"></div></div></div>
<div id="lb" class="lb" hidden><button class="lb-x" aria-label="關閉">✕</button><button class="lb-p" aria-label="上一張">‹</button><button class="lb-n" aria-label="下一張">›</button><figure><img alt=""><figcaption></figcaption></figure></div>
{'' if pid == 'index' else '<button class="backbtn" type="button" aria-label="回上一頁" onclick="if(history.length>1&&document.referrer.indexOf(location.host)>-1)history.back();else location.href=\'index.html\'"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg><span>上一頁</span></button>'}
<script>{WX_JS}</script>
<script src="app.js?v={FILE_V["app.js"]}"></script>
</body></html>'''

LEAF = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">'
        '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>\n')

def sec(title, icon='ankh'):
    return f'<h2 class="sec">{ic(icon)}<span>{html.escape(title)}</span></h2>'

def wx_strip(pid):
    locs = PAGE_LOC.get(pid)
    if not locs:
        return ''
    days = {k: PAGE_LOC_DATES.get((pid, k), PAGE_DATES[pid]) for k in locs}
    return (f'<section class="wxbox">{sec("天氣", "sun")}<div class="wx-mini" data-set="{wx_set(days)}"><div class="wx-hrs"></div></div>'
            f'<p class="hint"><span class="wx-upd"></span><a href="weather.html">看每個地方的天氣與穿著 ›</a></p></section>')

exec(open(f'{HERE}/flights_part.py', encoding='utf-8').read())
exec(open(f'{HERE}/special_pages.py', encoding='utf-8').read())
import urllib.parse
exec(open(f'{HERE}/stay_part.py', encoding='utf-8').read())

all_photos = []
for i, (pid, src, label, hero) in enumerate(PAGES):
    md = open(f'{SRC}/{src}.md', encoding='utf-8').read()
    m = re.match(r'# (.+)\n', md)
    title = m.group(1) if m else label
    md = md[m.end():] if m else md
    if pid == 'd0104':
        md = ('## 時間表\n\n1/4（一）晚上從桃園出發，阿布達比轉機，1/5（二）清晨 04:50 落地開羅，當天直接包車跑薩卡拉與達舒爾，晚上住吉薩金字塔區。\n\n'
              '- **1/4 18:40｜桃園 T2 起飛（EY 899）**：飛 9 小時 50 分\n'
              '- **1/5 00:30｜抵達阿布達比 Zayed 國際機場 T-A**：轉機約 2 小時 15 分\n'
              '- **1/5 02:45｜阿布達比起飛（EY 711）**：飛 4 小時 5 分\n'
              '- **1/5 04:50｜抵達開羅國際機場 T2**：落地簽、SIM 卡、換錢\n'
              '- **1/5 約 07:30｜導遊接機，直奔薩卡拉**：行程接 1/5\n\n## 航班資料\n\n' + md)
    body_html, used = convert(md, pid)
    if pid == 'symbols':
        body_html = render_symbols(md)
    elif pid == 'glance':
        import sys as _sys; _sys.path.insert(0, HERE)
        import glance_part
        body_html = glance_part.render()
    elif pid == 'hiero':
        import sys as _sys; _sys.path.insert(0, HERE)
        import hiero_part
        body_html = hiero_part.render()
    elif pid == 'gods':
        body_html = render_gods(md)
    body_html = re.sub(r'<h2>', '<h2>' + ic('lotus', 'ic h2ic'), body_html)
    body_html = emo_icons(body_html)
    body_html = add_ids(body_html)
    wall = used + EXTRA_WALL.get(pid, [])
    seen, wall2 = set(), []
    for p in wall:
        if p['src'] not in seen:
            seen.add(p['src']); wall2.append(p)
    all_photos += [p['src'] for p in wall2]
    is_day = pid.startswith('d')
    bg = f' style="background-image:url(\'{hero["src"]}\')"' if hero else ''
    kicker = 'DAY · ' + label.split(' ')[0] if is_day else 'GUIDE'
    hero_html = (f'<div class="hero{"" if hero else " plain"}"{bg}><div class="hero-in">'
                 f'<p class="kicker">{ic("sun")}{html.escape(kicker)}</p><h1>{html.escape(title)}</h1></div></div>')
    map_html = ''
    if False and pid in MAPS:
        pts = [{'n': P[k][0], 'lat': P[k][1], 'lon': P[k][2], 'g': P[k][3]} for k in MAPS[pid]]
        map_html = ('<section class="mapbox">' + sec('地圖', 'pyr') + '<div class="map" data-pts=\''
                    + html.escape(json.dumps(pts, ensure_ascii=False), quote=True)
                    + '\'></div><ol class="maplist">'
                    + ''.join(f'<li><a href="{p["g"]}" target="_blank" rel="noopener">{html.escape(p["n"])}</a></li>' for p in pts)
                    + '</ol><p class="hint">號碼是建議順序；點名稱或地圖上的點，直接開 Google 地圖。</p></section>')
    wall_html = ''
    if wall2 and is_day:
        wall_html = '<section class="wall">' + sec('照片牆', 'eye') + gallery(wall2) + '</section>'
    prev_ = PAGES[i - 1] if i > 0 else None
    next_ = PAGES[i + 1] if i + 1 < len(PAGES) else None
    pager = '<nav class="pager">'
    pager += (f'<a href="{prev_[0]}.html" class="prev"><small>上一頁</small>{html.escape(prev_[2])}</a>' if prev_ else '<a href="index.html" class="prev"><small>上一頁</small>首頁</a>')
    pager += (f'<a href="{next_[0]}.html" class="next"><small>下一頁</small>{html.escape(next_[2])}</a>' if next_ else '<a href="index.html" class="next"><small>回到</small>首頁</a>')
    pager += '</nav>'
    credits = [p for p in wall2 if p.get('credit')]
    cred_html = ''
    if credits:
        cred_html = ('<details class="credits"><summary>照片來源</summary><ul>' +
                     ''.join(f'<li>{html.escape(p.get("cap",""))}：<a href="{p["page"]}" target="_blank" rel="noopener">{html.escape(p["credit"])}</a>（Wikimedia Commons）</li>' for p in credits)
                     + '</ul></details>')
    fl_html = ''
    if pid == 'd0120':
        fl_html = '<section>' + sec('航班', 'plane') + ''.join(flight_card(f) for f in FL_BY_DATE['2027-01-20']) + '</section>'
    body = (hero_html + '<main class="wrap">' + fl_html + wx_strip(pid) + map_html + '<article class="content">' + body_html + '</article>'
            + stay_box(pid) + wall_html + divider() + pager + cred_html + '</main>')
    open(f'{OUT}/{pid}.html', 'w', encoding='utf-8').write(
        shell(pid, label, body, ''))

# ---------------------------------------------------------------- weather page
order = ['cairo', 'bahariya', 'white', 'aswan', 'abusimbel', 'luxor', 'hurghada', 'dahab', 'sinai', 'sharm']
wcards = ''
for k in order:
    c = CLIMATE[k]
    wcards += f'''<article class="wx" id="{k}" data-set="{wx_set({k: LOC_DATES[k]})}" data-t="{html.escape(c["n"])} 天氣">
<header><div><h3>{html.escape(c["n"])}</h3><p class="wx-when">{WHEN[k]}</p></div><div class="wx-big"><b>{c["hi"]:.0f}°</b><span>{c["lo"]:.0f}°</span></div></header>
<div class="wx-hrs"></div>
<p class="wx-extra">一月平均 <b>{c["hi"]:.0f}° / {c["lo"]:.0f}°</b>；比較冷的夜晚會到 <b>{c["cold"]:.0f}°C</b>，比較熱的白天到 <b>{c["warm"]:.0f}°C</b>，平均下雨 {c["rain"]:.1f} 天。</p>
<p class="wx-tip">{ic("scarab")}<span>{html.escape(c["tip"])}</span></p>
</article>'''
weather_body = f'''<div class="hero plain sunbg"><div class="hero-in"><p class="kicker">{ic("sun")}WEATHER</p><h1>天氣與穿著</h1></div></div>
<main class="wrap">
<section class="wx-intro"><p>每個地方在你們去的那幾天，<b>一整天每個小時</b>的天氣。打開網頁會自動更新；還沒有預報的日期先顯示一月平均。</p>
<p class="hint"><span class="wx-upd"></span></p></section>
<div class="wx-legend"><span class="lg-bar"><i></i>冷 → 熱</span><span><u>40%</u>降雨機率</span></div>
{wcards}
<p class="hint">資料來源：Open-Meteo（ERA5 歷史資料與預報）。平均值是大範圍網格算出來的，沙漠、山頂的實際溫度常常更冷，尤其是日出前。</p>
{divider()}
<nav class="pager"><a href="index.html" class="prev"><small>回到</small>首頁</a><a href="d0104.html" class="next"><small>下一頁</small>1/4 出發</a></nav>
</main>'''
open(f'{OUT}/weather.html', 'w', encoding='utf-8').write(shell('weather', '天氣', weather_body))

flights_page()

# ---------------------------------------------------------------- index
exec(open(f'{HERE}/ovmap_part.py', encoding='utf-8').read())
rows = ''
for d, wd, t, sleep, page in DAYS:
    mo, dd = int(d[5:7]), int(d[8:10])
    loc = DAYLOC.get(d)
    wxc = ''
    if loc:
        c = CLIMATE[loc]
        wxc = f'<span class="dc-wx" data-loc="{loc}" data-date="{d}">{c["hi"]:.0f}° / {c["lo"]:.0f}°</span>'
    inner = (f'<div class="dc-date"><b>{mo}/{dd}</b><i>週{wd}</i></div><div class="dc-body"><b>{html.escape(t)}</b>'
             + '<span class="dc-meta">' + (f'住：{html.escape(sleep)}' if sleep else '') + wxc + '</span>'
             + ''.join('<span class="dc-fl">' + ic('plane') + html.escape(f['no'] + '　' + f['fr'][0] + ' ' + f['fr'][3] + ' → ' + f['to'][0] + ' ' + f['to'][3]) + '</span>' for f in FL_BY_DATE.get(d, []))
             + '</div>')
    if page:
        rows += f'<a class="dc has" href="{page}.html" data-pid="{page}" data-date="{d}">{inner}<em>›</em></a>'
    else:
        rows += f'<div class="dc" data-date="{d}">{inner}<em class="soon">整理中</em></div>'
gicons = {'mind': 'heart', 'valley': 'tomb', 'hotels': 'bed', 'budget': 'coin', 'tips': 'info', 'souvenirs': 'bag', 'arabic': 'chat', 'glance': 'pyr', 'hiero': 'eye', 'symbols': 'ankh', 'gods': 'sun', 'timeline': 'clock', 'people': 'crown', 'guide': 'scarab', 'food': 'fork'}
guides = f'<a class="guide" href="mind.html" data-pid="mind">{ic("heart")}<span>埃及旅遊應有的心態</span></a><a class="guide" href="flights.html">{ic("plane")}<span>機票與航班</span></a><a class="guide" href="weather.html">{ic("noon")}<span>天氣與穿著</span></a>' + ''.join(
    f'<a class="guide" href="{p[0]}.html" data-pid="{p[0]}">{ic(gicons[p[0]])}<span>{html.escape(p[2])}</span></a>' for p in PAGES if not p[0].startswith('d') and p[0] not in ('valley', 'mind'))
days_js = json.dumps([{'d': d, 'wd': wd, 't': t, 'p': page} for d, wd, t, sleep, page in DAYS], ensure_ascii=False)
hero = W['giza'][0]
import hashlib as _hh
HERO_V = _hh.md5(open(f'{HERE}/hero.jpg','rb').read()).hexdigest()[:8]
shutil.copy(f'{HERE}/hero.jpg', f'{OUT}/hero.jpg')
index_body = f'''<div class="hero tall home" style="background-image:url('hero.jpg?v={HERO_V}')"><div class="hero-in">
{ic("sun", "ic crest")}
<p class="kicker">EGYPT · MMXXVII</p><h1>噗嚨共<br>勇闖埃及</h1>
<p class="sub">2027 年 1 月 4 日 – 1 月 22 日</p></div></div>
<main class="wrap">
<section id="now" class="now"></section>
{OV_HTML.replace('{ROWS_PLACEHOLDER}', rows)}
<details class="days-fold"><summary>{sec("19 天完整行程", "pyr")}<span class="fold-ic">展開 ▾</span></summary>
<div class="days">{rows}</div>
</details>
{sec("出發前看", "scarab")}
<div class="cash2"><a class="cashcard" href="tips.html#cash">{ic("coin")}<b>每人帶 1,300 美金</b><span>怎麼換、怎麼分信封</span></a><a class="cashcard" href="tips.html#clothes">{ic("shirt")}<b>衣物清單</b><span>20°C 到西奈山頂零下</span></a></div>
<div class="guides">{guides}</div>
{divider()}
<section class="offline">{sec("沒網路也能看", "lotus")}
<p>第一次打開網站後，頁面會自動存在手機裡。到沙漠或飛機上前，按下面的按鈕把所有頁面和照片存好。網站更新後再按一次，會先下載最新版，全部成功後才刪掉舊的。</p>
<p>iPhone 用 Safari「分享 → 加入主畫面」，之後都從主畫面的圖示打開，<b>也在那裡按這個按鈕</b>，因為 Safari 和主畫面是分開存的。</p>
<button id="saveAll" class="btn">{ic("ankh")}更新並存到手機</button><p id="saveMsg" class="hint"></p>
<p class="hint">地圖底圖只會存你看過的範圍，出發前把每一天的地圖都打開看一下就好。天氣預報會記住最後一次抓到的內容。</p></section>
<p class="foot">照片：自己的資料夾、Wikimedia Commons（各頁最下面有來源）。地圖：© OpenStreetMap © CARTO。天氣：Open-Meteo。</p>
</main>
<script>window.TRIP_DAYS={days_js};</script>'''
open(f'{OUT}/index.html', 'w', encoding='utf-8').write(shell('index', '噗嚨共勇闖埃及', index_body))

# ---------------------------------------------------------------- assets
shutil.copy(f'{HERE}/style.css', f'{OUT}/style.css')
shutil.copy(f'{HERE}/app.js', f'{OUT}/app.js')
shutil.copy(f'{HERE}/asmap.jpg', f'{OUT}/asmap.jpg')
shutil.copy(f'{HERE}/ovmap.jpg', f'{OUT}/ovmap.jpg')
for _f in ('souv_price.png','food_price.png','timeline.png'): shutil.copy(f'{HERE}/{_f}', f'{OUT}/{_f}')
shutil.copy(f'{HERE}/smmap.jpg', f'{OUT}/smmap.jpg')
shutil.copy(f'{HERE}/phmap.jpg', f'{OUT}/phmap.jpg')
shutil.copy(f'{HERE}/gzmap.jpg', f'{OUT}/gzmap.jpg')
shutil.copy(f'{HERE}/krmap.jpg', f'{OUT}/krmap.jpg')
import glob as _gl
for _f in _gl.glob(f'{HERE}/hz_*.jpg') + _gl.glob(f'{HERE}/gd_*.jpg') + _gl.glob(f'{HERE}/glance.jpg'):
    shutil.copy(_f, OUT)
import hiero_part as _hp
_hp.write_carts(OUT)
if os.path.exists(f'{HERE}/hiero.pdf'):
    shutil.copy(f'{HERE}/hiero.pdf', OUT)
for _m in ('lxmap', 'htmap', 'dnmap', 'snmap', 'scmap', 'cpmap', 'kvmap', 'sxmap', 'sqmap', 'dzmap', 'gemmap', 'chmap', 'spmap', 'dsurmap', 'dsmap', 'cy_lx', 'cy_as', 'cy_hg', 'cy_dh', 'cy_sh', 'cy_cr'):
    if os.path.exists(f'{HERE}/{_m}.jpg'):
        shutil.copy(f'{HERE}/{_m}.jpg', f'{OUT}/{_m}.jpg')

from PIL import ImageDraw
S = 512
icn = Image.new('RGB', (S, S), '#0b0d18')
dr = ImageDraw.Draw(icn)
for r, col in [(230, '#141833'), (200, '#10132a')]:
    dr.ellipse([S/2-r, S/2-r, S/2+r, S/2+r], fill=col)
dr.polygon([(256, 120), (410, 390), (102, 390)], fill='#d4af37')
dr.polygon([(256, 120), (410, 390), (290, 390)], fill='#a8842a')
dr.ellipse([236, 70, 276, 110], fill='#f1d27a')
icn.save(f'{OUT}/icon.png')
if os.path.exists(f'{HERE}/icon_art.png'): shutil.copy(f'{HERE}/icon_art.png', f'{OUT}/icon.png')

SEARCH = []
for p_id, p_label in [('flights', '機票與航班'), ('weather', '天氣')] + [(p[0], p[2]) for p in PAGES]:
    SEARCH += index_page(p_id, p_label, open(f'{OUT}/{p_id}.html', encoding='utf-8').read())
json.dump(SEARCH, open(f'{OUT}/search.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('search entries', len(SEARCH))
pages = ['index.html', 'flights.html', 'weather.html'] + [f'{p[0]}.html' for p in PAGES]
for _f in os.listdir(HERE):
    if (_f.startswith('dh_') and _f.endswith('.jpg')) or (_f.startswith('pl_') and _f.endswith('.svg')): shutil.copy(f'{HERE}/{_f}', f'{OUT}/{_f}')
local_assets = [_f for _f in os.listdir(HERE) if _f.startswith(('dh_', 'hz_', 'gd_', 'pl_'))] + [f'hz_c_{_k}.svg' for _k in _hp.KINGS] + ['style.css', 'app.js', 'icon.png', 'hero.jpg', 'manifest.webmanifest', 'search.json', 'ovmap.jpg'] + [f'{_m}.jpg' for _m in ('asmap', 'smmap', 'phmap', 'gzmap', 'krmap', 'lxmap', 'htmap', 'dnmap', 'snmap', 'scmap', 'cpmap', 'kvmap', 'sxmap', 'sqmap', 'dzmap', 'gemmap', 'chmap', 'spmap', 'dsurmap', 'dsmap', 'cy_lx', 'cy_as', 'cy_hg', 'cy_dh', 'cy_sh', 'cy_cr') if os.path.exists(f'{HERE}/{_m}.jpg')] + [f'{v[1]}' for v in local.values()]
remote_imgs = sorted(set(s for s in all_photos + sorted(PH_USED) + list(json.load(open(f'{HERE}/gods_img.json')).values()) + [W['giza'][0]['src'], W['gem'][0]['src'], W['cave'][0]['src']] if s.startswith('http')))
ver = hashlib.md5(''.join(open(f'{OUT}/{p}', encoding='utf-8').read() for p in pages).encode()
                  + open(f'{HERE}/app.js', 'rb').read() + open(f'{HERE}/style.css', 'rb').read() + open(f'{HERE}/sw.js', 'rb').read()
                  + ''.join(hashlib.md5(open(f'{OUT}/{p}', 'rb').read()).hexdigest() for p in sorted(set(local_assets)) if os.path.exists(f'{OUT}/{p}')).encode()).hexdigest()[:8]
sw = open(f'{HERE}/sw.js', encoding='utf-8').read()
sw = sw.replace('__VER__', ver).replace('__CORE__', json.dumps(['./'] + pages + local_assets)) \
       .replace('__IMGS__', json.dumps(remote_imgs))
open(f'{OUT}/sw.js', 'w', encoding='utf-8').write(sw)
json.dump({'name': '噗嚨共勇闖埃及', 'short_name': '勇闖埃及', 'start_url': './index.html', 'display': 'standalone',
           'background_color': '#0b0d18', 'theme_color': '#0b0d18',
           'icons': [{'src': 'icon.png', 'sizes': '512x512', 'type': 'image/png'}]},
          open(f'{OUT}/manifest.webmanifest', 'w'), ensure_ascii=False)
open(f'{OUT}/.nojekyll', 'w').close()
print('built', ver, len(remote_imgs), 'remote images')
