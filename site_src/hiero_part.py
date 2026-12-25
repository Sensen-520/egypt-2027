"""聖書體速成：彩色符號（由 Noto Sans Egyptian Hieroglyphs 的輪廓上色）＋ 10 天課程。
render() 回傳網頁內文；cart_svg() 產生單獨的王名框 SVG。"""
import json, os, html
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
HERE = os.path.dirname(os.path.abspath(__file__))
F = TTFont(f'{HERE}/fonts/hiero.woff'); GS = F.getGlyphSet(); CM = F.getBestCmap()
PH = json.load(open(f'{HERE}/hiero_ph.json'))
R, B, G, Y, W, K, T, S = '#c8452d', '#2f74b5', '#3f9270', '#e6ad3c', '#fffaf0', '#1d1a16', '#a9683a', '#e9c49a'
# 每個符號：依「內部色塊」由大到小的顏色；最後一個顏色套用在剩下的色塊
COL = {'𓋹': [W, B, B, B], '𓇳': [R, Y], '𓅭': [B, Y, W, Y], '𓐍': [G, Y, Y, G, G], '𓅱': [Y, W, R, R, Y], '𓆑': [Y, R, R], '𓃹': [T, T, S, T], '𓈖': [B],
 '𓇋': [G], '𓋴': [R], '𓏠': [G, R, B, R, B, R, B, R], '𓏏': [B], '𓋾': [Y], '𓄟': [T, T, T, S, S, R, T], '𓈘': [B, B], '𓄤': [G, R, R, G], '𓅐': [B, G, W, R, Y, Y],
 '𓂋': [R], '𓊨': [B], '𓆇': [Y], '𓆓': [Y], '𓌃': [R, Y], '𓊪': [R], '𓍯': [Y, Y], '𓃭': [Y, T, Y], '𓅓': [Y, T, W, Y], '𓅝': [W, R, R, T, G], '𓆣': [B, B, G, R, K],
 '𓄂': [Y, T, Y], '𓁦': [R, B, Y, S], '𓂓': [S], '𓇓': [G], '𓆤': [Y, Y, R, Y], '𓎟': [G], '𓇾': [T, Y], '𓏙': [Y, R], '𓄊': [Y, R], '𓍉': [Y, B], '𓁹': [B, W, W],
 '𓌳': [G], '𓐙': [B], '𓂝': [S], '𓊤': [R], '𓉡': [B, W, T, R, Y], '𓈎': [B], '𓂧': [S, S], '𓄿': [B, W, R, G, Y], '𓏭': [K], '𓁣': [W, R, G, S]}
_cache = {}
def contours(ch):
    if ch in _cache: return _cache[ch]
    pen = DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(pen)
    cs, cur = [], []
    for op in pen.value:
        cur.append(op)
        if op[0] in ('closePath', 'endPath'): cs.append(cur); cur = []
    r = []
    for c in cs:
        ap = AreaPen(None); sp = SVGPathPen(None, ntos=lambda v: str(round(v))); bp = BoundsPen(None)
        for n, a in c:
            for p in (ap, sp, bp): getattr(p, n)(*a)
        r.append((ap.value, sp.getCommands(), bp.bounds))
    x0 = min(c[2][0] for c in r); y0 = min(c[2][1] for c in r); x1 = max(c[2][2] for c in r); y1 = max(c[2][3] for c in r)
    big = max(r, key=lambda c: abs(c[0]))[0] > 0
    holes = sorted([c for c in r if (c[0] > 0) != big], key=lambda c: -abs(c[0]))
    cols = COL.get(ch, [Y]); body = ''
    for i, c in enumerate(holes):
        body += f'<path d="{c[1]}" fill="{cols[min(i, len(cols) - 1)]}"/>'
    # 內部島（例如太陽中間的點）要蓋回墨線
    ink = ''.join(c[1] for c in r)
    _cache[ch] = (body + f'<path d="{ink}" fill="{K}"/>', (x0, y0, x1, y1))
    return _cache[ch]
used = set()
def sid(ch): return f'h{ord(ch):x}'
def defs():
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>' + ''.join(f'<g id="{sid(c)}">{contours(c)[0]}</g>' for c in sorted(used)) + '</defs></svg>'
def place(ch, x, y, s, inline):
    """左上角放在 (x,y)，回傳 svg 片段"""
    b = contours(ch)[1]; t = f'translate({x - b[0] * s:.1f} {y + b[3] * s:.1f}) scale({s:.4f} {-s:.4f})'
    if inline: return f'<g transform="{t}">{contours(ch)[0]}</g>'
    used.add(ch); return f'<use href="#{sid(ch)}" transform="{t}"/>'
UPM = 800  # 高符號約 800 單位
def dims(ch, s):
    b = contours(ch)[1]; return (b[2] - b[0]) * s, (b[3] - b[1]) * s
