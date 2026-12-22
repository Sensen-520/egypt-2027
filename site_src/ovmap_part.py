# Trip overview map on the home page (exec'd from build.py)
OV_STOPS = {  # id: name, x%, y%, label side, short line, pages
 'giza':  dict(n='開羅・吉薩', x=38, y=16, side='r', s='金字塔、獅身人面像、大埃及博物館、科普特開羅'),
 'wd':    dict(n='黑白沙漠', x=14, y=39, side='b', s='黑沙漠、水晶山、白沙漠，睡在沙漠營地'),
 'aswan': dict(n='亞斯文', x=60, y=64, side='r', s='菲萊神廟、努比亞村、尼羅河風帆船'),
 'abu':   dict(n='阿布辛貝', x=31, y=72, side='t', s='拉美西斯二世的四尊巨像'),
 'luxor': dict(n='盧克索', x=64, y=48, side='r', s='卡納克神廟、市集、盧克索神廟夜景'),
 'dendera': dict(n='丹德拉', x=62, y=40.5, side='r', s='藍色天花板、埃及豔后浮雕'),
 'hurg':  dict(n='洪加達', x=69, y=36, side='l', s='紅海度假城市，住一晚'),
 'sharm': dict(n='沙姆', x=79, y=29.5, side='b', s='沙哈巴清真寺、老市集'),
 'dahab': dict(n='達哈布', x=88, y=22, side='t', s='潛水、AOW 課程、海邊小鎮'),
 'valley': dict(n='帝王谷', x=33, y=53, side='l', s='清晨坐熱氣球，再進帝王谷看法老的墓'),
 'sinai': dict(n='西奈山', x=75, y=15, side='t', s='夜爬看日出、聖凱瑟琳修道院'),
}
# per day: where you are at the end of the day, and the legs travelled that day (from, to, mode)
OV_DAYS = {
 '2027-01-04': ('top', [], ),
 '2027-01-05': ('giza', [('top', 'giza', 'plane')]),
 '2027-01-06': ('giza', []),
 '2027-01-07': ('wd', [('giza', 'wd', 'car')]),
 '2027-01-08': ('giza', [('wd', 'giza', 'car')]),
 '2027-01-09': ('aswan', [('giza', 'aswan', 'plane')]),
 '2027-01-10': ('abu', [('aswan', 'abu', 'car'), ('abu', 'aswan', 'car')]),
 '2027-01-11': ('luxor', [('aswan', 'luxor', 'car')]),
 '2027-01-12': ('luxor', [('luxor', 'valley', 'car'), ('valley', 'luxor', 'car')]),
 '2027-01-13': ('hurg', [('luxor', 'dendera', 'car'), ('dendera', 'hurg', 'car')]),
 '2027-01-14': ('dahab', [('hurg', 'sharm', 'plane'), ('sharm', 'dahab', 'car')]),
 '2027-01-15': ('sinai', [('dahab', 'sinai', 'car')]),
 '2027-01-16': ('dahab', [('sinai', 'dahab', 'car')]),
 '2027-01-17': ('dahab', []),
 '2027-01-18': ('dahab', []),
 '2027-01-19': ('sharm', [('dahab', 'sharm', 'car')]),
 '2027-01-20': ('giza', [('sharm', 'giza', 'plane')]),
 '2027-01-21': ('top', [('giza', 'top', 'plane')]),
 '2027-01-22': ('top', []),
}
# the "today" stop shown for each day (1/10 shows Abu Simbel even though you sleep in Aswan)
OV_FOCUS = {'2027-01-04': 'giza', '2027-01-12': 'valley', '2027-01-10': 'abu', '2027-01-13': 'dendera', '2027-01-21': 'giza', '2027-01-22': 'giza'}

