"""王冠與符號的圖示、實景照片（符號頁與一頁看懂共用）"""
import urllib.parse
CR = {  # 照片: (作者／授權, Commons 檔名)
 'white': ('Gérard Ducher／CC BY-SA 2.5', 'GD-EG-Louxor-114-2.JPG'),
 'red': ('Iry-Hor／CC BY-SA 3.0', 'Mentuhotep Closeup.jpg'),
 'double': ('Chuck Siefke／CC BY 2.0', 'C002 Egypt 1983 Tomb of Horemhab in the Valley of the Kings (282 of 560) (6509471231).jpg'),
 'blue': ('Jon Bodsworth', 'Akhenaten with blue crown.jpg'),
 'shuty': ('Siren-Com／公有領域', 'Amon protégeant Toutânkhamon 2019-04-12.jpg'),
 'nemes': ('Mark Fischer／CC BY-SA 2.0', 'King Tut Burial Mask.jpg'),
 'narmer': ('公有領域', 'Narmer Palette.jpg'),
 'sema': ('Rémih／CC BY-SA 3.0', 'Hâpy Sema-Taouy Abou Simbel.JPG'),
 'khop': ('Dbachmann／CC BY-SA 3.0', 'Khopesh.jpg'),
 'rekh': ('Sarah C. Murray／CC BY-SA 2.0', 'Ramesses III Rekhyt bird tile.jpg'),
 'pyr': ('公有領域', 'Stone pyramidion of Middle Kingdom pharaoh Amenemhat III.jpg'),
 'ouro': ('Djehouty／CC BY-SA 4.0', None),
}
# 卡片名稱開頭: (圖示, 照片, 照片說明)
SYM = {
 '白冠': ('white', 'white', '戴白冠的法老頭像，盧克索博物館'),
 '紅冠': ('red', 'red', '孟圖霍特普二世坐像，紅色還在，開羅的埃及博物館'),
 '紅白雙冠': ('double', 'double', '荷魯斯戴雙冠，外面紅、裡面白。帝王谷 KV57 霍倫海布墓'),
 '藍冠': ('blue', 'blue', '戴藍冠的阿肯那頓'),
 '雙羽冠': ('shuty', 'shuty', '阿蒙神，前面是圖坦卡門，羅浮宮'),
 '法老頭巾': ('nemes', 'nemes', '圖坦卡門的黃金面具，1/9 看得到'),
 '有翅膀的太陽盤': ('sun', None, ''),
 '兩地統一': ('sema', 'sema', '阿布辛貝巨像的王座側面，1/10 看得到'),
 '鐮形劍': ('khop', 'khop', '鑲著花紋的鐮形劍實物'),
 '瑞克特鳥': ('rekh', 'rekh', '拉美西斯三世宮殿的彩色磚，在盧克索西岸的哈布城'),
 '原始之丘': ('pyr', 'pyr', '阿蒙涅姆赫特三世金字塔最頂端的那塊石頭，形狀就在模仿原始之丘'),
 '銜尾蛇': ('ouro', 'ouro', '圖坦卡門的鍍金聖龕：蛇繞著頭圍成一圈，咬住自己的尾巴'),
}
def url(f): return 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(f)
def cr(k):
    a, f = CR[k]
    return f'<span class="cr">照片：' + (f'<a href="{url(f)}" target="_blank" rel="noopener">{a}</a>' if f else a) + '（有裁切）</span>'
def find(name):
    for k in sorted(SYM, key=len, reverse=True):
        if name.startswith(k): return SYM[k]
def fig(k, title, cap, cls=''):
    return f'<figure class="cwf {cls}"><img src="gd_p_{k}.jpg" alt="{title or cap}" loading="lazy"><figcaption>' + (f'<b>{title}</b>' if title else '') + f'{cap}{cr(k)}</figcaption></figure>'
def trio():
    return ('<div class="cw3">' + fig('white', '白冠', '上埃及，南邊') + '<i>＋</i>' + fig('red', '紅冠', '下埃及，北邊') + '<i>＝</i>' + fig('double', '雙冠', '兩邊都歸他管') + '</div>')
def unity(full=True):
    s = ('<p>尼羅河由南往北流，所以<b>南邊叫上埃及、北邊叫下埃及</b>，跟地圖的上下相反。大約西元前 3100 年，南邊的王打下北邊，合成一個國家，兩頂王冠也疊成一頂。</p>' + trio())
    if full:
        s += ('<div class="cw2">' + fig('narmer', '最早的證據：納爾邁石板', '同一位國王，左邊那面戴白冠打敵人，右邊那面最上排戴紅冠巡視戰場。約西元前 3100 年。', 'w')
              + fig('sema', '王座上的「兩地統一」', '兩位尼羅河神拉著蓮花和紙莎草，綁在中間的柱子上。1/10 阿布辛貝巨像的王座側面。', 'w') + '</div>'
              + '<table class="cwt"><thead><tr><th></th><th>上埃及（南）</th><th>下埃及（北）</th></tr></thead><tbody><tr><td>王冠</td><td>白冠</td><td>紅冠</td></tr><tr><td>植物</td><td>蓮花</td><td>紙莎草</td></tr><tr><td>王名前的符號</td><td>莎草</td><td>蜜蜂</td></tr><tr><td>守護女神</td><td>禿鷹</td><td>眼鏡蛇</td></tr></tbody></table>'
              + '<p><b>1/10 阿布辛貝大柱廳</b>：兩排拉美西斯二世立像，南邊那排戴白冠，北邊那排戴雙冠。</p>')
    return s
