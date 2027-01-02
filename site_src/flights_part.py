# flight data and card renderer (exec'd from build.py)
FLIGHTS = [
 dict(d='2027-01-04', no='EY 899', air='阿提哈德', kind='國際線', fr=('台北 桃園', 'TPE', '第 2 航廈', '18:40'), to=('阿布達比', 'AUH', 'Terminal A', '1/5 00:30'),
      dur='9 小時 50 分', bag='手提 7 kg；託運總共 40 kg、單件上限 32 kg。但國內線只能一件 23 kg，去程打包以 23 kg 為準', ref='7BMPJH', note='Value 票種，不可轉讓、不可退。'),
 dict(d='2027-01-05', no='EY 711', air='阿提哈德', kind='國際線', fr=('阿布達比', 'AUH', 'Terminal A', '02:45'), to=('開羅', 'CAI', '第 2 航廈', '04:50'),
      dur='4 小時 5 分', bag='同上：去程打包以一件 23 kg 為準', ref='7BMPJH', note='轉機約 2 小時 15 分。落地後辦落地簽、買 SIM 卡、換錢。'),
 dict(d='2027-01-09', no='MS 86', air='埃及航空 EgyptAir', kind='國內線', fr=('開羅', 'CAI', '第 3 航廈', '19:05'), to=('亞斯文', 'ASW', '', '20:30'),
      dur='1 小時 25 分', bag='託運 1 件 23 kg（長寬高合計 158 cm 內）', ref='XCKQTS', fare='8,739 埃鎊（5,404 台幣）',
      note='開羅國內線在第 3 航廈，不是國際線落地的第 2 航廈。週六傍晚塞車，提早 3 小時、16:00 前到機場。'),
 dict(d='2027-01-14', no='SM 117', air='Air Cairo', kind='國內線', fr=('洪加達', 'HRG', '第 2 航廈', '15:05'), to=('沙姆沙伊赫', 'SSH', '第 2 航廈', '15:55'),
      dur='50 分', bag='託運 1 件 23 kg，超過的每公斤另外收費', ref='7J5ETZ', fare='4,796.70 埃鎊（2,966 台幣）',
      note='票上註明國內線從 Hall（國內線大廳）出發；改票、沒搭到（no-show）都要收費。可用 Air Cairo 官網或 App 線上報到。落地後坐車到達哈布（約 1–1.5 小時），飯店協助叫車，4 人一台共 42 美金；到飯店再付美金現金給助理 Ahmed，不要付給司機。'),
 dict(d='2027-01-20', no='MS 23', air='埃及航空 EgyptAir', kind='國內線', fr=('沙姆沙伊赫', 'SSH', '第 2 航廈', '11:05'), to=('開羅', 'CAI', '第 3 航廈', '12:05'),
      dur='1 小時', bag='託運 1 件 23 kg（長寬高合計 158 cm 內）', ref='XD7QMA', fare='6,671 埃鎊（4,125 台幣）',
      note='落地後直接去科普特開羅（懸空教堂等約 16:00 關），傍晚再上莫卡塔姆山的洞穴教堂。'),
 dict(d='2027-01-21', no='EY 714', air='阿提哈德', kind='國際線', fr=('開羅', 'CAI', '第 2 航廈', '13:50'), to=('阿布達比', 'AUH', 'Terminal A', '19:15'),
      dur='3 小時 25 分', bag='手提 7 kg；託運總共 40 kg、單件上限 32 kg（整趟只有這段能放到 32 kg）', ref='7BMPJH', note='和去程同一張票。這是整趟唯一可以放到單件 32 kg 的一段，最後幾天在開羅買的東西可以在這時候裝。報到時請櫃台把行李直接掛到桃園（TPE），並一次拿到兩張登機證。'),
 dict(d='2027-01-21', no='EY 898', air='阿提哈德', kind='國際線', fr=('阿布達比', 'AUH', 'Terminal A', '20:50'), to=('台北 桃園', 'TPE', '第 2 航廈', '1/22 09:00'),
      dur='8 小時 10 分', bag='和上一段同一張票，行李直接掛到桃園的話，中間不用領', ref='7BMPJH', note='在阿布達比轉機約 1 小時 35 分，同一個 Terminal A。時間不長，下飛機先去找登機門。'),
]
FL_BY_DATE = {}
for _f in FLIGHTS:
    FL_BY_DATE.setdefault(_f['d'], []).append(_f)