def layout(groups, inline, H=100):
    """groups：'AB|C'  空白分組、/ 上下疊、+ 同列並排"""
    x, out = 0, ''
    maxh = max(dims(c, 1)[1] for g in groups.split() for r in g.split('/') for c in r.split('+'))
    base = H / max(maxh, 760)
    for g in groups.split():
        rows = [r.split('+') for r in g.split('/')]
        s = base
        def meas(s):
            rw = [sum(dims(c, s)[0] for c in r) + 8 * (len(r) - 1) for r in rows]
            rh = [max(dims(c, s)[1] for c in r) for r in rows]
            return rw, rh
        rw, rh = meas(s); tot = sum(rh) + 9 * (len(rows) - 1)
        if tot > H: s *= (H - 9 * (len(rows) - 1)) / sum(rh); rw, rh = meas(s); tot = sum(rh) + 9 * (len(rows) - 1)
        w = max(rw); y = (H - tot) / 2
        for r, a, h in zip(rows, rw, rh):
            xx = x + (w - a) / 2
            for c in r:
                cw, ch_ = dims(c, s); out += place(c, xx, y + (h - ch_) / 2, s, inline); xx += cw + 8
            y += h + 9
        x += w + 13
    return out, x - 13
def tile(ch, size=''):
    b = contours(ch)[1]; w, h = b[2] - b[0], b[3] - b[1]; s = 100 / max(w, h, 620)
    g = place(ch, 60 - w * s / 2, 60 - h * s / 2, s, False)
    return f'<svg class="hg {size}" viewBox="0 0 120 120" role="img">{g}</svg>'
def row(groups, cls=''):
    g, w = layout(groups, False)
    return f'<svg class="hrow {cls}" viewBox="-14 -14 {w + 28:.0f} 128" style="aspect-ratio:{(w + 28) / 128:.3f}" role="img">{g}</svg>'
def cart(groups, inline=False, before='', after=''):
    out, x = '', 0
    if before:
        g, w = layout(before, inline); out += g; x = w + 22
    g, w = layout(groups, inline)
    X = x + 7; IW = w + 64
    out += (f'<rect x="{X}" y="-22" width="{IW:.0f}" height="144" rx="62" fill="#f4d58a" stroke="{K}" stroke-width="13"/>'
            f'<rect x="{X}" y="-22" width="{IW:.0f}" height="144" rx="62" fill="none" stroke="{B}" stroke-width="8"/>'
            f'<rect x="{X + IW + 3:.0f}" y="-28" width="11" height="156" rx="4" fill="{B}" stroke="{K}" stroke-width="2.5"/>'
            f'<g transform="translate({X + 32} 0)">{g}</g>')
    x = X + IW + 18
    if after:
        g, w = layout(after, inline); out += f'<g transform="translate({x + 12:.0f} 0)">{g}</g>'; x += w + 14
    vb = f'-10 -36 {x + 14:.0f} 172'
    return f'<svg xmlns="http://www.w3.org/2000/svg" class="hcart" viewBox="{vb}" style="aspect-ratio:{(x + 14) / 172:.3f}" role="img">{out}</svg>'
KINGS = {
 'khufu': '𓐍 𓅱 𓆑 𓅱', 'unas': '𓃹 𓈖/𓇋+𓋴', 'tut': '𓇋 𓏠/𓈖 𓏏 𓅱 𓏏 𓋹', 'ram': '𓇳 𓄟 𓋴 𓋴', 'usr': '𓇳 𓄊 𓁦 𓇳/𓍉/𓈖', 'nfr': '𓄤 𓇋 𓏏/𓂋/𓏭 𓅐 𓏏/𓈖/𓈘',
 'ptol': '𓊪/𓏏 𓍯 𓃭 𓅓 𓇋 𓇋 𓋴', 'men': '𓇳 𓏠/𓆣', 'thut': '𓅝 𓄟 𓋴', 'maat': '𓇳 𓁦 𓂓', 'cleo': '𓈎/𓃭 𓄿 𓍯 𓊪/𓂧/𓂋 𓄿 𓏏/𓆇'}

