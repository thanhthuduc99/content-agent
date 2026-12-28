# Records public web pages as scrolling B-roll with Playwright (no login). Pages come from
# project.json "broll_pages": [{"name", "url", "scroll_px"}]. Output: assets/broll-<name>.mp4
import asyncio, shutil, subprocess
from playwright.async_api import async_playwright
from common import R, P

TMP = R/'renders'/'frames'/'broll'; TMP.mkdir(parents=True, exist_ok=True)
W, H = 1200, 1600
SCROLL = '''async ([px, ms]) => { const t0 = performance.now(); const y0 = window.scrollY;
  await new Promise(r => { function step(){ const p = Math.min(1, (performance.now()-t0)/ms);
    const e = p<.5 ? 2*p*p : 1-Math.pow(-2*p+2,2)/2; window.scrollTo(0, y0 + px*e); if (p<1) requestAnimationFrame(step); else r(); } step(); }); }'''


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        for page_cfg in P.get('broll_pages', []):
            name, url, px = page_cfg['name'], page_cfg['url'], page_cfg.get('scroll_px', 2400)
            ctx = await b.new_context(viewport={'width': W, 'height': H}, record_video_dir=str(TMP/name),
                                      record_video_size={'width': W, 'height': H}, color_scheme='light')
            page = await ctx.new_page()
            await page.goto(url, wait_until='networkidle', timeout=90000)
            for sel in ['button:has-text("Accept")', 'button:has-text("Dismiss")', '[aria-label="Close"]']:
                try:
                    await page.locator(sel).first.click(timeout=800)
                except Exception:
                    pass
            await page.wait_for_timeout(1500)
            await page.evaluate(SCROLL, [px, 9000])
            await page.wait_for_timeout(1200)
            await page.screenshot(path=str(TMP/f'{name}-end.png'))
            await ctx.close()
            webm = next((TMP/name).glob('*.webm'))
            out = R/'assets'/f'broll-{name}.mp4'
            subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(webm), '-an', '-vf', 'fps=30',
                            '-c:v', 'libx264', '-crf', '18', '-g', '30', '-keyint_min', '30', '-pix_fmt', 'yuv420p',
                            '-movflags', '+faststart', str(out)], check=True)
            shutil.rmtree(TMP/name, ignore_errors=True)
            print('recorded', out.name, flush=True)
        await b.close()

asyncio.run(main())
