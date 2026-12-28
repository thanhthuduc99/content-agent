# Builds index.html (1080x1920, 30 fps) from project.json + scene-plan.json + assets/transcript.json.
# One paused GSAP timeline registered as window.__timelines[<project id>].
# Split layout is 50/50: graphics stage y 470..1110, speaker card y 1200..1758. Full/close: speaker card y 600..1540 (~50%).
import json, html
from common import R, P, ID, duration, probe_duration, load_json
S = load_json('scene-plan.json')
DUR = duration()

def vdur(name):
    return probe_duration(R/'assets'/f'{name}.mp4')
for s in S:
    if s['art'] == 'device':
        assert s['offset'] + (s['b']-s['a']) <= vdur(s['video']) + 1e-6, (s['id'], s['video'])
    if s['art'] == 'devicefan':
        for v in s['videos']:
            assert (s['b']-s['a']) <= vdur(v) + 1e-6, (s['id'], v)

CSS = '''
@font-face{font-family:Display;src:url('assets/fonts/display.ttf');font-weight:800}
@font-face{font-family:Body;src:url('assets/fonts/body.ttf');font-weight:600}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;overflow:hidden;background:#FAF6EF;color:#17130D;font-family:Body,sans-serif}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#FAF6EF}
.orb{position:absolute;width:780px;height:780px;right:-360px;top:-270px;background:radial-gradient(circle,rgba(183,168,255,.30),rgba(183,168,255,0) 68%);z-index:0}.orb.two{left:-360px;top:1100px;background:radial-gradient(circle,rgba(255,179,156,.22),rgba(255,179,156,0) 68%)}
.scene{position:absolute;inset:0;overflow:hidden;background:transparent;isolation:isolate}
.content{position:relative;width:100%;height:100%;padding:154px 116px 280px 74px;display:flex;flex-direction:column;gap:24px;z-index:30;pointer-events:none}
.eyebrow{font-size:24px;line-height:1.4;letter-spacing:.09em;color:#4A4339;font-weight:600;display:flex;gap:16px;align-items:center}.eyebrow:before{content:'';width:10px;height:10px;background:#4A3AE0;border-radius:50%}
h1{font-family:Display,sans-serif;font-size:96px;line-height:1.06;letter-spacing:-.035em;font-weight:800;margin:0;max-width:892px}h1 span{display:block;color:#4A3AE0}.long h1{font-size:84px;line-height:1.1}
.speaker{position:absolute;left:44px;top:1200px;width:992px;height:558px;overflow:hidden;border-radius:38px;z-index:5;background:#F3ECE0;box-shadow:0 20px 45px -30px rgba(23,19,13,.24);isolation:isolate;transform:translateZ(0);-webkit-mask-image:linear-gradient(#fff,#fff)}
.speaker video{width:100%;height:100%;object-fit:cover;object-position:50% 38%;filter:brightness(1.08) saturate(.94);border-radius:inherit}
.full .speaker,.close .speaker{top:600px;height:940px}.close .speaker video{transform:scale(1.12);transform-origin:50% 30%}
.artstage{position:absolute;left:74px;top:470px;width:932px;height:640px;z-index:10;perspective:1800px;pointer-events:none}.artobject{position:relative;width:100%;height:100%;transform-style:preserve-3d}
.label{position:absolute;top:1140px;left:74px;width:932px;min-height:58px;display:flex;align-items:center;justify-content:center;z-index:40;color:#4A4339;font-size:28px;line-height:1.35;text-align:center;pointer-events:none}
.paper{background:#FFFFFF;border:1px solid rgba(23,19,13,.09);border-radius:28px;box-shadow:0 2px 4px rgba(23,19,13,.03),0 12px 28px -12px rgba(23,19,13,.12),inset 0 1px 0 rgba(255,255,255,.6)}
.pceyebrow{font-size:22px;letter-spacing:.16em;color:#4A4339;font-weight:600;text-transform:uppercase;margin-bottom:26px}
.counter{display:flex;align-items:baseline;gap:22px;font-variant-numeric:tabular-nums}.cnum{position:relative;font-family:Display;font-weight:800;font-size:150px;line-height:1;letter-spacing:-.04em;color:#4A3AE0;min-width:300px;height:150px;display:inline-block}.cnum .cv{position:absolute;left:0;top:0;opacity:0}.cnum .cv:first-child{opacity:1}.cunit{font-size:44px;color:#17130D;font-weight:600}
.checklist{display:flex;flex-direction:column;gap:30px}.row{display:flex;align-items:center;gap:22px;font-size:34px;line-height:1.2;color:#17130D}
.badge{position:relative;width:64px;height:64px;flex:none}.badge .num{position:absolute;inset:0;border:2px solid #17130D;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:Display;font-size:25px;font-weight:800;background:#fff}
.badge .chk{position:absolute;inset:0;border-radius:50%;background:#17130D;display:flex;align-items:center;justify-content:center}.badge svg{width:38px;height:38px}.badge path{fill:none;stroke:#fff;stroke-width:4.5;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:40;stroke-dashoffset:40}
.skel{height:18px;border-radius:9px;background:#F3ECE0;flex:none}
.tile{width:64px;height:64px;border-radius:20px;display:flex;align-items:center;justify-content:center;font-size:30px;color:#17130D;flex:none}.lavender{background:rgba(183,168,255,.45)}.sky{background:rgba(154,208,255,.5)}.sage{background:rgba(169,224,194,.55)}.peach{background:rgba(255,179,156,.5)}
.syscard{position:absolute;left:36px;top:50px;width:860px;height:540px;padding:44px 48px}.syscard .checklist{gap:44px}.syscard .row{gap:28px}.syscard .badge{width:72px;height:72px}.syscard .tile{width:76px;height:76px;font-size:34px}.syscard .skel{height:24px;border-radius:12px}
.device{position:absolute;background:#FFFFFF;border:1px solid rgba(23,19,13,.12);border-radius:44px;padding:14px;box-shadow:0 6px 12px rgba(23,19,13,.05),0 30px 60px -20px rgba(23,19,13,.2),inset 0 1px 0 rgba(255,255,255,.7);transform-style:preserve-3d}
.device .screen{border-radius:32px;overflow:hidden;background:#F3ECE0;isolation:isolate;transform:translateZ(0);-webkit-mask-image:linear-gradient(#fff,#fff)}.device video{width:100%;height:100%;object-fit:cover;object-position:50% 0;display:block;border-radius:inherit}
.device.land{left:16px;top:92px;width:900px}.device.land .screen{width:870px;height:428px}
.device.port{width:284px;padding:10px;border-radius:38px}.device.port .screen{width:264px;height:470px;border-radius:28px}.fan .device.port{top:40px}.fan .d0{left:20px}.fan .d1{left:324px}.fan .d2{left:628px}
.reel{position:absolute;top:44px;width:300px;height:540px;padding:16px;border-radius:34px;display:flex;flex-direction:column;gap:16px;transform-style:preserve-3d}.reel .thumb{height:250px;border-radius:24px;position:relative;overflow:hidden}.reel .play{position:absolute;left:50%;top:50%;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-size:30px;color:#17130D;box-shadow:0 12px 24px -10px rgba(23,19,13,.3)}
.reel .tag{font-size:19px;letter-spacing:.14em;color:#4A4339}.reel .ttl{font-family:Display;font-size:31px;line-height:1.15;font-weight:800;min-height:72px}.reel .pbar{height:12px;border-radius:6px;background:#F3ECE0;position:relative;overflow:hidden;margin-top:auto;flex:none}.reel .pbar i{position:absolute;left:0;top:0;bottom:0;width:100%;background:#4A3AE0;transform-origin:0 50%}
.reel.r0{left:26px}.reel.r1{left:316px}.reel.r2{left:606px}
.post{position:absolute;left:86px;width:760px;height:150px;padding:0 34px;display:flex;align-items:center;gap:26px;opacity:0}.post .ptxt{flex:1}.post .pt{font-family:Display;font-size:33px;font-weight:800}.post .pm{font-size:23px;color:#4A4339;margin-top:6px}.post .new{padding:10px 20px;border-radius:999px;background:#4A3AE0;color:#fff;font-size:22px;letter-spacing:.06em}
.wfcard{position:absolute;left:0;top:50px;width:420px;height:540px;padding:38px 34px}.wfcard .checklist{gap:44px}.wfcard .row{font-size:31px}
.icontile{position:absolute;right:26px;top:26px;width:66px;height:66px;border-radius:20px;background:rgba(183,168,255,.45);display:flex;align-items:center;justify-content:center;font-size:32px;color:#17130D;opacity:0}
.frames{position:absolute;left:452px;top:50px;width:480px;height:540px;perspective:2400px}.frame{position:absolute;inset:0;background:#fff;border:1px solid rgba(23,19,13,.1);border-radius:30px;padding:26px;box-shadow:0 6px 12px rgba(23,19,13,.05),0 30px 60px -20px rgba(23,19,13,.2);backface-visibility:hidden;transform-style:preserve-3d;display:flex;flex-direction:column;gap:18px;overflow:hidden}
.mhead{display:flex;align-items:center;gap:12px;padding-bottom:16px;border-bottom:1px solid rgba(23,19,13,.09);font-family:Display;font-size:26px;font-weight:800}.mhead .dot{width:14px;height:14px;border-radius:50%;background:#4A3AE0}.mhead .dot.b{background:#B7A8FF}.mhead .dot.c{background:#FFB39C}
.repo{display:flex;flex-direction:column;gap:10px;padding:16px 0;border-bottom:1px solid rgba(23,19,13,.07);opacity:0}.repo .rn{display:flex;align-items:center;gap:10px;font-size:25px;font-weight:600}.repo .rn b{color:#4A3AE0;font-weight:600}.repo .star{margin-left:auto;font-size:20px;color:#4A4339;display:flex;align-items:center;gap:6px}.repo .star i{font-style:normal;color:#E6B45A}
.rline{height:16px;border-radius:8px;background:#F3ECE0;position:relative;overflow:hidden}.rline i{position:absolute;inset:0;background:rgba(74,58,224,.55);transform-origin:0 50%}
.reader{display:flex;flex-direction:column;gap:24px;padding-top:14px}.reader .rline{height:24px;border-radius:12px}.readpill{margin-top:auto;align-self:flex-start;padding:12px 22px;border-radius:999px;background:rgba(169,224,194,.55);font-size:22px;opacity:0}
.editor .prev{height:250px;border-radius:20px;background:linear-gradient(135deg,rgba(183,168,255,.55),rgba(154,208,255,.5));position:relative;display:flex;align-items:center;justify-content:center}.editor .prev .play{width:76px;height:76px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-size:30px;box-shadow:0 12px 24px -10px rgba(23,19,13,.3)}
.editor .track{height:40px;border-radius:12px;background:#F3ECE0;position:relative;overflow:hidden;margin-top:16px}.editor .track i{position:absolute;top:0;bottom:0;border-radius:12px;transform-origin:0 50%}.editor .t0 i{left:0;width:78%;background:rgba(74,58,224,.85)}.editor .t1 i{left:8%;width:60%;background:rgba(255,179,156,.9)}.editor .t2 i{left:2%;width:92%;background:rgba(169,224,194,.95)}
.chartcard{position:absolute;inset:0;padding:40px 44px;display:flex;gap:36px;align-items:stretch}.cleft{width:340px;display:flex;flex-direction:column;justify-content:flex-end;gap:8px}.cleft .cnum{font-size:150px;min-width:300px;height:150px}.cleft .cunit{font-size:32px;color:#4A4339}
.cright{flex:1;position:relative}.bars{position:absolute;left:0;right:0;bottom:0;height:360px;display:flex;align-items:flex-end;gap:16px}.bar{flex:1;border-radius:12px 12px 4px 4px;background:rgba(183,168,255,.55);transform-origin:50% 100%}.bar.last{background:#4A3AE0}
.cright svg{position:absolute;left:0;top:0;width:100%;height:100%;overflow:visible}.cright path{fill:none;stroke:#17130D;stroke-width:6;stroke-linecap:round}
.stamp{position:absolute;padding:12px 24px;border:3px solid #17130D;border-radius:14px;font-family:Display;font-weight:800;font-size:34px;letter-spacing:.03em;color:#17130D;background:#FFFFFF;box-shadow:0 12px 28px -12px rgba(23,19,13,.25);z-index:45;opacity:0;white-space:nowrap}
.pills{display:flex;gap:18px;margin-top:6px}.pill{padding:18px 44px;border-radius:999px;font-family:Display;font-weight:800;font-size:40px;line-height:1;opacity:0}.pill.plum{background:#4A3AE0;color:#fff;box-shadow:0 10px 24px -10px rgba(74,58,224,.55)}.pill.paper{background:#fff;border:1px solid rgba(23,19,13,.14);color:#17130D;box-shadow:0 2px 4px rgba(23,19,13,.03),0 12px 28px -12px rgba(23,19,13,.12)}
.kcap{position:absolute;left:64px;top:1596px;width:952px;display:flex;justify-content:center;z-index:70;pointer-events:none;opacity:0}.kcap .plate{font-family:Body;font-weight:600;font-size:46px;line-height:1.4;max-width:900px;text-align:center;text-wrap:balance;background:rgba(255,255,255,.98);border-radius:26px;padding:15px 22px 19px;border:1px solid rgba(23,19,13,.09);box-shadow:0 8px 18px -8px rgba(23,19,13,.17)}
.w{color:#8A8073;display:inline-block;padding:0 7px;border-radius:12px}.w.on{color:#4A3AE0;background:rgba(183,168,255,.32)}.w.done{color:#17130D}
.wipe{position:absolute;inset:0;background:#F3ECE0;z-index:90;opacity:0;pointer-events:none}
'''