CRED = {'hat1': ('Olaf Tausch／CC BY 3.0', 'Karnak_Tempel_Obelisk_Hatshepsut_10.jpg'), 'thu1': ('Néfermaât／CC BY-SA 2.5', 'GD-EG-Karnak040.JPG'),
 'ank': ('Olaf Tausch／CC BY 3.0', 'Karnak_Tempel_Hypostyl_02.jpg'), 'khu': ('Olaf Tausch、JMCC1／CC BY 3.0', 'Abydos_KL_04-02_n21.jpg'),
 'una': ('Brooklyn Museum、JMCC1／公有領域', 'Unas_Pyramidentexte_det1.jpg'), 'tut': ('Bill Abbott／CC BY-SA 2.0', "King_Tutankhamun's_tomb_goods_cartouche_box_DSC_089_(45658943082).jpg"),
 'abu': ('Olaf Tausch／CC BY 3.0', 'Großer_Tempel_(Abu_Simbel)_Eingang_01.jpg'), 'nfc': ('Charles K. Wilkinson、大都會博物館／CC0', 'Queen_Nefertari_being_led_by_Isis_MET_DP167142.jpg'),
 'den': ('Olaf Tausch、JMCC1／CC BY 3.0', 'Cartouche_Caesarion_Dendera_Temple.jpg'), 'phi': ('Olaf Tausch、JMCC1／CC BY 3.0', 'Cartouche_Ptolemy_II_Philae.jpg'),
 'men': ('Osama Shukir Muhammed Amin／CC BY-SA 4.0', 'Throne_name,_Menkheperre,_cartouche_of_Thutmose_III,_from_the_mortuary_temple_of_Hatshesput_at_Deir_el-Bahari,_Egypt._c._1479-1458_BCE._Neues_Museum.jpg'),
 'kar': ('Lord-of-the-Light、JMCC1／公有領域', 'Karnak_titul_ramses_2c.jpg'), 'set': ('Osama Shukir Muhammed Amin／CC BY-SA 4.0', 'Birth_and_Throne_cartouches_of_pharaoh_Seti_I,_from_KV17_at_the_Valley_of_the_Kings,_Egypt._Neues_Museum.jpg'),
 'nef': ('Yorck Project／公有領域', 'Maler_der_Grabkammer_der_Nefertari_003.jpg'), 'hth': ('Yorck Project／公有領域', 'Maler_der_Grabkammer_der_Nefertari_001.jpg'),
 'cle': ('Mathildehamm／CC BY-SA 4.0', 'Cartouche_de_Cléopâtre_III_Kom_Ombo.jpg'), 'pil': ('Warren LeMay／CC0', 'Cartouches,_The_Great_Temple_of_Ramses_II,_Abu_Simbel,_AG,_EGY_(48017112471).jpg')}
CRED['thu2'] = CRED['thu1']; CRED['hat2'] = CRED['hat1']; CRED['isi'] = CRED['nfc']
import urllib.parse
def photo(k, where, cap, nums=True, cls=''):
    p = PH[k]; w, h = p['size']; a, f = CRED[k]
    bx = ''
    for i, (x0, y0, x1, y1) in enumerate(p['boxes'], 1):
        n = f'<b{" class=r" if k == "hat1" and i == 1 else ""}>{i}</b>' if nums and len(p['boxes']) > 1 else ''
        bx += f'<i style="left:{x0}%;top:{y0}%;width:{x1 - x0:.2f}%;height:{y1 - y0:.2f}%">{n}</i>'
    url = 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(f)
    return (f'<figure class="hph {cls}"><div class="hbox" style="aspect-ratio:{w}/{h}"><img src="hz_{k}.jpg" alt="{html.escape(where)}">{bx}</div>'
            f'<figcaption><b>{where}</b>{cap}<span class="cr">照片：<a href="{url}" target="_blank" rel="noopener">{a}</a>（有裁切、加框）</span></figcaption></figure>')
def signs(rows):
    return f'<div class="hsigns{" n3" if len(rows) == 3 else ""}">' + ''.join(f'<div class="hs">{tile(c) if len(c) == 1 else row(c, "tilerow")}<div><b>{m}</b><span>{s}</span></div></div>' for c, m, s in rows) + '</div>'
def name(groups, read, mean, before='', after=''):
    return f'<div class="hname">{cart(groups, before=before, after=after)}<p><b>{read}</b><span>{mean}</span></p></div>'
PDF = False
ANS = []
def quiz(qs):
    if PDF:
        ANS.append([a for _, a in qs])
        return '<div class="pqw"><h4>小測驗</h4><ol class="pq">' + ''.join(f'<li>{q}</li>' for q, _ in qs) + '</ol></div>'
    return '<h4>小測驗</h4><div class="hquiz">' + ''.join(f'<details class="hq"><summary><span>{i}. {q}</span></summary><div class="ha">{a}</div></details>' for i, (q, a) in enumerate(qs, 1)) + '</div>'
def ul(*x): return '<ul>' + ''.join(f'<li>{i}</li>' for i in x) + '</ul>'
def qk(k, **a): return f'<span class="qk">{cart(KINGS[k], **a)}</span>'
def qr(g): return f'<span class="qk r">{row(g)}</span>'

DAYS = []
def day(n, date, title, body): DAYS.append((n, date, title, body))

