# Shared project settings for every script: project root, project.json, composition id, duration.
from pathlib import Path
import json, os, subprocess, sys

R = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding='utf-8')
P = json.loads((R/'project.json').read_text(encoding='utf-8'))
ID = P['id']
TL = f"window.__timelines['{ID}']"
FPS = 30


def probe_duration(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', str(path)])
    return float(json.loads(out)['format']['duration'])


def duration():
    """Composition duration = source video duration, rounded to 3 decimals."""
    return round(probe_duration(R/'assets'/'source.mp4'), 3)


def sfx_dir():
    for cand in [os.environ.get('EDIT_SHORT_SFX_DIR'), P.get('sfx_dir'),
                 str(Path.home()/'.claude'/'skills'/'media-use'/'audio'/'assets'/'sfx')]:
        if cand and Path(cand).is_dir():
            return Path(cand)
    return None


def load_json(name):
    return json.loads((R/name).read_text(encoding='utf-8'))
