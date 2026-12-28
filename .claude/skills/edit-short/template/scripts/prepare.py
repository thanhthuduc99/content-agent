# Prepares the raw talking-head video: H.264 copy for Chrome (HEVC/MOV sources do not decode),
# 16 kHz mono speech for transcription, and a loudness-normalized 48 kHz voice track.
# Usage: python scripts/prepare.py "<raw video path>"
import subprocess, sys
from common import R, probe_duration

raw = sys.argv[1]
A = R/'assets'; A.mkdir(exist_ok=True)
def ff(*args):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True)

ff('-i', raw, '-vf', 'fps=30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-g', '30', '-keyint_min', '30',
   '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', str(A/'source.mp4'))
dur = round(probe_duration(A/'source.mp4'), 3)
ff('-i', str(A/'source.mp4'), '-vn', '-ac', '1', '-ar', '16000', str(A/'speech.wav'))
ff('-i', str(A/'source.mp4'), '-vn', '-af', f'highpass=f=70,lowpass=f=15000,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur={dur},atrim=duration={dur}',
   '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s16le', str(A/'audio-final.wav'))
print(f'source.mp4 {dur}s, speech.wav, audio-final.wav ready')
