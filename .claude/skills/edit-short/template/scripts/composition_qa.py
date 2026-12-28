# Pre-render QA of index.html in headless Chromium: geometry across every scene and caption group
# (same checks as render_samples.py), timeline sanity, media readiness, preview contact sheet.
import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
from common import R, TL
OUT = R/'renders'/'frames'/'preview'; OUT.mkdir(parents=True, exist_ok=True)
src = (R/'scripts'/'render_samples.py').read_text(encoding='utf-8')
ns = {'TL': TL}; exec(src[src.index('SEEK ='):src.index('async def main')], ns)
SEEK, CHECK = ns['SEEK'], ns['CHECK']

async def main():
    scenes = json.loads((R/'scene-plan.json').read_text(encoding='utf-8'))
    cues = json.loads((R/'captions.json').read_text(encoding='utf-8'))
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=['--allow-file-access-from-files'])
        page = await b.new_page(viewport={'width':1080,'height':1920}, device_scale_factor=1)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        await page.goto((R/'index.html').as_uri(), wait_until='load', timeout=60000)
        await page.evaluate('document.fonts.ready')
        info = await page.evaluate(f'''()=>{{const tl={TL};const ch=tl.getChildren(true,true,false);return {{fonts:document.fonts.status,duration:tl.duration(),tweens:ch.length,infinite:ch.filter(x=>x.repeat()<0).length,captions:document.querySelectorAll('.kcap').length,videos:document.querySelectorAll('video').length,audio:document.querySelector('audio')?.getAttribute('src')}}}}''')
        times = set()
        for s in scenes:
            d = s['b']-s['a']
            for t in [s['a']+.25, s['a']+.45, s['a']+.7, s['a']+1.0, *[s['a']+d*f for f in [.1,.25,.4,.5,.6,.75,.9,.95]]]:
                if t < s['b']-.05: times.add(round(t,3))
        for c in cues:
            for t in [c['show']+.16, (c['show']+c['hide'])/2, c['hide']-.05]:
                if t > c['show']+.14: times.add(round(t,3))
        failures = []
        for t in sorted(times):
            failures.extend({'t': t, **f} for f in await page.evaluate(CHECK, t))
        shots = []
        for i, s in enumerate(scenes):
            for h, t in enumerate(s['heroes']): shots.append((f'scene-{i+1:02}{chr(97+h) if len(s["heroes"])>1 else ""}', t))
            if i: shots.append((f'cut-{i:02}', s['a']+.05))
        media = []
        for name, t in shots:
            await page.evaluate(SEEK, t); await page.wait_for_timeout(120)
            media += await page.evaluate('''t=>[...document.querySelectorAll('video')].filter(v=>t>=+v.dataset.start&&t<+v.dataset.start+(+v.dataset.duration)).filter(v=>v.error||v.readyState<2).map(v=>v.id)''', t)
            await page.screenshot(path=str(OUT/f'{name}.png'))
        await b.close()
    cols = 8; rows = (len(shots)+cols-1)//cols
    sheet = Image.new('RGB', (cols*216, rows*400), '#FAF6EF'); d = ImageDraw.Draw(sheet)
    for j, (name, t) in enumerate(shots):
        im = Image.open(OUT/f'{name}.png').convert('RGB').resize((216,384)); x = j%cols*216; y = j//cols*400
        sheet.paste(im, (x,y)); d.text((x+6, y+386), f'{name} {t:.2f}s', fill='#17130D')
    sheet.save(R/'renders'/'frames'/'preview-contact.jpg', quality=92)
    report = {'javascript_errors': errors, 'page': info, 'timestamps_checked': len(times), 'failures': failures, 'media_not_ready': media}
    (R/'renders'/'composition-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({**report, 'failures': failures[:30]}, ensure_ascii=False, indent=1))
asyncio.run(main())
