# Downloads the open-licensed fonts (SIL OFL) and GSAP into assets/. Run once per project.
import re, urllib.request
from common import R

UA = {'User-Agent': 'Mozilla/5.0'}  # plain UA -> Google Fonts returns one full .ttf with Vietnamese glyphs
FONTS = {
    'display.ttf': 'https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,800',
    'body.ttf': 'https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@600',
}
GSAP = 'https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js'


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA)).read()


(R/'assets'/'fonts').mkdir(parents=True, exist_ok=True)
for name, css_url in FONTS.items():
    url = re.findall(r'url\((https:[^)]+)\)', get(css_url).decode())[0]
    (R/'assets'/'fonts'/name).write_bytes(get(url))
    print('font', name)
(R/'assets'/'gsap.min.js').write_bytes(get(GSAP))
print('gsap.min.js 3.14.2')