day(1, '12/25', '從哪邊開始讀', lambda:
 signs([('𓋹', '生命', '唸 ankh（安卡）'), ('𓇳', '太陽、太陽神「拉」', '唸 ra'), ('𓅭', '兒子', '唸 sa，畫的是鴨子')])
 + ul('<b>看臉的方向</b>：鳥、人、動物的臉朝哪邊，就從那邊開始讀。上下疊在一起的，先讀上面。',
      '<b>長橢圓框是王名框</b>：框裡一定是國王或王后的名字。到神廟先找框。',
      '<b>一個符號有三種用法</b>：畫什麼就是什麼；只借它的聲音；放在字尾提示類別、不發音。',
      '<b>鴨子加太陽</b>是「太陽神之子」（sa-ra），後面緊接著法老的本名。')
 + '<div class="h2col">' + photo('hat1', '卡納克神廟・哈特謝普蘇特方尖碑', '①鴨子臉朝右，從右邊開始讀。②太陽。') + photo('thu1', '卡納克神廟・圖特摩斯三世', '同樣兩個字，鴨子臉朝左，就從左邊開始讀。') + '</div>'
 + photo('ank', '卡納克神廟・大柱廳的石柱', '正中間最大的就是「生命」，左右兩邊的字對稱，都朝著它。')
 + quiz([('牆上一排鳥，臉都朝右，從哪邊開始讀？', '從<b>右邊</b>開始。'), (f'這個是什麼意思？{tile("𓋹", "q")}', '<b>生命</b>（ankh）。'), (f'這兩個放在一起是什麼？{qr("𓅭 𓇳")}', '<b>太陽神之子</b>，後面會接法老的本名。')]))

day(2, '12/26', '拼出胡夫和烏納斯', lambda:
 signs([('𓐍', 'kh', '像用力的「喝」；圓裡有橫紋'), ('𓅱', 'u 或 w', '小鵪鶉'), ('𓆑', 'f', '有角的蛇'), ('𓃹', 'wen', '野兔，一個符號兩個音'), ('𓈖', 'n', '水波'), ('𓇋', 'i', '蘆葦葉'), ('𓋴', 's', '折起來的布')])
 + '<h4>1/6 吉薩：胡夫</h4>' + name(KINGS['khufu'], 'kh－u－f－u', '胡夫，大金字塔的主人')
 + photo('khu', '阿拜多斯神廟的國王名單（不在我們的行程上）', '①kh ②f ③u。這裡只寫一隻鵪鶉，下面破損的地方看不清楚。')
 + '<h4>1/5 薩卡拉：烏納斯</h4>' + name(KINGS['unas'], 'wen－n－i－s', '烏納斯，第一位把經文刻在金字塔裡的法老')
 + photo('una', '薩卡拉・烏納斯金字塔內部（1900 年老照片）', '①野兔 ②水波 ③蘆葦葉 ④布。每隔一兩行就有他的名字，在墓室裡找野兔就對了。')
 + ul('<b>母音大多不寫</b>：我們唸的 e 是後人補上去的，方便唸而已。', '<b>野兔後面的水波不用再唸一次</b>：野兔本身就是 wen，水波只是提醒你結尾是 n，很像注音。', '<b>別搞混</b>：圓裡有橫紋的是 kh，中間一個點的是太陽。', '吉薩的金字塔外面幾乎沒有字，胡夫的名字要到博物館才比較容易看到。')
 + quiz([(f'這是誰？{qk("khufu")}', 'kh－u－f－u，<b>胡夫</b>。'), (f'左邊和右邊，哪個是太陽？{qr("𓐍 𓇳")}', '<b>右邊</b>是太陽。左邊有橫紋，唸 kh。'), ('進到金字塔裡，看到王名框裡第一個是野兔，是誰？', '<b>烏納斯</b>，1/5 在薩卡拉。')]))

day(3, '12/27', '圖坦卡門', lambda:
 signs([('𓏠', 'men', '擺著棋子的棋盤'), ('𓏏', 't', '小麵包'), ('𓋾', '統治者', '唸 heqa，畫的是彎頭權杖')])
 + ul(f'<b>先認出阿蒙神</b>：蘆葦葉 i、棋盤 men、水波 n，合起來是 Imen，也就是「阿蒙」。{qr("𓇋 𓏠/𓈖")}', '<b>神的名字要寫在最前面</b>，表示尊敬，但不一定先唸。所以牆上先看到阿蒙，唸的時候放到最後。')
 + '<h4>1/9 大埃及博物館：圖坦卡門</h4>' + name(KINGS['tut'], 'tut－ankh－amun', '圖坦卡門，「阿蒙活生生的形象」')
 + photo('tut', '圖坦卡門墓出土的王名框形盒蓋', '鵪鶉臉朝右，從右邊讀：①i ②men ③n（阿蒙）④t ⑤u ⑥t（圖坦）⑦生命。⑧是頭銜「南方赫里奧波里斯的統治者」，指的是盧克索一帶。')
 + quiz([(f'這是哪一位神？{qr("𓇋 𓏠/𓈖")}', '<b>阿蒙</b>。'), ('阿蒙明明最後才唸，為什麼寫在最前面？', '因為祂是神，<b>寫在最前面表示尊敬</b>。'), (f'這是誰？{qk("tut")}', '<b>圖坦卡門</b>。最好認的是 t－u－t 加上「生命」。')]))

