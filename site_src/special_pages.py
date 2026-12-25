# Custom renderers for the symbols and gods pages, page ids, and the search index (exec'd from build.py)

def _inline(s):
    return esc_inline(s.strip())


def render_symbols(md):
    import sys as _sys; _sys.path.insert(0, HERE)
    import crown_part as CP
    intro, rest = md.split('<details>', 1)
    out = [markdown.markdown(intro)]
    out.append('<nav class="chips">' + ''.join(
        f'<a href="#cat{i}">{html.escape(t)}</a>' for i, t in enumerate(
            re.findall(r'<summary>▸ ([^（<]+)', '<details>' + rest))) + '</nav>')
    n = 0
    for ci, m in enumerate(re.finditer(r'<details><summary>▸ (.*?)</summary>(.*?)</details>', '<details>' + rest, re.S)):
        title, body = m.group(1), m.group(2)
        is_crown = '王冠' in title
        out.append(f'<h2 id="cat{ci}">{html.escape(title)}</h2>' + ('<details class="card" id="unity" open><summary>上下埃及統一：兩頂王冠變一頂</summary>' + CP.unity() + '</details>' if is_crown else '') + '<div class="symgrid">')
        tail = []
        for line in body.strip().split('\n'):
            mm = re.match(r'^- \*\*(.+?)｜(.+?)\*\*：(.*)$', line)
            if not mm:
                if line.strip():
                    tail.append(line)
                continue
            left, right, desc = mm.groups()
            if is_crown:
                glyph, name, sub = '👑', left, right
            else:
                glyph, name, sub = left, right, ''
            where = ''
            if '；在哪裡最容易看到：' in desc:
                desc, where = desc.split('；在哪裡最容易看到：', 1)
            g = ic('sun', 'ic gsvg') if glyph.strip() == '—' else html.escape(glyph)
            pic = CP.find(name)
            if pic: g = f'<img{" class=pho" if pic[0] in ("khop", "sema", "pyr", "ouro") else ""} src="gd_i_{pic[0]}.jpg" alt="">'
            n += 1
            out.append(
                f'<article class="symcard" id="y{n}" data-t="{html.escape(name)}"><div class="glyph{" gimg" if pic else ""}">{g}</div>'
                f'<div class="symtxt"><h3>{html.escape(name)}</h3>'
                + (f'<p class="symsub">{html.escape(sub)}</p>' if sub else '')
                + f'<p>{_inline(desc)}</p>'
                + (f'<p class="where">{ic("eye")}<span>{_inline(where)}</span></p>' if where else '')
                + (CP.fig(pic[1], '', pic[2], 'in') if pic and pic[1] else '') + '</div></article>')
        out.append('</div>')
        if tail:
            out.append('<p class="hint">' + _inline(' '.join(tail)) + '</p>')
    return '\n'.join(out)


