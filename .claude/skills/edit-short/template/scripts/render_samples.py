# Renders approval samples (hero + entrance frame per scene), runs geometry checks across
# scenes and caption groups, writes review/index.html gallery + contact sheets + sample-qa.json.
import asyncio, json, html
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont
from common import R, P, TL
Q = R/'review'; (Q/'frames').mkdir(parents=True, exist_ok=True)
SEEK = '''async t=>{%s.seek(t);await Promise.all([...document.querySelectorAll('video')].map(async v=>{const a=+v.dataset.start,e=a+(+v.dataset.duration);v.style.opacity=t>=a&&t<e?1:0;if(t>=a&&t<e){await new Promise(r=>{v.addEventListener('seeked',r,{once:true});v.currentTime=t-a+(+v.dataset.mediaStart||0);setTimeout(r,3000)})}}))}''' % TL
CHECK = '''t=>{const tl=%s;tl.seek(t);const rect=e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,w:r.width,h:r.height}};const fail=[];
const vis=[...document.querySelectorAll('.scene')].filter(e=>+getComputedStyle(e).opacity>.9);if(vis.length!==1)fail.push({kind:'scene-count',count:vis.length});
const s=vis[0];if(s){const stage=s.querySelector('.artstage'),label=s.querySelector('.label'),title=s.querySelector('h1')||s.querySelector('.counter');
if(stage&&+getComputedStyle(stage).opacity>.25){const boxes=[...stage.querySelectorAll('*')].filter(e=>+getComputedStyle(e).opacity>.05&&e.getBoundingClientRect().width>0).map(rect);const bottom=Math.max(...boxes.map(b=>b.bottom)),top=Math.min(...boxes.map(b=>b.y)),left=Math.min(...boxes.map(b=>b.x)),right=Math.max(...boxes.map(b=>b.right));
if(label){const gap=rect(label).y-bottom;if(gap<28)fail.push({kind:'3d-label-clearance',gap})}if(title&&top-rect(title).bottom<24)fail.push({kind:'3d-title-clearance',gap:top-rect(title).bottom});if(left<34||right>1046)fail.push({kind:'3d-edges',left,right});
const sp=s.querySelector('.speaker');if(sp&&bottom>rect(sp).y-8)fail.push({kind:'3d-over-speaker',bottom,speakerTop:rect(sp).y})}
[title,s.querySelector('.eyebrow'),label,...s.querySelectorAll('.pill,.stamp,.row,.cunit')].filter(Boolean).forEach(e=>{const r=rect(e);if(e.scrollWidth>e.clientWidth+2)fail.push({kind:'text-overflow',text:e.innerText});if(r.w>0&&+getComputedStyle(e).opacity>.5&&(r.x<40||r.right>1040))fail.push({kind:'text-edges',text:e.innerText,x:r.x,right:r.right})});
const caps=[...document.querySelectorAll('.kcap')].filter(e=>+getComputedStyle(e).opacity>.5);if(caps.length>1)fail.push({kind:'caption-overlap',n:caps.length});
caps.forEach(c=>{const p=c.querySelector('.plate'),r=rect(p);const lines=Math.round((r.h-34)/(46*1.4));if(lines>2)fail.push({kind:'caption-lines',lines,text:p.innerText});if(p.scrollWidth>p.clientWidth+2)fail.push({kind:'caption-overflow',text:p.innerText});if(r.x<60||r.right>1020||r.bottom>1790)fail.push({kind:'caption-bounds',...r,text:p.innerText})});
if(document.querySelector('video[controls],.footer,.progress,.dots'))fail.push({kind:'controls-present'});
const bad=[...s.querySelectorAll('video')].filter(v=>v.error).map(v=>v.getAttribute('src'));if(bad.length)fail.push({kind:'video-error',bad});}
return fail}''' % TL

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True, args=['--allow-file-access-from-files'])
        page = await b.new_page(viewport={'width':1080,'height':1920}, device_scale_factor=1)
        errors = []; page.on('pageerror', lambda e: errors.append(str(e)))
        await page.goto((R/'index.html').as_uri(), wait_until='load', timeout=60000); await page.evaluate('document.fonts.ready')
        scenes = await page.evaluate('SCENES'); cues = await page.evaluate('CUES')
        shots, failures = [], []
        for i, s in enumerate(scenes):
            for h, t in enumerate(s['heroes']):
                name = f'scene-{i+1:02}' + (f'-{chr(97+h)}' if len(s['heroes']) > 1 else '')
                await page.evaluate(SEEK, t); await page.wait_for_timeout(150)
                await page.screenshot(path=str(Q/f'frames/{name}.png'))
                row = await page.evaluate('''i=>{const s=document.querySelector('#s'+i);return {media:[...s.querySelectorAll('video')].map(v=>({src:v.getAttribute('src'),ready:v.readyState,t:+v.currentTime.toFixed(2),error:v.error?.message})),fonts:document.fonts.status,num:s.querySelector('.cnum')?[...s.querySelectorAll('.cv')].filter(e=>+getComputedStyle(e).opacity>.5).map(e=>e.textContent).join('|'):null}}''', i)
                shots.append({'scene': i+1, 'name': name, 'time': t, 'title': (s['title']+' '+s['accent']).strip() or s['eyebrow'], 'mode': s['mode'], 'a': s['a'], 'b': s['b'], **row})
            # entrance sample
            await page.evaluate(SEEK, s['a']+.6); await page.wait_for_timeout(150)
            await page.screenshot(path=str(Q/f'frames/scene-{i+1:02}-entrance.png'))
            d = s['b']-s['a']
            times = [s['a']+.25, s['a']+.45, s['a']+.7, s['a']+1.0, *[s['a']+d*f for f in [.25,.5,.75,.95]], *[x['t']+.5 for x in s.get('stamps',[])], *[x['t']+.5 for x in s.get('pills',[])], *[st['tick']+.7 for st in s.get('steps',[])], *[st['flip']+.7 for st in s.get('steps',[]) if st.get('flip')]]
            for t2 in times:
                if t2 >= s['b']-.05: continue
                flags = await page.evaluate(CHECK, t2)
                failures.extend({'scene': i+1, 'time': round(t2,3), **f} for f in flags)
            print('scene', i+1, 'done', flush=True)
        for c in cues:
            for t2 in [c[0]+.16, (c[0]+c[1])/2]:
                flags = await page.evaluate(CHECK, t2)
                failures.extend({'cue': c, 'time': round(t2,3), **f} for f in flags if f['kind'].startswith('caption'))
        await b.close()
    report = {'javascript_errors': errors, 'geometry_failures': failures, 'samples': shots, 'video_rendered': False}
    (Q/'sample-qa.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    font = ImageFont.truetype(str(R/'assets/fonts/body.ttf'), 15)
    per = 6
    for batch in range((len(shots)+per-1)//per):
        chunk = shots[batch*per:(batch+1)*per]
        sheet = Image.new('RGB', (3*300, 2*560), '#FAF6EF'); draw = ImageDraw.Draw(sheet)
        for j, sh in enumerate(chunk):
            im = Image.open(Q/f'frames/{sh["name"]}.png').convert('RGB').resize((300,533)); x = j%3*300; y = j//3*560
            sheet.paste(im, (x,y)); draw.text((x+10, y+537), f'{sh["name"]} · {sh["time"]:.1f}s', font=font, fill='#4A4339')
        sheet.save(Q/f'contact-sheet-{batch+1}.jpg', quality=95)
    cards = ''.join(f'<article><a href="frames/{sh["name"]}.png"><img src="frames/{sh["name"]}.png" loading="lazy" alt="{html.escape(sh["title"])}"></a><div class="meta"><strong>{sh["name"]} · {html.escape(sh["title"])}</strong><p>{sh["a"]:.2f}–{sh["b"]:.2f}s · {sh["mode"]} · hero {sh["time"]:.1f}s</p><a href="frames/scene-{sh["scene"]:02}-entrance.png">Xem lúc đồ họa đang vào</a></div></article>' for sh in shots)
    gallery = '''<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Duyệt mẫu · ''' + html.escape(P.get('name', P['id'])) + '''</title><style>@font-face{font-family:Body;src:url('../assets/fonts/body.ttf')}*{box-sizing:border-box}body{margin:0;background:#FAF6EF;color:#17130D;font-family:Body,system-ui}main{max-width:1440px;margin:auto;padding:48px 28px}header{max-width:850px;margin-bottom:40px}h1{font-size:clamp(28px,4vw,48px);line-height:1.2;letter-spacing:-.03em;margin:12px 0 18px}p{line-height:1.7;color:#4A4339}.status{color:#4A3AE0;font-size:13px;letter-spacing:.06em}.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}article{background:white;border:1px solid #17130d17;border-radius:20px;overflow:hidden;box-shadow:0 15px 25px -24px #17130d60}img{display:block;width:100%;height:auto}.meta{padding:18px;font-size:13px}.meta p{margin:8px 0}a{color:#4A3AE0;text-decoration:none}@media(max-width:960px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:480px){.grid{grid-template-columns:1fr}}</style></head><body><main><header><div class="status">BẢN MẪU CHỜ DUYỆT · CHƯA XUẤT VIDEO</div><h1>''' + html.escape(P.get('name', P['id'])) + f'''.<br>{len(scenes)} cảnh, {len(shots)} khung hero.</h1><p>Bấm vào ảnh để xem 1080×1920. Liên kết dưới mỗi ảnh mở khung lúc đồ họa đang vào. Duyệt xong hãy nói rõ cảnh nào cần sửa, hoặc nói duyệt để render.</p></header><div class="grid">''' + cards + '</div></main></body></html>'
    (Q/'index.html').write_text(gallery, encoding='utf-8')
    (Q/'status.json').write_text(json.dumps({'status': 'awaiting_scene_approval', 'final_video_rendered': False, 'scenes': len(scenes), 'hero_frames': len(shots)}, indent=2), encoding='utf-8')
    print(json.dumps({'errors': errors, 'geometry_failures': failures[:40], 'n_failures': len(failures)}, ensure_ascii=False, indent=1))
asyncio.run(main())
