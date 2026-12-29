"""Publication par l'API officielle d'Instagram.

Deux sortes de jetons sont acceptées :
- « EAA… » : utilisateur système d'un portefeuille business (connexion unifiée), sans expiration ;
- « IG… » : ancienne connexion Instagram, 60 jours, renouvelé chaque semaine.
"""
import base64, datetime as dt, hashlib, json, pathlib, time, urllib.error, urllib.parse, urllib.request
API = 'https://graph.instagram.com'
V = API + '/v25.0'
FB = 'https://graph.facebook.com/v25.0'
COMPTE = 'fenouria'


class Erreur(Exception):
    pass


class Instagram:
    def __init__(self, jeton):
        self.jeton = jeton
        self.unifie = jeton.startswith('EAA')
        self.v = FB if self.unifie else V
        self.moi = 'me'

    def appel(self, url, donnees=None):
        q = urllib.request.Request(url, headers={'Authorization': f'Bearer {self.jeton}'}, data=urllib.parse.urlencode(donnees).encode() if donnees is not None else None)
        try:
            with urllib.request.urlopen(q, timeout=90) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            try:
                m = json.load(e)['error']
                detail = f"{m.get('message')} (code {m.get('code')})"
            except Exception:
                detail = f'HTTP {e.code}'
            raise Erreur(detail.replace(self.jeton, '***')) from None

    def compte(self):
        """Trouve le compte @fenouria parmi ceux que le jeton peut utiliser."""
        if not self.unifie:
            return self.appel(f'{self.v}/me?fields=user_id,username')
        comptes = self.appel(f'{self.v}/me/assigned_instagram_accounts?fields=id,username&limit=100').get('data', [])
        for c in comptes:
            if c.get('username') == COMPTE:
                self.moi = c['id']
                return c
        noms = ', '.join('@' + str(c.get('username')) for c in comptes) or 'aucun'
        raise Erreur(f'@{COMPTE} n’est pas accessible avec ce jeton (comptes visibles : {noms})')

    def deja_publie(self, legende, jour):
        """Dernière sécurité contre les doublons : la même légende est-elle déjà en ligne ?"""
        for m in self.appel(f'{self.v}/{self.moi}/media?fields=id,caption,timestamp,permalink&limit=10').get('data', []):
            if m.get('timestamp', '')[:10] >= (jour - dt.timedelta(days=1)).isoformat() and (m.get('caption') or '').strip() == legende.strip():
                return m
        return None

    def attendre(self, cid, limite=600):
        fin = time.time() + limite
        while time.time() < fin:
            s = self.appel(f'{self.v}/{cid}?fields=status_code,status')
            if s.get('status_code') == 'FINISHED':
                return
            if s.get('status_code') in ('ERROR', 'EXPIRED'):
                raise Erreur(f"Instagram refuse le fichier : {s.get('status')}")
            time.sleep(6)
        raise Erreur('Instagram met trop de temps à préparer le fichier')

    def preparer(self, fmt, urls, legende):
        moi = f'{self.v}/{self.moi}/media'
        if fmt == 'reel':
            c = self.appel(moi, dict(media_type='REELS', video_url=urls[0], cover_url=urls[1], caption=legende, share_to_feed='true'))['id']
        else:
            enfants = [self.appel(moi, dict(image_url=u, is_carousel_item='true'))['id'] for u in urls]
            for e in enfants:
                self.attendre(e)
            c = self.appel(moi, dict(media_type='CAROUSEL', children=','.join(enfants), caption=legende))['id']
        self.attendre(c)
        return c

    def publier(self, fmt, urls, legende, jour):
        c = self.preparer(fmt, urls, legende)
        try:
            mid = self.appel(f'{self.v}/{self.moi}/media_publish', dict(creation_id=c))['id']
        except Exception:
            time.sleep(20)   # la réponse s'est peut-être perdue après la publication
            m = self.deja_publie(legende, jour)
            if not m:
                raise
            mid = m['id']
        try:
            lien = self.appel(f'{self.v}/{mid}?fields=permalink').get('permalink')
        except Exception:
            lien = None
        return mid, lien


# L'ancien type de jeton dure 60 jours. On le renouvelle chaque semaine et on garde la nouvelle version chiffrée
# avec une clé tirée du jeton d'origine, connu seulement des secrets GitHub.
def _coffre(origine):
    from cryptography.fernet import Fernet
    return Fernet(base64.urlsafe_b64encode(hashlib.scrypt(origine.encode(), salt=b'fenouria-social', n=2**14, r=8, p=1, dklen=32)))


def jeton_actuel(origine, fichier, jour):
    if origine.startswith('EAA'):
        return origine   # utilisateur système : pas d'expiration, rien à renouveler
    fichier = pathlib.Path(fichier); actuel, date = origine, None
    if fichier.exists():
        try:
            d = json.loads(_coffre(origine).decrypt(fichier.read_bytes()))
            actuel, date = d['jeton'], dt.date.fromisoformat(d['date'])
        except Exception:
            print('Nouveau jeton détecté dans les secrets.')   # le secret a été remplacé
    if date is None:   # un jeton neuf ne se renouvelle qu'après 24 h
        fichier.write_bytes(_coffre(origine).encrypt(json.dumps(dict(jeton=origine, date=jour.isoformat())).encode()))
    elif (jour - date).days >= 7:
        try:
            r = Instagram(actuel).appel(f'{API}/refresh_access_token?' + urllib.parse.urlencode(dict(grant_type='ig_refresh_token', access_token=actuel)))
            actuel = r['access_token']
            fichier.write_bytes(_coffre(origine).encrypt(json.dumps(dict(jeton=actuel, date=jour.isoformat())).encode()))
            print('Jeton Instagram renouvelé.')
        except Exception as e:
            print(f'Renouvellement du jeton à réessayer demain : {e}')
    return actuel