day(4, '12/28', '拉美西斯和奈菲爾塔利', lambda:
 signs([('𓄟', '生', '唸 mes，三張綁在一起的狐狸皮'), ('𓄤', '美、好', '唸 nefer，心臟連著氣管'), ('𓅐', '穆特女神、母親', '唸 mut，禿鷲'), ('𓈘', '所愛的', '唸 mer 或 mery，畫的是水道'), ('𓂋', 'r', '嘴巴')])
 + '<h4>1/10 阿布辛貝大神殿：拉美西斯</h4>' + name(KINGS['ram'], 'ra－mes－s－s', '拉美西斯，「拉神生了他」')
 + photo('abu', '阿布辛貝・大神殿入口的王名框', '①拉神，頭上頂著太陽 ②阿蒙神，頭上兩根高羽毛 ③所愛的 ④mes ⑤兩個 s。完整是「拉美西斯，阿蒙所愛」。太陽和阿蒙在這裡改畫成坐著的神。')
 + '<h4>1/10 阿布辛貝小神殿：奈菲爾塔利</h4>' + name(KINGS['nfr'], 'nefer－t－i－r－i，mery－en－mut', '奈菲爾塔利，「穆特女神所愛」')
 + photo('nfc', '奈菲爾塔利墓壁畫（大都會博物館的臨摹本）', '①穆特女神，又是神寫在最前面 ②nefer ③i、t、r、i，跟 ② 合起來是奈菲爾塔利 ④所愛的。', cls='nar')
 + quiz([(f'這是誰？{qk("ram")}', 'ra－mes－s－s，<b>拉美西斯</b>。'), (f'這個符號是什麼意思？{tile("𓄤", "q")}', '<b>美、好</b>（nefer）。奈菲爾塔利、娜芙蒂蒂的名字都有它。'), ('在小神殿看到王名框裡有一隻禿鷲，是誰？', '<b>奈菲爾塔利</b>，禿鷲是穆特女神。')]))

day(5, '12/29', '伊西絲和托勒密', lambda:
 signs([('𓊨', '伊西絲', '唸 aset，畫的是王座'), ('𓆇', '女性', '蛋，常跟小麵包 t 一起放在女神、王后名字後面'), ('𓆓 𓌃', '某某說：', '眼鏡蛇加手杖，後面是神說的話'), ('𓊪', 'p', '小凳子'), ('𓍯', 'o', '繩圈'), ('𓃭', 'l', '趴著的獅子'), ('𓅓', 'm', '貓頭鷹')])
 + '<h4>1/10 菲萊神廟：伊西絲</h4>'
 + photo('isi', '奈菲爾塔利墓壁畫裡的伊西絲（大都會博物館的臨摹本）', '①眼鏡蛇和手杖：「說」②王座：伊西絲 ③t 和蛋：女性。整行是「伊西絲說：」。菲萊是伊西絲的神廟，到處找得到這個王座。', cls='nar')
 + '<h4>1/10 菲萊、1/13 丹德拉：托勒密</h4>' + name(KINGS['ptol'], 'p－t－o－l－m－i－s', '托勒密，希臘人的王朝，共有十幾位同名的國王')
 + photo('den', '丹德拉神廟・右邊那個王名框', '①p ②t ③o ④l ⑤m ⑥兩片蘆葦葉 i ⑦s。這位是托勒密十五世凱撒里昂，克麗奧佩脫拉和凱撒的兒子。', cls='nar')
 + ul('<b>外國名字最好讀</b>：希臘名字不是埃及話，只能一個音一個音拼，正好照著唸。')
 + quiz([('這是菲萊神廟的王名框，是誰？看最上面兩個和那隻獅子。' + '<span class="qimg"><img src="hz_phi.jpg" alt="菲萊神廟的王名框"></span>', '<b>托勒密</b>。最上面是 p 和 t，下面有獅子 l，最後是兩片蘆葦葉和 s。（照片：<a href="https://commons.wikimedia.org/wiki/File:Cartouche_Ptolemy_II_Philae.jpg" target="_blank" rel="noopener">Olaf Tausch、JMCC1／CC BY 3.0</a>，有裁切）'),
         (f'這是哪一位神？{qr("𓊨 𓏏/𓆇")}', '<b>伊西絲</b>。王座是她，後面的 t 和蛋表示女性。'), (f'看到這兩個，後面會接什麼？{qr("𓆓 𓌃")}', '接<b>說話的神</b>和祂說的話。')]))

