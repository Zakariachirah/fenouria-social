"""Publication du jour. `python publier.py --essai` fabrique tout sans rien publier."""
import argparse, datetime as dt, json, os, pathlib, shutil, subprocess, sys, tempfile
import dessin, instagram, redaction
R = pathlib.Path(__file__).resolve().parent
JOURNAL = R / 'etat/journal.json'
JOURS = 'lundi mardi mercredi jeudi vendredi samedi dimanche'.split()
FONDS = [['encre', 'bleu', 'blanc'], ['bleu', 'blanc', 'encre'], ['blanc', 'encre', 'bleu']]


def programme(reg, jour):
    """Sujet du jour, et un jour sur deux un reel : chaque sujet change donc de format d'une semaine à l'autre."""
    t = reg['semaine'][JOURS[jour.weekday()]]
    if isinstance(t, list):
        t = t[jour.toordinal() // 7 % len(t)]
    return t, 'reel' if jour.toordinal() % 2 else 'carrousel'


def habiller(p, jour):
    """Alterne les fonds et la musique d'un jour à l'autre."""
    n = jour.toordinal()
    return dict(p, fonds=FONDS[n % 3], graine=n % 8, musique=['gnawa', 'cordes'][n // 2 % 2])


def fabriquer(theme, fmt, jour, hist, reg, dossier):
    def tient(p):
        q = habiller(p, jour)
        with tempfile.TemporaryDirectory() as d:
            dessin.reel(q, d, controle=True) if p['format'] == 'reel' else dessin.carrousel(q, d)
    try:
        p = redaction.ecrire(theme, fmt, jour, hist, reg, tient)
        p['id'], p['auteur'] = f'claude-{jour}', 'claude'
    except Exception as e:
        print(f'Rédaction du jour impossible ({e}). On prend la réserve.')
        p = redaction.reserve(theme, fmt, jour, hist); p['auteur'] = 'réserve'
    q = habiller(p, jour)
    return p, (dessin.reel if p['format'] == 'reel' else dessin.carrousel)(q, dossier)


def heberger(fichiers):
    """Dépose les fichiers sur la branche « medias » (un seul commit, remplacé chaque jour) et renvoie leurs adresses."""
    depot = os.environ['GITHUB_REPOSITORY']
    git = lambda *a, **k: subprocess.run(['git', *a], cwd=R, check=True, capture_output=True, text=True, **k).stdout.strip()
    arbre = ''.join(f"100644 blob {git('hash-object', '-w', str(f))}\t{f.name}\n" for f in fichiers)
    sha = git('commit-tree', git('mktree', input=arbre), '-m', 'Fichiers du jour')
    git('push', '--force', 'origin', f'{sha}:refs/heads/medias')
    return [(f'https://cdn.jsdelivr.net/gh/{depot}@{sha}/{f.name}' if f.suffix == '.mp4' else f'https://raw.githubusercontent.com/{depot}/{sha}/{f.name}') for f in fichiers]


def main():
    a = argparse.ArgumentParser(); a.add_argument('--essai', action='store_true'); a.add_argument('--theme'); a.add_argument('--format', choices=['carrousel', 'reel'])
    a = a.parse_args()
    reg = json.loads((R / 'reglages.json').read_text()); hist = json.loads(JOURNAL.read_text()) if JOURNAL.exists() else []
    jour = dt.datetime.now(dt.timezone.utc).date()   # le Maroc est à l'heure GMT toute l'année depuis septembre 2026
    origine = os.environ.get('IG_TOKEN', '').strip()
    essai = a.essai or not origine
    if not essai and not reg['actif']:
        return print('En pause : « actif » est à false dans reglages.json.')
    if not essai and any(h['date'] == jour.isoformat() for h in hist):
        return print('Déjà publié aujourd’hui, rien à faire.')
    ig = None
    if not essai:   # on vérifie l'accès avant de travailler
        ig = instagram.Instagram(instagram.jeton_actuel(origine, R / 'etat/jeton.enc', jour))
        nom = ig.compte()['username']
        if nom != 'fenouria':
            sys.exit(f'Arrêt : le jeton appartient à @{nom}, pas à @fenouria.')
    theme, fmt = programme(reg, jour)
    theme, fmt = a.theme or theme, a.format or fmt
    if theme != 'actu' and theme not in reg['themes']:
        sys.exit(f'Sujet inconnu : {theme}')
    sortie = R / 'sortie'; shutil.rmtree(sortie, ignore_errors=True)
    p, fichiers = fabriquer(theme, fmt, jour, hist, reg, sortie)
    leg = redaction.legende(p)
    (sortie / 'legende.txt').write_text(leg); (sortie / 'contenu.json').write_text(json.dumps(p, ensure_ascii=False, indent=1))
    print(f"{p['format']} / {p['theme']} / {p['auteur']} : {p['titre']}")
    if essai:
        return print('Essai : rien n’a été publié. Les fichiers sont dans « sortie ».')
    m = ig.deja_publie(leg, jour)
    mid, lien = (m['id'], m.get('permalink')) if m else ig.publier(p['format'], heberger(fichiers), leg, jour)
    hist.append(dict(date=jour.isoformat(), id=p['id'], theme=p['theme'], format=p['format'], titre=p['titre'], auteur=p['auteur'], source=(p.get('source') or {}).get('url'), media=mid, lien=lien))
    JOURNAL.write_text(json.dumps(hist, ensure_ascii=False, indent=1) + '\n')
    print(f'Publié : {lien or mid}')


if __name__ == '__main__':
    main()
