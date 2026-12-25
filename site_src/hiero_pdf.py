"""產生 site_src/hiero.pdf（先跑 build.py 不需要；直接執行即可）"""
import asyncio, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import hiero_part as hp
CSS = '''
@page{size:108mm 192mm;margin:9mm 8mm 11mm;background:#fbf3df;@bottom-center{content:counter(page);font:9pt "Noto Serif CJK TC";color:#a08a5a}}
@page:first{margin:0;@bottom-center{content:none}}
*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;color:#2a2114;font:11pt/1.65 "Noto Sans CJK TC",sans-serif}
.cover{height:192mm;background:#0e1430;color:#f1d27a;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:10mm;break-after:page}
.cover .cv{background:#f8eed6;border-radius:5mm;padding:7mm 5mm;margin-bottom:12mm;width:100%}.cover svg{width:100%;height:auto}
.cover h1{font:700 30pt/1.2 "Noto Serif CJK TC";margin:0 0 4mm}.cover p{font-size:12.5pt;margin:0 0 20mm;color:#f3e6c4}.cover small{color:#b9a36a;font-size:10pt}
.pg{break-before:page}.cover+.pg{break-before:auto}
header{border-bottom:.6mm solid #c9a44c;margin:0 0 4mm;padding-bottom:2mm;break-after:avoid}header small{color:#8a2f1c;font-weight:700;font-size:10pt}header h1{font:700 18pt/1.35 "Noto Serif CJK TC";margin:0;color:#1c2140}
header.h2{margin-top:8mm}
h4,h3{font:700 13pt/1.5 "Noto Serif CJK TC";color:#1c2140;margin:5mm 0 2mm;break-after:avoid}
ul,ol{margin:2mm 0;padding-left:5.5mm}li{margin:1.4mm 0;break-inside:avoid}
a{color:#7a5a12}
.toc{list-style:none;padding:0}.toc a{display:flex;gap:3mm;text-decoration:none;color:#2a2114;border-bottom:.2mm solid #dcc58c;padding:1.7mm 0}.toc b{color:#8a2f1c;flex:none;min-width:17mm}.toc span{color:#8b7a55;min-width:12mm}
.nt{font-size:9.5pt;color:#6a5836}
.hsigns{display:grid;grid-template-columns:repeat(3,1fr);gap:2.2mm;margin:2mm 0 4mm}
.hs,.hname,.hmini div,.hl,.qk,svg.hg.q{background:#fff9ea;border:.25mm solid #d9bd78;border-radius:2.5mm}
.hs{padding:2mm 1.5mm;text-align:center;break-inside:avoid}.hs svg{height:17mm;max-width:100%;display:block;margin:0 auto}
.hs b{display:block;font:700 11.5pt/1.35 "Noto Serif CJK TC"}.hs span{font-size:8.6pt;line-height:1.4;color:#6a5836;display:block}
.hname{padding:3.5mm;margin:2mm 0 3mm;text-align:center;break-inside:avoid}.hname svg{height:19mm;width:auto;max-width:100%}
.hname p{margin:1.5mm 0 0;line-height:1.45}.hname b{display:block;font:700 12pt/1.4 "Noto Serif CJK TC";color:#8a2f1c}.hname span{font-size:10pt}
.hph{margin:3mm 0;break-inside:avoid}.hbox{position:relative;border-radius:2.5mm;overflow:hidden;margin:0 auto}.hbox img{width:100%;height:100%;display:block}
.hbox i{position:absolute;border:.6mm solid #ffe08a;border-radius:1.5mm;box-shadow:0 0 0 .3mm rgba(10,12,28,.8)}
.hbox i b{position:absolute;left:-.6mm;top:-.6mm;min-width:4.6mm;background:#ffe08a;color:#14110a;font:700 8.5pt/4.6mm sans-serif;text-align:center;border-radius:1.5mm 0 1.5mm 0;font-style:normal}.hbox i b.r{left:auto;right:-.6mm;border-radius:0 1.5mm 0 1.5mm}
figcaption{font-size:10pt;line-height:1.55;margin-top:1.5mm}figcaption>b{display:block;color:#8a2f1c;font-family:"Noto Serif CJK TC"}.cr{display:block;font-size:7.8pt;color:#8b7a55}
.h2col{display:grid;grid-template-columns:1fr 1fr;gap:3mm;break-inside:avoid}
.hread{border-left:.8mm solid #c9a44c;padding-left:3mm}
.qk{display:block;width:fit-content;max-width:100%;padding:1.5mm 2.5mm;margin:1mm 0}.qk svg{height:12mm;width:auto;max-width:100%;display:block}
svg.hg.q{display:block;width:15mm;height:15mm;margin:1mm 0}.qimg img{width:34mm;border-radius:2mm;display:block;margin:1.5mm 0}
.hlook{display:grid;gap:1mm}.hl{display:grid;grid-template-columns:17mm 1fr 33mm;gap:2mm;align-items:center;padding:.7mm 2mm;break-inside:avoid}
.hl svg{height:10.5mm;width:auto;max-width:100%;display:block}.hl b,.hd{font:700 10pt/1.3 "Noto Serif CJK TC";display:block}.hd{color:#8a2f1c}.hl small{display:block;font:8pt/1.35 "Noto Sans CJK TC";color:#6a5836}
.hmini{display:grid;grid-template-columns:1fr 1fr;gap:2mm}.hmini div{text-align:center;padding:2mm;font-size:9.5pt;line-height:1.35;break-inside:avoid}.hmini svg{height:12mm;display:block;margin:0 auto 1mm;max-width:100%}
.pa li,.pq li{margin:1.4mm 0}.pqw{break-inside:avoid}.pqw .qk svg{height:10mm}.pqw svg.hg.q{width:12mm;height:12mm}
'''
async def main():
    from playwright.async_api import async_playwright
    h = hp.render_pdf(CSS, 'file://' + H + '/')
    # 直式照片限制高度，避免一張佔滿一頁
    import re
    def lim(m):
        w, hh = int(m.group(1)), int(m.group(2))
        return f'style="aspect-ratio:{w}/{hh};width:min(100%,{84 * w / hh:.1f}mm)"'
    h = re.sub(r'style="aspect-ratio:(\d+)/(\d+)"', lim, h)
    open('/tmp/hiero_pdf.html', 'w', encoding='utf-8').write(h)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg = await b.new_page()
        await pg.goto('file:///tmp/hiero_pdf.html'); await pg.wait_for_timeout(800)
        await pg.pdf(path=f'{H}/hiero.pdf', prefer_css_page_size=True, print_background=True, outline=True, tagged=True); await b.close()
asyncio.run(main())