day(6, '12/30', '圖特摩斯和哈特謝普蘇特', lambda:
 signs([('𓅝', '托特神', '唸 thut，朱鷺'), ('𓆣', '形成、誕生', '唸 kheper，聖甲蟲'), ('𓄂', '最前面的', '唸 hat，獅子的前半身'), ('𓁦', '瑪特女神、真理', '唸 maat，頭上一根羽毛'), ('𓂓', '生命力', '唸 ka，舉起的兩隻手')])
 + ul('<b>法老有兩個王名框</b>：一個是出生時的本名，一個是登基時取的名字。同名的法老要看登基名才分得出是第幾世。', '<b>太陽寫在前面，但最後才唸</b>，跟阿蒙一樣是表示尊敬。')
 + '<h4>1/11 卡納克：圖特摩斯三世</h4>' + name(KINGS['thut'], 'thut－mes', '本名：圖特摩斯，「托特神所生」')
 + photo('thu2', '卡納克神廟', '①朱鷺 ②mes ③nefer ④聖甲蟲。③④是加上去的美稱「形象美好」。', cls='nar')
 + name(KINGS['men'], 'men－kheper－ra', '登基名：圖特摩斯三世')
 + photo('men', '哈特謝普蘇特神殿的浮雕（現在在柏林新博物館）', '①太陽 ②棋盤 ③聖甲蟲。')
 + '<h4>1/11 卡納克、1/12 哈特謝普蘇特神殿：女法老</h4>' + name(KINGS['maat'], 'maat－ka－ra', '登基名：哈特謝普蘇特')
 + photo('hat2', '卡納克神廟・哈特謝普蘇特方尖碑', '她的本名：①阿蒙 ②擁抱 ③最前面的 ④貴婦。合起來是「阿蒙所擁抱的、貴婦之首」，哈特謝普蘇特。', cls='nar')
 + quiz([(f'這是哪位法老？{qk("men")}', '<b>圖特摩斯三世</b>，men－kheper－ra。'), (f'照「拉神生了他」的方法，這個怎麼讀？{qr("𓅝 𓄟 𓋴")}', '<b>圖特摩斯</b>，托特神所生。'), (f'在女王神殿看到這個，是誰？{qk("maat")}', '<b>哈特謝普蘇特</b>。她的王名框很多被後來的法老鑿掉，找到完整的算幸運。')]))

day(7, '12/31', '王名前後的頭銜', lambda:
 signs([('𓇓 𓆤', '上下埃及之王', '莎草加蜜蜂，後面接登基名'), ('𓎟 𓇾/𓇾', '兩地之主', '籃子是「主人」，兩條地是上下埃及'), ('𓏙 𓋹', '被賜予生命', '尖麵包是「給」，放在王名後面'), ('𓄊', '強大', '唸 user，胡狼頭權杖'), ('𓍉', '挑選', '唸 setep，木工的錛子')])
 + ul('<b>莎草＋蜜蜂</b>後面是登基名，<b>鴨子＋太陽</b>後面是本名。', '拉美西斯二世的登基名是「拉神的真理強大，拉神所選」。叫拉美西斯的法老有 11 位，看到這個框才確定是二世。')
 + name(KINGS['usr'], 'user－maat－ra，setep－en－ra', '拉美西斯二世的登基名', before='𓇓 𓆤', after='𓏙 𓋹')
 + photo('kar', '卡納克神廟・還留著顏色的天花板', '①上下埃及之王 ②太陽 ③強大、瑪特 ④拉神所選 ⑤被賜予生命。蜜蜂臉朝左，從左邊讀。')
 + '<p class="hread">整句：「上下埃及之王，<b>拉美西斯二世</b>，被賜予生命。」</p>'
 + quiz([(f'這後面接的是哪個名字？{qr("𓇓 𓆤")}', '<b>登基名</b>。它的意思是「上下埃及之王」。'), (f'這兩個放在王名後面，是什麼意思？{qr("𓏙 𓋹")}', '<b>被賜予生命</b>。'), ('想知道牆上是第幾世的拉美西斯，要看哪個框？', '看<b>莎草和蜜蜂後面</b>的登基名。')]))

day(8, '1/1', '墓室裡常見的字', lambda:
 signs([('𓁹', '眼睛', '跟王座放在一起，就是奧西里斯'), ('𓊨 𓁹', '奧西里斯', '冥王；放在名字前面，表示這個人過世了'), ('𓌳/𓐙 𓂝/𓊤', '真言者', '唸 maa-kheru，通過審判、說話真實的人，也就是已故的人')])
 + ul('<b>王座單獨出現是伊西絲</b>，加上眼睛就是她的丈夫奧西里斯。', '<b>墓裡的名字常見寫法</b>：奧西里斯＋頭銜＋名字＋真言者，很像中文墓碑上的「故」。')
 + '<h4>1/12 帝王谷：塞提一世墓 KV17</h4>'
 + photo('set', '塞提一世墓的彩繪石柱（這塊現在在柏林新博物館）', '①眼睛加②王座：奧西里斯 ③國王 ④登基名 men－maat－ra ⑤太陽神之子 ⑥本名塞提。整句是「奧西里斯國王 men－maat－ra，太陽神之子塞提」。')
 + '<h4>王后墓也一樣</h4>'
 + photo('nef', '奈菲爾塔利墓，她正在下棋（王后谷，不在行程上）', '從右邊讀：①奧西里斯 ②兩地的女主人 ③奈菲爾塔利 ④真言者。')
 + quiz([(f'這是哪一位神？{qr("𓊨 𓁹")}', '<b>奧西里斯</b>。'), ('只有王座、沒有眼睛，是誰？', '<b>伊西絲</b>。'), (f'名字後面接這一組，代表什麼？{qr("𓌳/𓐙 𓂝/𓊤")}', '<b>真言者</b>，這個人已經過世了。')]))