def render_gods(md):
    GI = json.load(open(f'{HERE}/gods_img.json'))
    head, rest = md.split('## 每一位神', 1)
    out = [markdown.markdown(head, extensions=['md_in_html'])]
    blocks = re.findall(r'<details><summary>▸ (.*?)</summary>(.*?)</details>', rest, re.S)
    cards, tiles, extra = [], [], []
    for summ, body in blocks:
        if '資料來源' in summ:
            extra.append(f'<details class="card" markdown="1"><summary>{html.escape(summ)}</summary>'
                         + markdown.markdown(body) + '</details>')
            continue
        name, _, tag = summ.partition('：')
        imgs = re.findall(r'\{\{img:(\w+)\}\}', body)
        body = re.sub(r'\{\{img:\w+\}\}', '', body)
        key = imgs[0] if imgs else name
        gid = 'g-' + (imgs[0] if imgs else str(len(cards)))
        facts, other, look = [], [], ''
        for line in body.strip().split('\n'):
            mm = re.match(r'^- \*\*(.+?)\*\*：?(.*)$', line)
            if mm:
                facts.append((mm.group(1), mm.group(2)))
                if mm.group(1) == '怎麼認':
                    look = mm.group(2)
            elif line.strip():
                other.append(line)
        img_html = ''.join(f'<img src="{GI[k]}" alt="" loading="lazy">' for k in imgs)
        zh, _, en = name.partition(' ')
        card = (f'<article class="godcard" id="{gid}" data-t="{html.escape(name)}">'
                f'<header class="gc-head"><div class="gc-img">{img_html}</div><div><h3>{html.escape(zh)}'
                + (f' <small>{html.escape(en)}</small>' if en else '') + '</h3>'
                + (f'<p class="gc-tag">{html.escape(tag)}</p>' if tag else '') + '</div></header>'
                + (markdown.markdown('\n'.join(other)) if other else '')
                + ('<dl class="gc-facts">' + ''.join(
                    f'<div><dt>{html.escape(k)}</dt><dd>{_inline(v)}</dd></div>' for k, v in facts) + '</dl>' if facts else '')
                + '</article>')
        cards.append(card)
        short = look.split('，')[0].split('；')[0] if look else tag
        tiles.append(f'<a class="gtile" href="#{gid}"><span class="gt-img">{img_html[:img_html.find(">")+1] if img_html else ""}</span>'
                     f'<b>{html.escape(zh)}</b><i>{html.escape(short[:22])}</i></a>')
    out.append('<h2 id="who">一眼認出祂（點了跳到介紹）</h2><div class="gtiles">' + ''.join(tiles) + '</div>')
    out.append('<h2 id="each">每一位神</h2><div class="godcards">' + ''.join(cards) + '</div>')
    out.extend(extra)
    return '\n'.join(out)


def add_ids(h):
    c = {'n': 0}

    def d(m):
        c['n'] += 1
        summ = re.search(r'<summary>(.*?)</summary>', h[m.end():m.end() + 400])
        t = re.sub(r'<[^>]+>', '', summ.group(1)) if summ else ''
        return f'<details class="card" id="s{c["n"]}" data-t="{html.escape(t, quote=True)}"'
    h = re.sub(r'<details class="card"', d, h)

    def hh(m):
        c['n'] += 1
        return f'<{m.group(1)} id="h{c["n"]}">'
    h = re.sub(r'<(h2|h3)>', hh, h)
    return h


def _text(s):
    s = re.sub(r'<(script|style|svg)[^>]*>.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def index_page(pid, label, page_html):
    m = re.search(r'<main class="wrap">(.*)</main>', page_html, re.S)
    if not m:
        return []
    main = m.group(1)
    main = re.sub(r'<details class="credits">.*?</details>', '', main, flags=re.S)
    main = re.sub(r'<nav class="pager">.*?</nav>', '', main, flags=re.S)
    # 卡片裡面的小收合區改成一般區塊，搜尋才讀得到整張卡片
    out, stack, pos = [], [], 0
    for t in re.finditer(r'<details\b[^>]*>|</details>', main):
        out.append(main[pos:t.start()]); pos = t.end()
        if t.group(0) == '</details>':
            out.append('</div>' if stack and stack.pop() else '</details>')
        else:
            inner = bool(re.search(r'class="(kvsub|kvgrp)"', t.group(0))); stack.append(inner)
            out.append('<div>' if inner else t.group(0))
    main = ''.join(out) + main[pos:]
    entries = []
    pat = re.compile(r'<(details|article)\b[^>]*\bid="([^"]+)"[^>]*\bdata-t="([^"]*)"[^>]*>(.*?)</\1>', re.S)
    for mm in pat.finditer(main):
        body = re.sub(r'<summary>.*?</summary>', '', mm.group(4), flags=re.S)
        entries.append({'p': pid, 'l': label, 'a': mm.group(2), 't': html.unescape(mm.group(3)), 'x': _text(body)})
    rest = pat.sub(' ', main)
    parts = re.split(r'(<h[23][^>]*id="[^"]+"[^>]*>.*?</h[23]>)', rest, flags=re.S)
    cur_a, cur_t = '', label
    for part in parts:
        hm = re.match(r'<h[23][^>]*id="([^"]+)"[^>]*>(.*?)</h[23]>', part, re.S)
        if hm:
            cur_a, cur_t = hm.group(1), _text(hm.group(2))
            continue
        tx = _text(part)
        if len(tx) > 8:
            entries.append({'p': pid, 'l': label, 'a': cur_a, 't': cur_t, 'x': tx})
    return entries