def flight_card(f):
    mo, dd = int(f['d'][5:7]), int(f['d'][8:10])

    def end(x, cls):
        term = '<i>' + html.escape(x[2]) + '</i>' if x[2] else ''
        return ('<div class="fl-end ' + cls + '"><b>' + html.escape(x[3]) + '</b><span class="code">' + x[1]
                + '</span><span>' + html.escape(x[0]) + '</span>' + term + '</div>')
    facts = [('時間', f['dur']), ('行李', f['bag']), ('訂位代號', f['ref'])]
    if f.get('fare'):
        facts.append(('票價（每人）', f['fare']))
    rows = ''.join('<div><dt>' + k + '</dt><dd>' + html.escape(v) + '</dd></div>' for k, v in facts)
    return ('<article class="fl" id="fl' + f['d'][5:7] + f['d'][8:10] + ('b' if f is not FL_BY_DATE[f['d']][0] else '') + '" data-t="' + html.escape(f'{mo}/{dd} ' + f['no'] + ' ' + f['fr'][0] + ' → ' + f['to'][0]) + '"><header><span class="fl-date">' + f'{mo}/{dd}' + '</span><b>' + html.escape(f['no'])
            + '</b><span class="fl-air">' + html.escape(f['air']) + '</span><em class="fl-kind">' + f['kind'] + '</em></header>'
            + '<div class="fl-route">' + end(f['fr'], 'from') + '<div class="fl-mid">' + ic('plane') + '<span></span></div>'
            + end(f['to'], 'to') + '</div><dl class="fl-facts">' + rows + '</dl>'
            + '<p class="fl-note">' + ic('scarab') + '<span>' + html.escape(f['note']) + '</span></p></article>')


def flights_page():
    summ = ''.join('<li><b>' + f'{int(f["d"][5:7])}/{int(f["d"][8:10])}' + '</b>' + html.escape(f['no']) + '<span>'
                   + html.escape(f['fr'][0]) + ' → ' + html.escape(f['to'][0]) + '</span><em>' + html.escape(f['fr'][3]) + '<small>→ ' + html.escape(f['to'][3]) + '</small></em></li>'
                   for f in FLIGHTS)
    body = ('<div class="hero plain"><div class="hero-in"><p class="kicker">' + ic('plane') + 'FLIGHTS</p><h1>機票與航班</h1></div></div>'
            '<main class="wrap"><section class="wx-intro"><p>整趟 7 段航班：去回程的阿提哈德，加上 3 段埃及國內線。國內線每段的時間、航廈、行李都不一樣，出發前一天再看一次。</p>'
            '<ul class="fl-sum">' + summ + '</ul></section>'
            + '<section class="bagnote">' + sec('行李重量（重要）', 'scarab')
            + '<p>阿提哈德國際線可以託運<b>總共 40 kg、單件最多 32 kg</b>，但埃及國內線三段（1/9、1/14、1/20）都<b>只能託運一件 23 kg</b>。</p>'
            + '<p>所以<b>整趟行李都要以一件 23 kg 為準</b>打包，去程也一樣。只有最後一天 <b>1/21 開羅飛回台灣</b>，才可以放到單件 32 kg（總共 40 kg）。</p></section>'
            + sec('每一段', 'plane') + ''.join(flight_card(f) for f in FLIGHTS)
            + '<section>' + sec('國內線共同提醒', 'scarab')
            + '<ul class="plain-list"><li>埃及國內線常誤點，提早 2 小時到機場，落地後的行程別排太滿。</li>'
              '<li>埃及航空兩段：經濟艙託運 1 件 23 kg、長寬高合計 158 cm 內；退票要扣手續費；起飛前 24 小時以前可以改，也要付費。</li>'
              '<li>Air Cairo 那段：託運 23 kg 一件，超重每公斤加錢；改票、沒搭到都要收費。</li>'
              '<li>收據上只有一位旅客的名字，四個人的訂位代號可能不同，以各自的電子機票為準。</li></ul></section>'
            + divider()
            + '<nav class="pager"><a href="index.html" class="prev"><small>回到</small>目錄</a><a href="weather.html" class="next"><small>下一頁</small>天氣</a></nav></main>')
    open(f'{OUT}/flights.html', 'w', encoding='utf-8').write(shell('flights', '機票與航班', body))