day(9, '1/2', '哈托爾和克麗奧佩脫拉', lambda:
 signs([('𓉡', '哈托爾', '方框是房子，裡面一隻老鷹：「荷魯斯的家」'), ('𓈎', 'q 或 k', '山坡'), ('𓄿', 'a', '禿鷲（埃及兀鷲），背比較直'), ('𓂧', 'd', '手')])
 + '<h4>1/13 丹德拉：哈托爾</h4>'
 + photo('hth', '奈菲爾塔利墓的壁畫', '框起來的就是哈托爾的名字。丹德拉是她的神廟，看到方框裡有老鷹就是她。', cls='nar')
 + '<h4>1/13 丹德拉：克麗奧佩脫拉</h4>' + name(KINGS['cleo'], 'q－l－a－o－p－d－r－a', '克麗奧佩脫拉，最後的 t 和蛋表示女性')
 + photo('cle', '康翁波神廟・克麗奧佩脫拉三世', '①q ②l ③a ④o ⑤p ⑥d ⑦r ⑧a ⑨⑩女性。埃及豔后是七世，同一個名字，寫法差不多，有時會多一兩個符號。')
 + ul('丹德拉神廟後面的外牆上，有克麗奧佩脫拉七世和兒子凱撒里昂的大浮雕，可以在人像旁邊找找看<b>獅子和兩隻禿鷲</b>。')
 + quiz([(f'這是哪一位神？{tile("𓉡", "q")}', '<b>哈托爾</b>。'), (f'這是誰？{qk("cleo")}', '<b>克麗奧佩脫拉</b>。'), ('王名框最後有小麵包和蛋，代表什麼？', '這是<b>女性</b>的名字。')]))

day(10, '1/3', '讀完整的一段牆', lambda:
 '<h4>現場照這四步</h4><ol><li>找王名框。</li><li>看臉朝哪邊，決定從哪邊讀。</li><li>看框前面：莎草加蜜蜂是登基名，鴨子加太陽是本名。</li><li>抓最好認的符號，對照下面的速查表。</li></ol>'
 + photo('pil', '阿布辛貝・大神殿的門柱', '從上往下讀。先自己讀讀看，①②③ 各是什麼？')
 + quiz([('①第一個框是誰的什麼名？', f'{qk("usr")}<b>拉美西斯二世的登基名</b>，user－maat－ra，setep－en－ra。'), ('②兩個框中間的鴨子和太陽是什麼？', '<b>太陽神之子</b>。'),
         ('③第二個框是誰？', f'{qk("ram")}<b>拉美西斯</b>，前面還有「阿蒙所愛」。太陽和阿蒙一樣改畫成坐著的神。'), ('整段連起來是什麼意思？', '「拉美西斯二世（登基名），<b>太陽神之子，拉美西斯，阿蒙所愛</b>。」你讀懂一整根柱子了。')]))

TABLE = [('1/5', '薩卡拉', 'unas', '烏納斯', '野兔'), ('1/6', '吉薩', 'khufu', '胡夫', '有橫紋的圓、兩隻鵪鶉'), ('1/9', '大埃及博物館', 'tut', '圖坦卡門', 't－u－t 加生命'),
 ('1/10', '阿布辛貝', 'ram', '拉美西斯', '太陽、狐狸皮、兩個 s'), ('1/10', '阿布辛貝', 'usr', '拉美西斯二世登基名', '太陽、胡狼頭權杖、瑪特'), ('1/10', '小神殿', 'nfr', '奈菲爾塔利', 'nefer、禿鷲'), ('1/10', '菲萊', 'ptol', '托勒密', 'p、t、獅子'),
 ('1/11', '卡納克', 'men', '圖特摩斯三世登基名', '太陽、棋盤、聖甲蟲'), ('1/12', '女王神殿', 'maat', '哈特謝普蘇特登基名', '太陽、瑪特、兩隻手'), ('1/13', '丹德拉', 'cleo', '克麗奧佩脫拉', '獅子、兩隻禿鷲')]
