# Word-timestamped transcript with faster-whisper -> assets/transcript.json
import json
from faster_whisper import WhisperModel
from common import R, P

model = WhisperModel(P.get('whisper_model', 'medium'), device='cpu', compute_type='int8', cpu_threads=8)
segs, _ = model.transcribe(str(R/'assets/speech.wav'), language=P.get('language', 'vi'), word_timestamps=True, beam_size=5)
out = []
for s in segs:
    out.append({'start': s.start, 'end': s.end, 'text': s.text,
                'words': [{'word': w.word, 'start': w.start, 'end': w.end} for w in s.words]})
    print(f'{s.start:6.2f}-{s.end:6.2f} {s.text.strip()}', flush=True)
(R/'assets/transcript.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
