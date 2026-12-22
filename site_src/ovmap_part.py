# Trip overview map on the home page (exec'd from build.py)
OV_STOPS = {  # id: name, x%, y%, label side, short line, pages
 'giza':  dict(n='開羅・吉薩', x=40.5, y=31.5, side='r', s='金字塔、獅身人面像、大埃及博物館、科普特開羅'),
 'wd':    dict(n='黑白沙漠', x=25, y=47.5, side='b', s='黑沙漠、水晶山、白沙漠，睡在沙漠營地'),
 'aswan': dict(n='亞斯文', x=57.5, y=77.5, side='r', s='菲萊神廟、努比亞村、尼羅河風帆船'),
 'abu':   dict(n='阿布辛貝', x=37.5, y=82.5, side='t', s='拉美西斯二世的四尊巨像'),
 'luxor': dict(n='盧克索', x=45, y=60.5, side='l', s='卡納克、帝王谷、熱氣球、盧克索神廟'),
 'dendera': dict(n='丹德拉', x=50.5, y=50, side='l', s='藍色天花板、埃及豔后浮雕'),
 'hurg':  dict(n='洪加達', x=74.5, y=54.5, side='l', s='紅海度假城市，住一晚'),
 'sharm': dict(n='沙姆', x=73, y=48.5, side='l', s='沙哈巴清真寺、老市集'),
 'dahab': dict(n='達哈布', x=85.5, y=37, side='t', s='潛水、AOW 課程、海邊小鎮'),
 'sinai': dict(n='西奈山', x=71, y=33.5, side='t', s='夜爬看日出、聖凱瑟琳修道院'),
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
 '2027-01-12': ('luxor', []),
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
OV_FOCUS = {'2027-01-04': 'giza', '2027-01-10': 'abu', '2027-01-13': 'dendera', '2027-01-21': 'giza', '2027-01-22': 'giza'}

def ov_build():
    W, H = 864, 1152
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
    svg = ''.join(f'<path class="tm-leg {l["m"]}" data-d="{l["d"]}" data-a="{l["a"]}" data-b="{l["b"]}" d="{l["p"]}"/>' for l in legs)
    pins = ''.join(f'<button class="tm-pin s-{v["side"]}" data-k="{k}" style="left:{v["x"]}%;top:{v["y"]}%" aria-label="{v["n"]}"><i></i><span>{v["n"]}</span></button>'
                   for k, v in OV_STOPS.items())
    strip = ''.join(f'<button class="tm-day" data-d="{d["d"]}"><b>{int(d["d"][5:7])}/{int(d["d"][8:])}</b><i>{d["wd"]}</i></button>' for d in days)
    html_ = f'''<section class="tmap-wrap" id="tripmap">
<div class="tm-head"><p class="tm-kicker">TRIP MAP</p><h2>旅程地圖</h2><p id="tmStatus" class="tm-status"></p></div>
<div class="tmap"><img src="ovmap.jpg" alt="埃及旅程地圖" width="864" height="1152">
<svg viewBox="0 0 864 1152" preserveAspectRatio="none" aria-hidden="true">{svg}</svg>{pins}</div>
<div class="tm-strip" id="tmStrip">{strip}</div>
<div class="tm-card" id="tmCard"></div>
<p class="tm-legend"><span class="lg car"></span>開車　<span class="lg plane"></span>飛機　<span class="lg dot"></span>今天在這裡</p>
</section>
<script>window.TM={json.dumps(dict(days=days, stops=stops), ensure_ascii=False)};</script>'''
    return html_
OV_HTML = ov_build()
