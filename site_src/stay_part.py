# Lodging box shown on each day page (exec'd from build.py)
HOTEL = {
 'narmer': dict(n='Narmer Pyramids View', a='stay-1', area='吉薩金字塔區', pid='ChIJtyMzgeNPWBQRByESZROikb0', q='Narmer Pyramids View',
               ci='14:00–23:00', co='11:00 前', tel='+20 15 54077706', cn='6689716432', bf='免費早餐', room='2 間（金字塔景露台房、法老國王套房）'),
 'eileen': dict(n='Eileen Hotel Cairo', a='stay-2', area='開羅市中心 Abdeen', pid='ChIJBQhtTINBWBQRnnP9ArHdP6c', q='Eileen Hotel Cairo',
               ci='14:00–24:00', co='12:00 前', tel='+20 15 56434043', cn='5834232695', bf='含早餐', room='標準三人房 × 2'),
 'goinn': dict(n='Go Inn Backpackers', a='stay-3', area='亞斯文・尼羅河東岸', pid='ChIJ4wDjDadkNhQRQpzly5KwqzI', q='Go Inn Backpackers',
               ci='13:00 起', co='11:00 前', tel='+20 12 27952197', cn='5885720696', bf='另外付，每人每天 2 美金；網友說清晨就有', room='海景雙人房 × 2'),
 'nefertiti': dict(n='娜芙蒂蒂酒店 Nefertiti Hotel', a='stay-4', area='盧克索神廟對面', pid='ChIJJQHbPXkVSRQRNVDyPUB9V-Y', q='Nefertiti Hotel Luxor',
               ci='14:00–24:00', co='12:00 前', tel='+20 15 50189551', cn='6042543040', bf='免費早餐', room='雙人房 × 2'),
 'heaven': dict(n='Heaven Hostel', a='stay-8', area='開羅市中心 Abdeen（大樓 11 樓）', pid='ChIJ71AvFxJBWBQRu1JKdjX9uGY', q='Heaven Hostel Cairo',
               ci='13:00–24:00', co='07:00–11:00', tel='+20 2 27931700', cn='5674583610', bf='免費早餐', room='城堡景豪華雙人房 × 2'),
 'redcon': dict(n='Redcon Suites', a='stay-5', area='洪加達 Sheraton Road', pid='ChIJ4QLl3gGHUhQRX7fmAa2_5Cc', q='Redcon Suites Hurghada',
               ci='14:00–23:30', co='10:00–11:30', tel='+20 10 68827791', cn='6580124407', bf='訂單沒寫含早餐', room='附陽台高級海景房 × 2'),
 'skyrock': dict(n='Beit Reihana', a='stay-6', area='達哈布燈塔區', pid='ChIJDdYWHABLqxURvyUClJfX_LY', q='Beit Reihana Dahab',
               ci='13:00–18:00（會晚到，先跟住宿說）', co='08:00–11:00', tel='+20 10 26862748', cn='5651908526', bf='不含早餐', room='豪華加大雙人床房、豪華雙人房（附陽台）'),
 'pick': dict(n='Airbnb 公寓', a='stay-7', area='沙姆 Hadaba 區', pid='ChIJnQp0Xj86UxQRiaDb_z2fGf4', q='Hadaba Sharm El Sheikh',
               ci='15:00 後', co='11:00 前', tel='', contact='房東 Caterina，用 Airbnb App 聯絡', cn='HMZE4STWSH', bf='訂單沒寫', room='4 人'),
}
# per page: list of (kind, hotel or text, date label, note)
STAY = {
 'd0104': [('text', '1/4 晚上在飛機上，1/5 入住 Narmer Pyramids View（吉薩）', '', '')],
 'd0105': [('in', 'narmer', '1/5（二）', '清晨落地直接跑薩卡拉，行李先放車上，傍晚再入住')],
 'd0106': [('stay', 'narmer', '1/6（三）', '續住第 2 晚，07:30 飛行傘業者來飯店接')],
 'd0107': [('out', 'narmer', '1/7（四）', '一早出發去沙漠前退房'),
           ('text', '1/7 晚上睡白沙漠營地（沙漠行程包含）', '', ''),
           ('in', 'eileen', '1/8（五）', '從沙漠回開羅後入住；在開羅市中心，不是吉薩')],
 'd0109': [('out', 'eileen', '1/9（六）', '早上退房，行李上車，去大埃及博物館再去機場'),
           ('in', 'goinn', '1/9（六）', '20:30 才落地亞斯文，入住會比較晚，先跟住宿說；網友說司機常找不到位置')],
 'd0110': [('stay', 'goinn', '1/10（日）', '續住第 2 晚；凌晨去阿布辛貝，可以問住宿準備早餐盒')],
 'd0111': [('out', 'goinn', '1/11（一）', '退房後坐車往盧克索'),
           ('in', 'nefertiti', '1/11（一）', '走路到盧克索神廟約 7 分鐘，頂樓看得到神廟和尼羅河')],
 'd0112': [('stay', 'nefertiti', '1/12（二）', '續住第 2 晚')],
 'd0113': [('out', 'nefertiti', '1/13（三）', '早上退房，行李上車去丹德拉'),
           ('in', 'redcon', '1/13（三）', '入住要付 50 美金現金押金，退房檢查完會退；房間有小廚房；隔天下午的飛機')],
 'd0114': [('out', 'redcon', '1/14（四）', '退房後去洪加達機場'),
           ('in', 'skyrock', '1/14（四）', '連住 5 晚到 1/19')],
 'd0115': [('stay', 'skyrock', '1/15（五）', '晚上夜爬西奈山，房間保留，大行李放房間'),
           ('stay', 'skyrock', '1/16（六）', '中午從西奈山回來，下午補眠')],
 'd0118': [('stay', 'skyrock', '1/17–1/18', '續住，考 AOW 這兩天都住這裡'),
           ('out', 'skyrock', '1/19（二）', '11:00 退房後移動到沙姆'),
           ('in', 'pick', '1/19（二）', '先問房東怎麼拿鑰匙；司機定位用 Airbnb 訂單裡的「路線指引」。隔天 11:05 的飛機')],
 'd0121': [('out', 'heaven', '1/21（四）', '退房後直接去機場'),
           ('text', '1/21 晚上在飛機上，1/22 09:00 抵達桃園', '', '')],
 'd0120': [('out', 'pick', '1/20（三）', '11:05 的飛機，一早就要出發去沙姆機場'),
           ('in', 'heaven', '1/20（三）', '到現場刷卡付 101.43 美金，不收現金；大樓大門約半夜 12 點關，晚歸要注意；隔天 13:50 的飛機')],
}
KIND = {'in': '入住', 'out': '退房', 'stay': '續住'}

