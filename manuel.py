"""Publie un reel fait à la main. Les fichiers sont sur la branche « manuel », la légende dans manuel/<nom>/legende.txt.

`python manuel.py pub-projets --sha <commit>` : Instagram contrôle la vidéo, rien n'est publié.
Ajouter `--publier` pour la mettre en ligne. La publication quotidienne n'est pas touchée.
"""
import argparse, datetime as dt, os, pathlib, sys
import instagram
R = pathlib.Path(__file__).resolve().parent


def main():
    a = argparse.ArgumentParser(); a.add_argument('nom'); a.add_argument('--sha', required=True); a.add_argument('--publier', action='store_true')
    a = a.parse_args()
    legende = (R / 'manuel' / a.nom / 'legende.txt').read_text().strip()
    if len(legende) > 2200 or legende.count('#') > 5:
        sys.exit('Légende trop longue ou trop de hashtags.')
    jour = dt.datetime.now(dt.timezone.utc).date()
    ig = instagram.Instagram(instagram.jeton_actuel(os.environ['IG_TOKEN'].strip(), R / 'etat/jeton.enc', jour)); ig.compte()
    depot = os.environ['GITHUB_REPOSITORY']
    urls = [f'https://cdn.jsdelivr.net/gh/{depot}@{a.sha}/reel.mp4', f'https://raw.githubusercontent.com/{depot}/{a.sha}/couverture.jpg']
    if not a.publier:
        ig.preparer('reel', urls, legende)
        return print('::notice title=Contrôle::Instagram accepte la vidéo. Rien n’a été publié.')
    m = ig.deja_publie(legende, jour)
    mid, lien = (m['id'], m.get('permalink')) if m else ig.publier('reel', urls, legende, jour)
    print(f'::notice title=Publié::{lien or mid}')


if __name__ == '__main__':
    main()
