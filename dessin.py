"""Transforme un contenu (dictionnaire) en images de carrousel ou en reel, dans la charte FENOURIA."""
import base64, json, pathlib, subprocess
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent
M = R / 'marque'


class NeTientPas(Exception):
    """Un texte est trop long pour sa place, même à la taille minimale."""


def _page(post, script, corps=''):
    donnees = json.dumps(post, ensure_ascii=False).replace('</', '<\\/')
    logos = json.dumps({v: (M / f'logo-{v}.svg').read_text().split('?>')[-1] for v in ('clair', 'sombre')}).replace('</', '<\\/')
    f = M / '_page.html'
    f.write_text(f'<!doctype html><meta charset=utf-8><link rel=stylesheet href=style.css><body>{corps}'
                 f'<script>window.POST={donnees};window.LOGO={logos}</script><script>{(M / "modules.js").read_text()}\n{(M / script).read_text()}</script>')
    return f


def _ouvrir(p, f, h):
    b = p.chromium.launch()
    g = b.new_page(viewport={'width': 1080, 'height': h})
    pannes = []
    g.on('pageerror', lambda e: pannes.append(str(e)))
    g.goto(f.as_uri())
    trop = g.evaluate('window.pret') if not pannes else []
    if pannes:
        raise RuntimeError(pannes[0])
    if trop:
        raise NeTientPas(' | '.join(trop))
    return b, g


def carrousel(post, dossier):
    dossier = pathlib.Path(dossier); dossier.mkdir(parents=True, exist_ok=True)
    f = _page(post, 'carrousel.js')
    with sync_playwright() as p:
        b, g = _ouvrir(p, f, 1350)
        fichiers = []
        for i in range(1, g.locator('section').count() + 1):
            s = dossier / f'{i:02d}.jpg'
            g.locator(f'#d{i}').screenshot(path=str(s), type='jpeg', quality=93)
            fichiers.append(s)
        b.close()
    f.unlink()
    return fichiers


def reel(post, dossier, controle=False):
    """controle=True : vérifie seulement que les textes tiennent."""
    dossier = pathlib.Path(dossier); dossier.mkdir(parents=True, exist_ok=True)
    f = _page(post, 'reel.js', '<canvas id=c width=1080 height=1920></canvas>')
    video, muet, couv = dossier / 'reel.mp4', dossier / 'muet.mp4', dossier / 'couverture.jpg'
    with sync_playwright() as p:
        b, g = _ouvrir(p, f, 1920)
        if controle:
            b.close(); f.unlink(); return []
        prendre = lambda n: base64.b64decode(g.evaluate(f"(image({n}),cv.toDataURL('image/jpeg',.93).split(',')[1])"))
        couv.write_bytes(prendre(60))
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264',
                               '-crf', '18', '-preset', 'veryfast', '-profile:v', 'high', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                               '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', str(muet)], stdin=subprocess.PIPE)
        for n in range(600):
            ff.stdin.write(prendre(n))
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError('ffmpeg a échoué')
        b.close()
    f.unlink()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(muet), '-i', str(R / 'audio' / f'{post["musique"]}.m4a'), '-map', '0:v', '-map', '1:a',
                    '-c', 'copy', '-t', '20', '-movflags', '+faststart', str(video)], check=True)
    muet.unlink()
    return [video, couv]