GODS_T = [('𓇳', '拉（太陽）'), ('𓇋 𓏠/𓈖', '阿蒙'), ('𓊨', '伊西絲'), ('𓊨 𓁹', '奧西里斯'), ('𓉡', '哈托爾'), ('𓅝', '托特'), ('𓅐', '穆特'), ('𓁦', '瑪特')]
PHRASE_T = [('𓅭 𓇳', '太陽神之子（接本名）'), ('𓇓 𓆤', '上下埃及之王（接登基名）'), ('𓎟 𓇾/𓇾', '兩地之主'), ('𓏙 𓋹', '被賜予生命'), ('𓆓 𓌃', '某某說：'), ('𓌳/𓐙 𓂝/𓊤', '真言者（已故）')]
def lookup():
    t = '<div class="hlook">' + ''.join(f'<div class="hl"><span class="hd">{d}<small>{p}</small></span>{cart(KINGS[k])}<span class="hn"><b>{n}</b><small>找：{f}</small></span></div>' for d, p, k, n, f in TABLE) + '</div>'
    f = lambda L: '<div class="hmini">' + ''.join(f'<div>{row(g)}<span>{m}</span></div>' for g, m in L) + '</div>'
    return t, f(GODS_T), f(PHRASE_T)
def render_pdf(css, base):
    """手機尺寸的 PDF 用 HTML（答案集中放在最後）"""
    global PDF
    PDF = True; ANS.clear(); used.clear()
    t, g, p = lookup()
    toc = ''.join(f'<li><a href="#p{n}"><b>第 {n} 天</b><span>{d}</span>{ti}</a></li>' for n, d, ti, _ in DAYS)
    days = ''.join(f'<section class="pg" id="p{n}"><header><small>第 {n} 天・{d}</small><h1>{ti}</h1></header>{b()}</section>' for n, d, ti, b in DAYS)
    ans = ''.join(f'<h3>第 {n[0]} 天</h3><ol class="pa">' + ''.join(f'<li>{x}</li>' for x in a) + '</ol>' for n, a in zip(DAYS, ANS))
    body = (f'<section class="cover"><div class="cv">{cart(KINGS["ram"], before="𓅭 𓇳", after="𓏙 𓋹")}</div><h1>聖書體速成</h1><p>一天 10 分鐘，10 天認得牆上的王名</p><small>噗嚨共勇闖埃及・2027</small></section>'
            f'<section class="pg"><header><h1>每天學什麼</h1></header><ul class="toc">{toc}<li><a href="#look"><b>速查表</b>現場對照用</a></li><li><a href="#ans"><b>測驗答案</b></a></li></ul><p class="nt">符號的顏色是為了好認，現場大多褪色了。拼音是現代人的唸法。同一個名字在不同牆上常會多幾個或少幾個符號，這裡用最常見的寫法。</p></section>'
            + days + f'<section class="pg" id="look"><header><small>現場速查表</small><h1>每一站找誰</h1></header>{t}</section><section class="pg"><header><small>現場速查表</small><h1>神的名字</h1></header>{g}</section><section class="pg"><header><small>現場速查表</small><h1>頭銜和祝福語</h1></header>{p}</section>'
            f'<section class="pg" id="ans"><header><h1>測驗答案</h1></header>{ans}</section>')
    out = f'<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><title>聖書體速成</title><base href="{base}"><style>{css}</style></head><body>{defs()}{body}</body></html>'
    PDF = False
    return out
def render(pdf=False):
    used.clear(); o = ''
    intro = '<p>一天 10 分鐘，出發前 10 天學會認王名、神名和常見的祝福語。整面牆讀不完沒關係，神廟牆上重複最多的就是這些字。</p><p class="hint">符號的顏色是為了好認，現場大多褪色了。拼音是現代人的唸法。</p><p><a class="btn" href="hiero.pdf" download="聖書體速成.pdf">下載 PDF</a></p>'
    t, g, p = lookup()
    look = ('<h2 id="look">現場速查表</h2>' + ''.join(f'<details class="card"><summary>{a}</summary>{b}</details>' for a, b in (('每一站找誰', t), ('神的名字', g), ('頭銜和祝福語', p))))
    days = '<h2>每天 10 分鐘</h2>' + ''.join(f'<details class="card hday" id="day{n}"><summary>第 {n} 天（{d}）：{ti}</summary>{b()}</details>' for n, d, ti, b in DAYS)
    src = ('<details class="card"><summary>資料來源</summary><ul><li>牆上照片來自 Wikimedia Commons，作者和授權寫在每張照片下面。</li>'
           '<li>彩色符號用 Noto Sans Egyptian Hieroglyphs 字型的輪廓上色。</li><li>同一個名字在不同牆上常會多幾個或少幾個符號，排法也會變，這裡用最常見的寫法。</li></ul></details>')
    body = intro + days + look + src
    return defs() + body
def write_carts(out):
    for k in KINGS:
        open(f'{out}/hz_c_{k}.svg', 'w', encoding='utf-8').write(cart(KINGS[k], inline=True).replace(' class="hcart"', ''))