CHECK_SVG = '<svg viewBox="0 0 56 56"><path d="M17 29 L26 38 L41 20"/></svg>'
def counter_frames(c):
    n = round(c['duration']*30); vals = []
    for f in range(n+1):
        p = f/n; e = 1-(1-p)**2
        v = round(c['from'] + (c['to']-c['from'])*e)
        if not vals or vals[-1][1] != v: vals.append((round(c['start']+f/30, 4), v))
    return vals
def counter_html(i, c):
    return f'<span class="cnum" id="s{i}num">' + ''.join(f'<span class="cv" id="s{i}v{k}">{v}</span>' for k, (t, v) in enumerate(counter_frames(c))) + '</span>'
def counter_js(i, c):
    fr = counter_frames(c)
    return ''.join(f"tl.set('#s{i}v{k}',{{opacity:1}},{fr[k][0]});tl.set('#s{i}v{k-1}',{{opacity:0}},{fr[k][0]});" for k in range(1, len(fr)))
def rows(i, texts, empty=False, tiles=None):
    out = '<div class="checklist">'
    for k, t in enumerate(texts):
        tile = f'<div class="tile {tiles[k][0]}">{tiles[k][1]}</div>' if tiles else ''
        body = f'<div class="skel" style="width:{[300,220,260][k%3]}px"></div>' if empty else f'<span class="txt">{html.escape(t)}</span>'
        out += f'<div class="row" id="s{i}r{k}"><div class="badge"><div class="num">0{k+1}</div><div class="chk">{CHECK_SVG}</div></div>{tile}{body}</div>'
    return out + '</div>'
