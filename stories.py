"""Publie une série de stories (images et vidéos d'un commit de la branche « stories »), dans l'ordre de leurs noms.

`--debut N` reprend à la N-ième si une série s'est arrêtée en route. `--publier` est obligatoire pour mettre en ligne.
"""
import argparse, datetime as dt, json, os, pathlib, sys, time, urllib.request
import instagram
R = pathlib.Path(__file__).resolve().parent


def main():
    a = argparse.ArgumentParser(); a.add_argument('--sha', required=True); a.add_argument('--debut', type=int, default=1); a.add_argument('--publier', action='store_true')
    a = a.parse_args()
    depot = os.environ['GITHUB_REPOSITORY']
    ig = instagram.Instagram(instagram.jeton_actuel(os.environ['IG_TOKEN'].strip(), R / 'etat/jeton.enc', dt.datetime.now(dt.timezone.utc).date())); ig.compte()
    base = f'https://raw.githubusercontent.com/{depot}/{a.sha}/'
    noms = json.load(urllib.request.urlopen(base + 'liste.json', timeout=60))
    for n, nom in enumerate(noms, 1):
        if n < a.debut:
            continue
        d = dict(media_type='STORIES')
        d.update(dict(video_url=f'https://cdn.jsdelivr.net/gh/{depot}@{a.sha}/{nom}') if nom.endswith('.mp4') else dict(image_url=base + nom))
        try:
            c = ig.appel(f'{ig.v}/{ig.moi}/media', d)['id']; ig.attendre(c)
            if a.publier:
                ig.appel(f'{ig.v}/{ig.moi}/media_publish', dict(creation_id=c)); time.sleep(3)
        except Exception as e:
            print(f'::error title=Arrêt à la story {n} ({nom})::{e}'); sys.exit(1)
        print(n, nom, 'ok', flush=True)
        if not a.publier and n >= a.debut + 1:
            return print('::notice title=Contrôle::Deux stories acceptées, rien n’a été publié.')
    print(f'::notice title=Stories::{len(noms)} en ligne')


if __name__ == '__main__':
    main()
