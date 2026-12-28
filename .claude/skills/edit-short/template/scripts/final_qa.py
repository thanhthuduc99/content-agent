# QA of the encoded renders/final.mp4: full decode, frame count, black/frozen frames, loudness,
# audio alignment vs source speech, faststart, and contact sheets (heroes, cuts, coverage, captions).
import subprocess, json, wave, struct
import numpy as np
from PIL import Image, ImageDraw
from common import R, FPS, duration, load_json
F = R/'renders/final.mp4'; Q = R/'renders/frames'; Q.mkdir(parents=True, exist_ok=True)
DUR = duration(); N = round(DUR*FPS)
def run(args): return subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')

probe = json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(F)]).stdout)
scenes = load_json('scene-plan.json')
cues = load_json('captions.json')

# faststart: moov atom must precede mdat
atoms = []
with open(F, 'rb') as fh:
    pos = 0; size = F.stat().st_size
    while pos < size and len(atoms) < 8:
        fh.seek(pos); hdr = fh.read(8); alen, typ = struct.unpack('>I4s', hdr); typ = typ.decode('latin1')
        if alen == 1: alen = struct.unpack('>Q', fh.read(8))[0]
        if alen == 0: alen = size - pos
        atoms.append(typ); pos += alen
faststart = atoms.index('moov') < atoms.index('mdat') if 'moov' in atoms and 'mdat' in atoms else False

decode = run(['ffmpeg','-hide_banner','-nostats','-v','error','-i',str(F),'-f','null','-'])
scan = run(['ffmpeg','-hide_banner','-nostats','-i',str(F),'-vf','blackdetect=d=0.06:pix_th=0.10:pic_th=0.99,freezedetect=n=-55dB:d=0.65','-af','ebur128=peak=true','-f','null','-'])
(R/'renders/ffmpeg-qa.log').write_text(scan.stderr, encoding='utf-8')

framesets = {
 'heroes': [round(t*FPS) for s in scenes for t in s['heroes']],
 'transitions': [round(s['a']*FPS)+d for s in scenes[1:] for d in [-5, 0, 6]],
 'coverage': [min(N-1, i*60) for i in range(N//60+1)] + [N-1],
 'captions': [round((c['show']+c['hide'])/2*FPS) for c in cues],
}
for name, ns in framesets.items():
    ns = sorted(set(ns)); expr = '+'.join(f'eq(n,{n})' for n in ns)
    for old in Q.glob(f'{name}-*.jpg'): old.unlink()
    res = run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(F),'-vf',f"select='{expr}',scale=540:960",'-fps_mode','vfr',str(Q/f'{name}-%03d.jpg')])
    if res.returncode: raise RuntimeError(res.stderr)
    files = sorted(Q.glob(f'{name}-*.jpg'))
    per, cols = (16, 4) if name == 'heroes' else (20, 5)
    for batch in range((len(files)+per-1)//per):
        chosen = files[batch*per:(batch+1)*per]; rows = (len(chosen)+cols-1)//cols
        sheet = Image.new('RGB', (cols*216, rows*411), '#222638'); draw = ImageDraw.Draw(sheet)
        for j, file in enumerate(chosen):
            im = Image.open(file).resize((216,384)); x = j%cols*216; y = j//cols*411
            sheet.paste(im, (x,y)); draw.text((x+7, y+389), f'{ns[batch*per+j]/FPS:.2f}s', fill='white')
        sheet.save(Q/f'FINAL-{name}-{batch+1}.jpg', quality=95)
    print(name, len(files), 'frames extracted', flush=True)

p = subprocess.Popen(['ffmpeg','-v','error','-i',str(F),'-vf','scale=108:192,format=gray','-f','rawvideo','-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
buf = p.stdout.read(); p.stderr.read(); p.wait()
arr = np.frombuffer(buf, dtype=np.uint8).reshape(-1, 192, 108)
means = arr.mean(axis=(1,2)); diff = np.abs(arr[1:].astype(float)-arr[:-1].astype(float)).mean(axis=(1,2))
# Frozen-run detection on the full-frame difference (ignores single duplicate frames).
frozen_runs = []; run_start = None
for i, d in enumerate(diff):
    if d < .02:
        run_start = i if run_start is None else run_start
    elif run_start is not None:
        if i-run_start >= 10: frozen_runs.append({'from_s': round(run_start/FPS, 2), 'frames': i-run_start})
        run_start = None

run(['ffmpeg','-v','error','-y','-i',str(F),'-vn','-ac','1','-ar','16000',str(R/'renders/final-audio.wav')])
with wave.open(str(R/'assets/speech.wav')) as w: x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(float)
with wave.open(str(R/'renders/final-audio.wav')) as w: y = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(float)
lags = []
for start in sorted({max(0, int(DUR*f)) for f in (.02, .25, .5, .75)} | {max(0, int(DUR)-6)}):
    a = x[start*16000:(start+5)*16000]; b = y[start*16000:(start+5)*16000]; n = 2**18
    c = np.fft.irfft(np.fft.rfft(b, n)*np.fft.rfft(a[::-1], n)); lags.append({'at_s': start, 'lag_ms': float((np.argmax(c)-len(a)+1)/16)})

events = [l for l in scan.stderr.splitlines() if any(k in l for k in ['black_start:','freeze_start:','freeze_duration:','freeze_end:'])]
v = next(s for s in probe['streams'] if s['codec_type']=='video'); a = next((s for s in probe['streams'] if s['codec_type']=='audio'), None)
summary = {
 'file': str(F), 'size_bytes': F.stat().st_size,
 'video': {k: v.get(k) for k in ['codec_name','width','height','pix_fmt','r_frame_rate','nb_frames','color_space','bit_rate']},
 'audio': {k: a.get(k) for k in ['codec_name','sample_rate','channels','bit_rate']} if a else None,
 'duration_s': float(probe['format']['duration']), 'faststart': faststart, 'top_level_atoms': atoms,
 'decode_exit': decode.returncode, 'decode_errors': decode.stderr.strip()[:2000],
 'frame_count': int(len(arr)), 'expected_frames_approx': N,
 'min_frame_mean': float(means.min()), 'near_black_frames': int((means < 5).sum()),
 'identical_adjacent_frames': int((diff < .005).sum()), 'frozen_runs_over_10_frames': frozen_runs,
 'black_or_freeze_events': events, 'audio_alignment_vs_source': lags,
 'audio_summary': scan.stderr[scan.stderr.rfind('Summary:'):],
 'sampled_frames': {k: len(set(v)) for k, v in framesets.items()},
}
(R/'renders/qa-report.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(summary, ensure_ascii=False, indent=2))