def vid(name, vid_id, start, dur, mstart, track):
    return (f'<video id="{vid_id}" src="assets/{name}.mp4" data-start="{start}" data-duration="{round(dur,6)}" '
            f'data-media-start="{mstart}" data-track-index="{track}" muted playsinline preload="metadata"></video>')
def mock(kind, i, st):
    if kind == 'github':
        repos = ''.join(f'<div class="repo" id="s{i}repo{n}"><div class="rn"><span>{o}/</span><b>{r}</b><span class="star"><i>★</i><span class="skel" style="width:54px;height:14px"></span></span></div><div class="rline"><i></i></div><div class="rline" style="width:70%"><i></i></div></div>' for n, (o, r) in enumerate([x.split('/') for x in st.get('repos', ['openai/agents', 'anthropics/skills', 'vercel/ai'])][:3]))
        return f'<div class="mhead"><span class="dot"></span><span class="dot b"></span><span class="dot c"></span>&nbsp;{st.get("mock_title", "Trending")}</div>{repos}'
    if kind == 'reader':
        lines = ''.join(f'<div class="rline" id="s{i}rd{n}" style="width:{w}%"><i></i></div>' for n, w in enumerate([100,86,94,72,90,64,80]))
        return f'<div class="mhead"><span class="dot"></span>&nbsp;{st.get("mock_title", "AI đang đọc README")}</div><div class="reader">{lines}</div><div class="readpill" id="s{i}readpill">✓ {st.get("done_text", "Đã hiểu repo")}</div>'
    if kind == 'editor':
        return (f'<div class="mhead"><span class="dot"></span>&nbsp;{st.get("mock_title", "Dựng video")}</div><div class="editor"><div class="prev"><div class="play" id="s{i}play">▶</div></div>'
                f'<div class="track t0" id="s{i}t0"><i></i></div><div class="track t1" id="s{i}t1"><i></i></div><div class="track t2" id="s{i}t2"><i></i></div></div>')
    return ''