import hashlib as _h
OV_V = _h.md5(open(f'{HERE}/ovmap.jpg','rb').read()).hexdigest()[:8]
_ABU_PH = W['abusimbel'][0]['src']
def ov_build():
    W, H = 1122, 1402
    pt = lambda k: (W / 2, -20) if k == 'top' else (OV_STOPS[k]['x'] * W / 100, OV_STOPS[k]['y'] * H / 100)
    legs, seen = [], {}
    for d, (_, ls) in OV_DAYS.items():
        for a, b, m in ls:
            (x1, y1), (x2, y2) = pt(a), pt(b)
            # gentle curve: bend to the right of travel direction
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            key = tuple(sorted((a, b)))
            bend = 0.18 if seen.get(key) else -0.12
            seen[key] = 1
            cx, cy = mx - dy * bend, my + dx * bend
            legs.append(dict(a=a, b=b, d=d, m=m, p=f'M{x1:.0f},{y1:.0f} Q{cx:.0f},{cy:.0f} {x2:.0f},{y2:.0f}'))
    days = [dict(d=d, wd=wd, t=t, p=page, at=OV_DAYS[d][0], f=OV_FOCUS.get(d, OV_DAYS[d][0] if OV_DAYS[d][0] != 'top' else 'giza'))
            for d, wd, t, sleep, page in DAYS]
    stops = {k: dict(n=v['n'], s=v['s']) for k, v in OV_STOPS.items()}
    # zoom cards (demo: Abu Simbel)
    stops['abu'].update(z='tilt', ph=_ABU_PH, go='d0110.html#s2', dt='1/10（日）凌晨出發，早上 07:30 到',
        lt='拉美西斯二世在埃及南方國界刻出的大神殿，四尊 20 公尺坐像。1960 年代為了蓋亞斯文高壩，整座神殿被切成上千塊、往上搬了 65 公尺。')
    stops['valley'].update(z='3d', go='d0112.html#s3', dt='1/12（二）清晨熱氣球，接著進帝王谷',
        lt='底比斯西岸的山谷裡，藏著 60 多座法老的墓，圖坦卡門也在這裡。日出時坐熱氣球從空中看整片西岸，再下來進墓室看三千年前的彩繪。')
    svg = ''.join(f'<path class="tm-leg {l["m"]}" style="--i:{n}" {'pathLength="1" ' if l["m"]=="car" else ''}data-d="{l["d"]}" data-a="{l["a"]}" data-b="{l["b"]}" d="{l["p"]}"/>' for n, l in enumerate(legs))
    pins = ''.join(f'<button class="tm-pin s-{v["side"]}" data-k="{k}" style="left:{v["x"]}%;top:{v["y"]}%" aria-label="{v["n"]}"><i></i><span>{v["n"]}</span></button>'
                   for k, v in OV_STOPS.items())
    strip = ''.join(f'<button class="tm-day" data-d="{d["d"]}"><b>{int(d["d"][5:7])}/{int(d["d"][8:])}</b><i>{d["wd"]}</i></button>' for d in days)
    html_ = f'''<section class="tmap-wrap" id="tripmap">
<div class="tm-head"><p class="tm-kicker">TRIP MAP</p><h2>旅程地圖</h2><p id="tmStatus" class="tm-status"></p></div>
<div class="tmap"><div class="tm-z"><img src="ovmap.jpg?v={OV_V}" alt="埃及旅程地圖" width="1122" height="1402">
<svg viewBox="0 0 1122 1402" preserveAspectRatio="none" aria-hidden="true">{svg}</svg>{pins}</div></div>
<div class="tm-sheet" id="tmSheet" aria-hidden="true"></div>
<div class="tm-strip" id="tmStrip">{strip}</div>
<div class="tm-card" id="tmCard"></div>
<div class="tm-src" hidden><div class="days">{{ROWS_PLACEHOLDER}}</div></div>
<p class="tm-legend"><span class="lg car"></span>開車　<span class="lg plane"></span>飛機　<span class="lg dot"></span>今天在這裡</p>
</section>
<script>window.TM={json.dumps(dict(days=days, stops=stops), ensure_ascii=False)};</script>'''
    return html_
OV_HTML = ov_build()
