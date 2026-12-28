# Adds restrained SFX on top of the normalized voice (assets/audio-final.wav from prepare.py).
# SFX files: assets/sfx/<name>.mp3, else copied from the HyperFrames media-use library (common.sfx_dir()).
# Output: assets/mix-final.wav with the exact source duration. Cue list: renders/sfx-cues.json.
import json, shutil, subprocess
from common import R, duration, sfx_dir, probe_duration, load_json
S = load_json('scene-plan.json')
DUR = duration()
LIB = sfx_dir()

# (time_s, sfx name, gain_dB). Gains keep SFX peaks 12-20 dB under the speech peaks.
cues = [(0.15, 'chime', -8)]
for i, s in enumerate(S):
    a = s['a']; art = s['art']
    if i:
        cues.append((round(a-.1, 3), 'whoosh-short', -13))
    if art in ('checklist-empty', 'device', 'devicefan', 'workflow', 'chart'):
        cues.append((round(a+.3, 3), 'pop', -15))
    if art == 'posts':
        cues += [(round(a+.25+k*.22, 3), 'notification' if k == 0 else 'click-soft', -14 if k == 0 else -12) for k in range(len(s['posts']))]
    for st in s.get('steps', []):
        cues.append((round(st['tick']+.12, 3), 'click-soft', -10))
        if st.get('flip'):
            cues.append((round(st['flip'], 3), 'whoosh', -18))
        if st.get('icon'):
            cues.append((round(st['icon'], 3), 'sparkle', -18))
    if s.get('counter'):
        c = s['counter']
        cues.append((round(c['start']+c['duration']-.1, 3), 'sparkle', -17))
    for st in s.get('stamps', []):
        cues.append((round(st['t'], 3), 'pop', -14))
    for p in s.get('pills', []):
        cues.append((round(p['t'], 3), 'pop', -14))
cues.sort()

(R/'assets'/'sfx').mkdir(exist_ok=True)
for n in sorted({n for _, n, _ in cues}):
    if not (R/'assets'/'sfx'/f'{n}.mp3').exists() and LIB and (LIB/f'{n}.mp3').exists():
        shutil.copy(LIB/f'{n}.mp3', R/'assets'/'sfx'/f'{n}.mp3')
missing = sorted({n for _, n, _ in cues if not (R/'assets'/'sfx'/f'{n}.mp3').exists()})
if missing:
    print('SFX missing, cues skipped:', ', '.join(missing))
cues = [c for c in cues if c[1] not in missing]
names = sorted({n for _, n, _ in cues})
if not cues:
    shutil.copy(R/'assets'/'audio-final.wav', R/'assets'/'mix-final.wav')
    raise SystemExit('No SFX available: mix-final.wav = voice only')

inputs = ['-i', str(R/'assets'/'audio-final.wav')]
for n in names:
    inputs += ['-i', str(R/'assets'/'sfx'/f'{n}.mp3')]
idx = {n: k+1 for k, n in enumerate(names)}
parts, labels = [], []
for n in names:
    uses = [k for k, c in enumerate(cues) if c[1] == n]
    parts.append(f'[{idx[n]}:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit={len(uses)}' + ''.join(f'[r{k}]' for k in uses))
for k, (t, n, g) in enumerate(cues):
    ms = int(round(t*1000))
    parts.append(f'[r{k}]volume={g}dB,adelay={ms}|{ms}[c{k}]')
    labels.append(f'[c{k}]')
fc = ';'.join(parts) + ';' + ''.join(labels) + f'amix=inputs={len(cues)}:duration=longest:normalize=0[sfx];' \
     f'[0:a][sfx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.891:level=false:latency=true,' \
     f'apad=whole_dur={DUR},atrim=duration={DUR},asetpts=N/SR/TB[a]'
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y', *inputs, '-filter_complex', fc,
                '-map','[a]','-c:a','pcm_s16le','-ar','48000', str(R/'assets'/'mix-final.wav')], check=True)
d = probe_duration(R/'assets'/'mix-final.wav')
assert abs(d-DUR) < .002, d
(R/'renders').mkdir(exist_ok=True)
(R/'renders'/'sfx-cues.json').write_text(json.dumps([{'t': t, 'sfx': n, 'gain_db': g} for t, n, g in cues], indent=2), encoding='utf-8')
print(f'mix-final.wav {d:.6f}s, {len(cues)} SFX cues from {len(names)} files: {", ".join(names)}')