parts = ['<div class="orb"></div><div class="orb two"></div>']
for i, s in enumerate(S):
    a, b = s['a'], s['b']; d = round(b-a, 6)
    cl = ' long' if max(len(s['title']), len(s['accent'])) > 17 else ''
    sec = f'<section id="s{i}" class="scene {s["mode"]}{cl}" style="opacity:{0 if i else 1}">'
    sec += f'<div class="speaker">{vid("source", f"speaker-{i}", a, d, a, 0)}</div>'
    sec += f'<div class="content"><div class="eyebrow">{s["eyebrow"]}</div>'
    if s['art'] == 'counter':
        c = s['counter']; sec += f'<div class="counter" id="s{i}counter">{counter_html(i, c)}<span class="cunit">{c["unit"]}</span></div>'
    else:
        sec += f'<h1>{s["title"]}{("<span>"+s["accent"]+"</span>") if s["accent"] else ""}</h1>'
    if s.get('pills'):
        sec += '<div class="pills">' + ''.join(f'<div class="pill {p["style"]}" id="s{i}pill{k}">{p["text"]}</div>' for k, p in enumerate(s['pills'])) + '</div>'
    sec += '</div>'
    art = s['art']
    if art == 'checklist-empty':
        sec += f'<div class="artstage"><div class="artobject"><div class="paper syscard"><div class="pceyebrow">{s.get("card_eyebrow", "Hệ thống")}</div>{rows(i, ["","",""], empty=True, tiles=[tuple(t) for t in s.get("tiles", [("lavender","⌕"),("sky","✦"),("sage","▶")])])}</div></div></div>'
    elif art == 'device':
        sec += (f'<div class="artstage"><div class="artobject"><div class="device land" style="transform:rotateY(-10deg) rotateX(4deg)"><div class="screen">'
                f'{vid(s["video"], f"dev-{i}", a, d, s["offset"], 1)}</div></div></div></div>')
    elif art == 'devicefan':
        sec += '<div class="artstage"><div class="artobject fan">'
        for k, v in enumerate(s['videos']):
            sec += f'<div class="device port d{k}" id="s{i}d{k}"><div class="screen">{vid(v, f"fan-{i}-{k}", a, d, 0, 1+k)}</div></div>'
        sec += '</div></div>'
    elif art == 'reels':
        sec += '<div class="artstage"><div class="artobject">'
        for k, c in enumerate(s['cards']):
            sec += (f'<div class="paper reel r{k}" id="s{i}reel{k}"><div class="thumb {c["tint"]}"><div class="play" id="s{i}play{k}">▶</div></div>'
                    f'<div class="tag">{c["tag"]}</div><div class="ttl">{c["title"]}</div><div class="pbar"><i id="s{i}prog{k}"></i></div></div>')
        sec += '</div></div>'
    elif art == 'posts':
        sec += '<div class="artstage"><div class="artobject">'
        for k, p in enumerate(s['posts']):
            sec += (f'<div class="paper post" id="s{i}post{k}" style="top:{40+k*186}px"><div class="tile {["lavender","sky","sage"][k]}">▶</div>'
                    f'<div class="ptxt"><div class="pt">{p["title"]}</div><div class="pm">{p["meta"]}</div></div><div class="new">MỚI</div></div>')
        sec += '</div></div>'
    elif art == 'workflow':
        sec += f'<div class="artstage"><div class="artobject"><div class="paper wfcard"><div class="pceyebrow">{s.get("card_eyebrow", "Quy trình")}</div>{rows(i, [st["text"] for st in s["steps"]])}<div class="icontile" id="s{i}icon">✦</div></div><div class="frames">'
        for k, st in enumerate(s['steps']):
            sec += f'<div class="frame" id="s{i}f{k}" style="opacity:{1 if k==0 else 0}">{mock(st["mock"], i, st)}</div>'
        sec += '</div></div></div>'
    elif art == 'chart':
        c = s['counter']
        bars = ''.join(f'<div class="bar{" last" if k==5 else ""}" id="s{i}bar{k}" style="height:{h}px"></div>' for k, h in enumerate([60,104,150,206,270,356]))
        sec += (f'<div class="artstage"><div class="artobject"><div class="paper chartcard"><div class="cleft"><div class="pceyebrow">{s.get("card_eyebrow", c["unit"].capitalize())}</div>'
                f'{counter_html(i, c)}<span class="cunit">{c["unit"]}{(" · " + c["note"]) if c.get("note") else ""}</span></div>'
                f'<div class="cright"><div class="bars">{bars}</div><svg viewBox="0 0 480 440" preserveAspectRatio="none"><path id="s{i}line" d="M0 392 C70 388 120 370 170 320 S280 190 330 150 S430 60 480 34"/></svg></div></div></div></div>')
    for k, st in enumerate(s.get('stamps', [])):
        sec += f'<div class="stamp" id="s{i}stamp{k}" style="left:{st["x"]}px;top:{st["y"]}px">{html.escape(st["text"])}</div>'
    if s['label']:
        sec += f'<div class="label"><span>{s["label"]}</span></div>'
    sec += '</section>'
    parts.append(sec)