def stay_box(pid):
    items = [x for x in STAY.get(pid, []) if x[0] != 'out']
    if not items:
        return ''
    out = ''
    for kind, h, d, note in items:
        if kind == 'text':
            out += f'<div class="stay stay-text">{ic("moon")}<span>{html.escape(h)}</span></div>'
            continue
        H_ = HOTEL[h]
        g = f'https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(H_["q"])}&query_place_id={H_["pid"]}'
        if kind == 'out':
            meta = f'<li><b>退房</b>{H_["co"]}</li>'
        else:
            meta = (f'<li><b>入住</b>{H_["ci"]}</li><li><b>退房</b>{H_["co"]}</li>' if kind == 'in' else f'<li><b>退房</b>{H_["co"]}（之後那天）</li>')
            meta += (f'<li><b>早餐</b>{html.escape(H_["bf"])}</li>'
                     + (f'<li><b>電話</b><a href="tel:{H_["tel"].replace(" ","")}">{H_["tel"]}</a></li>' if H_['tel'] else f'<li><b>聯絡</b>{html.escape(H_["contact"])}</li>'))
        out += (f'<div class="stay stay-{kind}"><div class="stay-h"><em>{d} {KIND[kind]}</em>'
                f'<b>{html.escape(H_["n"])}</b><span>{html.escape(H_["area"])}</span></div>'
                f'<ul>{meta}</ul>'
                + (f'<p class="stay-note">{html.escape(note)}</p>' if note else '')
                + f'<p class="stay-links"><a href="{g}" target="_blank" rel="noopener">Google 地圖 ›</a><a href="hotels.html#{H_["a"]}">住宿詳細 ›</a></p></div>')
    return f'<section class="staybox">{sec("住宿", "moon")}{out}</section>'
