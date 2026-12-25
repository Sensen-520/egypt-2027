"""把網站的「一頁看懂」存成長圖 glance.jpg。先 build 一次，再跑這支，再 build 一次。用法：python3 glance_img.py <site 資料夾>"""
import asyncio, sys, os
from playwright.async_api import async_playwright
from PIL import Image
async def m():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 760, 'height': 900}, device_scale_factor=1.7)
        await pg.goto('file://' + os.path.abspath(sys.argv[1]) + '/glance.html'); await pg.wait_for_timeout(800)
        await pg.evaluate('''()=>{const g=document.getElementById('glshot').cloneNode(true);document.body.innerHTML='';document.body.style.cssText='background:#0b0d18;margin:0;padding:0';
          const m=document.createElement('main');m.className='content';m.id='L';m.style.cssText='padding:26px 28px 30px;margin:0;max-width:none;background:#0b0d18';
          m.innerHTML='<div style="font:700 34px var(--serif);color:#f1d27a;text-align:center">一頁看懂古埃及</div><div style="text-align:center;color:#a99d86;font-size:15px;margin-top:4px">噗嚨共勇闖埃及　2027/1/4–1/22</div>';
          m.append(g);const c=document.createElement('div');c.style.cssText='color:#8d836f;font-size:12px;margin-top:18px;text-align:center';c.textContent='神像圖：Jeff Dahl, Wikimedia Commons, CC BY-SA 4.0（有裁切）';m.append(c);document.body.append(m);
          m.querySelectorAll('button,.cwmore').forEach(e=>e.remove());m.querySelectorAll('summary').forEach(e=>e.style.position='static')}''')
        await pg.wait_for_timeout(500)
        await (await pg.query_selector('#L')).screenshot(path='/tmp/gl.png'); await b.close()
    im = Image.open('/tmp/gl.png').convert('RGB'); im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'glance.jpg'), quality=86); print(im.size)
asyncio.run(m())