# ---- kinetic captions ----
TR = json.loads((R/'assets'/'transcript.json').read_text(encoding='utf-8'))
FIX = P.get('caption_fixes', {})
words = []
for si, seg in enumerate(TR):
    for w in seg['words']:
        t = w['word'].strip()
        if t.startswith('.') and words:
            words[-1]['w'] += t; words[-1]['e'] = w['end']; continue
        core = t.rstrip(',.'); tail = t[len(core):]
        words.append({'w': FIX.get(core, core) + tail, 's': w['start'], 'e': w['end'], 'seg': si})
groups, cur = [], []
for k, w in enumerate(words):
    nxt = words[k+1] if k+1 < len(words) else None
    cur.append(w)
    chars = len(' '.join(x['w'] for x in cur))
    if len(cur) >= 4 or chars >= 26 or w['w'].endswith((',', '.')) or nxt is None or nxt['seg'] != w['seg'] or nxt['s'] - w['e'] > 0.55:
        groups.append(cur); cur = []
cues = [{'s': g[0]['s'], 'e': g[-1]['e'], 'words': g} for g in groups]
for k, c in enumerate(cues):
    nxt = cues[k+1]['s'] if k+1 < len(cues) else DUR
    c['show'] = round(c['s'], 3); c['hide'] = round(min(nxt, c['e'] + 0.9), 3)
    assert c['hide'] > c['show']
for k, c in enumerate(cues):
    spans = ' '.join(f'<span class="w" id="k{k}w{j}">{html.escape(w["w"])}</span>' for j, w in enumerate(c['words']))
    parts.append(f'<div class="kcap" id="k{k}"><div class="plate">{spans}</div></div>')
parts.append('<div class="wipe"></div>')

# ---- timeline ----
js = ["window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});",
      "document.querySelectorAll('.cright path').forEach(p=>{const L=p.getTotalLength()*1.05;gsap.set(p,{strokeDasharray:L,strokeDashoffset:L})});gsap.set('.badge .chk',{scale:0});"]
J = js.append
for i, s in enumerate(S):
    a, b = s['a'], s['b']; q = f'#s{i}'; d = b-a
    if i:
        J(f"tl.set('{q}',{{opacity:1}},{a});tl.set('#s{i-1}',{{opacity:0}},{a});"
          f"tl.set('.wipe',{{opacity:1}},{a-.1});tl.fromTo('.wipe',{{x:-1120}},{{x:0,duration:.1,ease:'power2.in'}},{a-.1});"
          f"tl.to('.wipe',{{x:1120,duration:.18,ease:'power3.out'}},{a});tl.set('.wipe',{{opacity:0}},{a+.19});")
    J(f"tl.fromTo('{q} .eyebrow',{{y:16,opacity:0}},{{y:0,opacity:1,duration:.34,ease:'power2.out'}},{a+.12});")
    if s['art'] == 'counter':
        J(f"tl.fromTo('{q} .counter',{{y:28,opacity:0,scale:.9}},{{y:0,opacity:1,scale:1,duration:.5,ease:'expo.out'}},{a+.18});" + counter_js(i, s['counter']))
    else:
        J(f"tl.fromTo('{q} h1',{{y:28,opacity:0}},{{y:0,opacity:1,duration:.48,ease:'expo.out'}},{a+.18});")
        if s['accent']:
            J(f"tl.fromTo('{q} h1 span',{{y:14,opacity:0}},{{y:0,opacity:1,duration:.5,ease:'power3.out'}},{a+.26});")
    art = s['art']
    if art in ('checklist-empty', 'device', 'workflow', 'chart'):
        J(f"tl.fromTo('{q} .artstage',{{y:24,scale:.95,opacity:0}},{{y:0,scale:1,opacity:1,duration:.6,ease:'power3.out'}},{a+.25});")
    if art == 'checklist-empty':
        J(f"tl.fromTo('{q} .row',{{x:-16,opacity:0}},{{x:0,opacity:1,duration:.4,ease:'power2.out',stagger:.12}},{a+.5});"
          f"tl.fromTo('{q} .tile',{{scale:.6,rotation:-12}},{{scale:1,rotation:0,duration:.5,ease:'back.out(1.4)',stagger:.12}},{a+.6});")
    if art == 'device':
        J(f"tl.to('{q} .device.land',{{rotationY:-4,duration:{max(.4,d-.5)},ease:'sine.inOut'}},{a+.4});")
    if art == 'devicefan':
        J(f"tl.fromTo('{q} .artstage',{{opacity:0}},{{opacity:1,duration:.2}},{a+.2});")
        for k, (ry, z) in enumerate([(18,-90),(0,0),(-18,-90)]):
            J(f"tl.fromTo('{q} .d{k}',{{y:80,opacity:0,rotationY:{ry*2.2:.0f},z:{z-200}}},{{y:0,opacity:1,rotationY:{ry},z:{z},duration:.75,ease:'expo.out'}},{a+.3+k*.1});")
            n = max(0, int((d-1.6)//1.6)-1)
            J(f"tl.to('{q} .d{k}',{{y:{-10 if k!=1 else -14},duration:1.6,ease:'sine.inOut',yoyo:true,repeat:{n}}},{a+1.2+k*.2});")
    if art == 'reels':
        for k, (ry, z) in enumerate([(18,-90),(0,0),(-18,-90)]):
            J(f"tl.fromTo('{q}reel{k}',{{y:80,opacity:0,rotationY:{ry*2.2:.0f},z:{z-200}}},{{y:0,opacity:1,rotationY:{ry},z:{z},duration:.75,ease:'expo.out'}},{a+.25+k*.1});"
              f"tl.fromTo('{q}play{k}',{{scale:0}},{{scale:1,duration:.45,ease:'back.out(1.4)'}},{a+.7+k*.1});"
              f"tl.fromTo('{q}prog{k}',{{scaleX:0}},{{scaleX:1,duration:{d-1.4},ease:'none'}},{a+1.1+k*.1});")
            n = max(0, int((d-1.6)//1.6)-1)
            J(f"tl.to('{q}reel{k}',{{y:{-10 if k!=1 else -14},duration:1.6,ease:'sine.inOut',yoyo:true,repeat:{n}}},{a+1.2+k*.2});")
    if art == 'posts':
        for k in range(len(s['posts'])):
            J(f"tl.fromTo('{q}post{k}',{{y:60,opacity:0,scale:.96}},{{y:0,opacity:1,scale:1,duration:.5,ease:'power3.out'}},{a+.25+k*.22});"
              f"tl.fromTo('{q}post{k} .new',{{scale:0}},{{scale:1,duration:.4,ease:'back.out(1.4)'}},{a+.55+k*.22});")
    if art == 'workflow':
        J(f"tl.fromTo('{q} .row',{{x:-16,opacity:0}},{{x:0,opacity:1,duration:.4,ease:'power2.out',stagger:.12}},{a+.5});"
          f"tl.fromTo('{q} .repo',{{y:18,opacity:0}},{{y:0,opacity:1,duration:.4,ease:'power2.out',stagger:.14}},{a+.7});"
          f"tl.fromTo('{q} .repo .rline i',{{scaleX:0}},{{scaleX:1,duration:.9,ease:'power2.out',stagger:.08}},{a+1.1});")
        for k, st in enumerate(s['steps']):
            t = st['tick']
            J(f"tl.to('{q}r{k} .num',{{scale:0,duration:.22,ease:'power2.in'}},{t});tl.fromTo('{q}r{k} .chk',{{scale:0}},{{scale:1,duration:.3,ease:'power3.out'}},{t+.12});"
              f"tl.to('{q}r{k} path',{{strokeDashoffset:0,duration:.35,ease:'power2.out'}},{t+.24});tl.to('{q}r{k} .txt',{{color:'#4A4339',duration:.2}},{t+.2});")
            if st.get('flip'):
                f = st['flip']; prev = k-1
                J(f"tl.set('{q}f{k}',{{rotationY:-180,opacity:1}},{f});tl.to('{q}f{prev}',{{rotationY:180,duration:.6,ease:'power2.inOut'}},{f});"
                  f"tl.to('{q}f{k}',{{rotationY:0,duration:.6,ease:'power2.inOut'}},{f});tl.set('{q}f{prev}',{{opacity:0}},{f+.6});")
                if st['mock'] == 'reader':
                    J(f"tl.fromTo('{q} .reader .rline i',{{scaleX:0}},{{scaleX:1,duration:.5,ease:'power2.out',stagger:.16}},{f+.5});"
                      f"tl.fromTo('{q}readpill',{{scale:.6,opacity:0}},{{scale:1,opacity:1,duration:.4,ease:'back.out(1.4)'}},{f+1.9});")
                if st['mock'] == 'editor':
                    J(f"tl.fromTo('{q}play',{{scale:0}},{{scale:1,duration:.45,ease:'back.out(1.4)'}},{f+.5});"
                      f"tl.fromTo('{q}t0 i,{q}t1 i,{q}t2 i',{{scaleX:0}},{{scaleX:1,duration:.8,ease:'power2.out',stagger:.18}},{f+.7});")
            if st.get('icon'):
                J(f"tl.fromTo('{q}icon',{{rotationX:-70,rotationY:40,scale:.6,opacity:0}},{{rotationX:0,rotationY:0,scale:1,opacity:1,duration:.55,ease:'back.out(1.4)'}},{st['icon']});")
    if art == 'chart':
        c = s['counter']; t0 = c['start']
        J(f"tl.fromTo('{q} .bar',{{scaleY:0}},{{scaleY:1,duration:.7,ease:'power3.out',stagger:.08}},{t0});"
          f"tl.to('{q}line',{{strokeDashoffset:0,duration:{c['duration']+.3},ease:'power2.out'}},{t0});" + counter_js(i, c))
    for k, st in enumerate(s.get('stamps', [])):
        J(f"tl.fromTo('{q}stamp{k}',{{scale:1.3,opacity:0,rotation:{st['rot']}}},{{scale:1,opacity:1,rotation:{st['rot']},duration:.38,ease:'power3.out'}},{st['t']});")
    for k, p in enumerate(s.get('pills', [])):
        J(f"tl.fromTo('{q}pill{k}',{{scale:.7,y:14,opacity:0}},{{scale:1,y:0,opacity:1,duration:.45,ease:'power3.out'}},{p['t']});")
    if s['label']:
        J(f"tl.fromTo('{q} .label',{{y:8,opacity:0}},{{y:0,opacity:1,duration:.35,ease:'power2.out'}},{a+.5});")
for k, c in enumerate(cues):
    J(f"tl.fromTo('#k{k}',{{opacity:0,y:12}},{{opacity:1,y:0,duration:.14,ease:'power2.out'}},{c['show']});tl.set('#k{k}',{{opacity:0}},{c['hide']});")
    for j, w in enumerate(c['words']):
        end = c['words'][j+1]['s'] if j+1 < len(c['words']) else min(w['e'] + .05, c['hide'])
        J(f"tl.set('#k{k}w{j}',{{className:'w on'}},{w['s']});tl.set('#k{k}w{j}',{{className:'w done'}},{end});")
J(f"tl.set({{}},{{}},{DUR});window.__timelines['{ID}']=tl;window.SCENES={json.dumps(S, ensure_ascii=False)};"
  f"window.CUES={json.dumps([[c['show'], c['hide']] for c in cues])};")

audio_src = 'assets/mix-final.wav' if (R/'assets'/'mix-final.wav').exists() else 'assets/source.mp4'
audio = f'<audio id="voice" src="{audio_src}" data-start="0" data-duration="{DUR}" data-track-index="6" data-volume="1"></audio>'
page = ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>' + html.escape(P.get('name', ID)) + '</title>'
        '<script src="assets/gsap.min.js"></script><style>' + CSS + '</style></head><body>'
        f'<div id="root" data-composition-id="{ID}" data-width="1080" data-height="1920" data-start="0" data-duration="{DUR}" data-fps="30">'
        + ''.join(parts) + audio + '</div><script>' + ''.join(js) + '</script></body></html>')
(R/'index.html').write_text(page, encoding='utf-8')
(R/'captions.json').write_text(json.dumps([{'text': ' '.join(w['w'] for w in c['words']), 's': c['s'], 'e': c['e'], 'show': c['show'], 'hide': c['hide']} for c in cues], ensure_ascii=False, indent=1), encoding='utf-8')
def ts(t):
    ms = int(round(t*1000)); return f"{ms//3600000:02}:{ms%3600000//60000:02}:{ms%60000//1000:02},{ms%1000:03}"
(R/'renders').mkdir(exist_ok=True)
(R/'renders'/'captions.srt').write_text('\n'.join(f"{k+1}\n{ts(c['s'])} --> {ts(min(c['e']+.25, c['hide']))}\n{' '.join(w['w'] for w in c['words'])}\n" for k, c in enumerate(cues)), encoding='utf-8')
print(f'Built {len(S)} scenes, {len(cues)} caption groups, audio={audio_src}')
